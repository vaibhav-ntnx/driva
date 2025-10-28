"""
LangChain Agent Implementation
Main agent using LangChain framework with Together AI
"""

from typing import Dict, Any, Optional, List
from langchain.agents import AgentExecutor, create_react_agent
from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain_community.llms import Together
import logging

from .prompts import AGENT_PROMPT_TEMPLATE, SYSTEM_PROMPT
from .memory import conversation_memory
from .tools import create_langchain_tools
from .security.auth import access_control
from .security.policies import policy_manager
from .security.monitoring import anomaly_detector, activity_monitor
from .security.validation import input_validator
from .security.output_filter import output_filter
from .security.guardrails import guardrail_manager
from .security.audit import audit_logger, AuditEventType
from .security.emergency import emergency_protocols

logger = logging.getLogger(__name__)


class LangChainAgent:
    """LangChain-based agent for DRIVA."""
    
    def __init__(
        self,
        together_ai_api_key: str,
        together_ai_model: str = "meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo",
        v4_handler = None,
        mcp_server = None
    ):
        """
        Initialize LangChain agent.
        
        Args:
            together_ai_api_key: Together AI API key
            together_ai_model: Model to use
            v4_handler: V4 endpoints handler
            mcp_server: MCP server instance
        """
        self.together_ai_api_key = together_ai_api_key
        self.together_ai_model = together_ai_model
        self.v4_handler = v4_handler
        self.mcp_server = mcp_server
        
        # Initialize LLM
        self.llm = Together(
            together_api_key=together_ai_api_key,
            model=together_ai_model,
            temperature=0.7
        )
        
        # Create tools
        self.tools = create_langchain_tools(v4_handler, mcp_server)
        
        # Create agent
        self._create_agent()
        
        logger.info("LangChain agent initialized")
    
    def _create_agent(self):
        """Create the LangChain agent with ReAct pattern."""
        from langchain import hub
        
        prompt = PromptTemplate(
            template=AGENT_PROMPT_TEMPLATE,
            input_variables=["input", "agent_scratchpad", "tool_names", "tools"]
        )
        
        agent = create_react_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt
        )
        
        self.agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=10
        )
    
    async def process_query(
        self,
        user_query: str,
        user_id: str,
        session_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process a user query with security and monitoring.
        
        Args:
            user_query: User's query
            user_id: User identifier
            session_id: Session identifier
            
        Returns:
            Agent response with security metadata
        """
        try:
            # Step 1: Security checks
            if not self._check_security(user_id, session_id):
                return {
                    "success": False,
                    "error": "Security check failed",
                    "response": "Your account has been suspended."
                }
            
            # Step 2: Input validation
            sanitized_query = input_validator.sanitize(user_query)
            if input_validator.check_injection(user_query):
                audit_logger.log_security_event(
                    user_id=user_id,
                    event="injection_attempt_blocked",
                    severity="high",
                    details={"query": user_query[:100]}
                )
                return {
                    "success": False,
                    "error": "Invalid input detected",
                    "response": "Your query contains potentially harmful content."
                }
            
            # Step 3: Record activity
            activity_monitor.log_activity(
                user_id=user_id,
                operation="user_query",
                status="in_progress"
            )
            anomaly_detector.record_request(user_id, "query")
            
            # Step 4: Get conversation context
            if session_id:
                context = conversation_memory.get_conversation_context(session_id)
            else:
                context = {}
            
            # Step 5: Store user query
            if session_id:
                conversation_memory.add_message(
                    session_id=session_id,
                    role="user",
                    content=sanitized_query
                )
            
            # Step 6: Execute agent
            logger.info(f"Processing query from user {user_id}: {sanitized_query[:50]}...")
            
            response = await self.agent_executor.ainvoke({
                "input": sanitized_query,
                "context": context
            })
            
            agent_response = response.get("output", "")
            
            # Step 7: Output filtering
            filter_result = output_filter.filter_output(
                output=agent_response,
                context={"user_id": user_id}
            )
            
            if filter_result["blocked"]:
                logger.warning(f"Output filtered for user {user_id}")
                final_response = "I cannot provide that information due to policy restrictions."
            else:
                final_response = filter_result["output"]
            
            # Step 8: Store assistant response
            if session_id:
                conversation_memory.add_message(
                    session_id=session_id,
                    role="assistant",
                    content=final_response
                )
            
            # Step 9: Log activity
            activity_monitor.log_activity(
                user_id=user_id,
                operation="user_query",
                status="success",
                details={"response_length": len(final_response)}
            )
            
            # Step 10: Audit logging
            audit_logger.log_user_action(
                user_id=user_id,
                action="query_processed",
                details={"query_length": len(sanitized_query)},
                success=True
            )
            
            return {
                "success": True,
                "response": final_response,
                "filtered": filter_result["filtered"],
                "metadata": {
                    "user_id": user_id,
                    "session_id": session_id,
                    "timestamp": datetime.utcnow().isoformat()
                }
            }
            
        except Exception as e:
            logger.error(f"Error processing query: {e}")
            
            # Log failure
            activity_monitor.log_activity(
                user_id=user_id,
                operation="user_query",
                status="failure",
                details={"error": str(e)}
            )
            
            return {
                "success": False,
                "error": str(e),
                "response": "I encountered an error processing your request."
            }
    
    def _check_security(self, user_id: str, session_id: Optional[str]) -> bool:
        """
        Check security constraints before processing.
        
        Args:
            user_id: User identifier
            session_id: Session identifier
            
        Returns:
            True if security checks pass
        """
        # Check if user is suspended
        if emergency_protocols.is_user_suspended(user_id):
            logger.warning(f"Access denied: user suspended - {user_id}")
            return False
        
        # Check for active emergencies
        status = emergency_protocols.check_user_privileges(user_id)
        if status["in_emergency"]:
            logger.warning(f"Access denied: user in emergency - {user_id}")
            return False
        
        return True
    
    async def process_with_approval(
        self,
        operation: str,
        user_query: str,
        user_id: str,
        context: Dict
    ) -> Dict[str, Any]:
        """
        Process operation that requires approval.
        
        Args:
            operation: Operation name
            user_query: User query
            user_id: User identifier
            context: Operation context
            
        Returns:
            Result requiring approval
        """
        # Check if approval required
        if not policy_manager.requires_approval(operation):
            return await self.process_query(user_query, user_id)
        
        # Request approval
        request_id = guardrail_manager.request_approval(
            operation=operation,
            user_id=user_id,
            context=context
        )
        
        return {
            "success": False,
            "requires_approval": True,
            "approval_request_id": request_id,
            "message": "This operation requires approval"
        }


# Import datetime for use in functions
from datetime import datetime

