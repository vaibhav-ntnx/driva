"""
Main FastAPI Application for DRIVA Chatbot
This application handles chat prompts, processes them using AI models,
and executes appropriate endpoints based on the model's output.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import logging
from contextlib import asynccontextmanager

from together_ai_integration import TogetherAIClient
from nai_integration import NAIClient
from v4_endpoints_integration import V4EndpointsHandler
from llama_agent import LLaMAAgent
from mcp_server import MCPServer
from response_formatter import ResponseFormatter
from config import get_settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize components
ai_client = None  # Will be either TogetherAIClient or NAIClient based on config
v4_handler = None
llama_agent = None
mcp_server = None
response_formatter = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events"""
    global ai_client, v4_handler, llama_agent, mcp_server, response_formatter
    
    # Startup
    logger.info("Initializing DRIVA Chatbot API...")
    settings = get_settings()
    
    try:
        # Initialize AI client based on configuration
        if settings.ai_provider.lower() == "nai":
            ai_client = NAIClient()
            logger.info("NAI (Nutanix AI) client initialized")
        else:
            ai_client = TogetherAIClient()
            logger.info("Together AI client initialized")
        
        # Initialize Response Formatter with AI client
        response_formatter = ResponseFormatter(ai_client)
        logger.info("Response Formatter initialized")
        
        # Initialize V4 endpoints handler
        v4_handler = V4EndpointsHandler()
        logger.info("V4 endpoints handler initialized")
        
        # Initialize LLaMA Agent
        llama_agent = LLaMAAgent()
        logger.info("LLaMA Agent initialized")
        
        # Initialize MCP Server with V4 handler and LLaMA agent for recovery points support
        mcp_server = MCPServer(v4_handler=v4_handler, llama_agent=llama_agent)
        logger.info("MCP Server initialized with Recovery Points support")
        
        logger.info("All components initialized successfully")
    except Exception as e:
        logger.error(f"Error during startup: {str(e)}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down DRIVA Chatbot API...")
    if ai_client and hasattr(ai_client, 'close'):
        await ai_client.close()
        logger.info("AI client closed")
    # Add any cleanup logic here


# Initialize FastAPI app with lifespan
app = FastAPI(
    title="DRIVA Chatbot API",
    description="AI-powered chatbot with agentic capabilities",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this based on your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    prompt: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    response: str  # Human-readable formatted response
    action_type: str  # 'read', 'write', 'delete', 'restore', etc.
    executed_endpoint: Optional[str] = None
    success: bool


@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "DRIVA Chatbot API is running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Detailed health check endpoint"""
    settings = get_settings()
    return {
        "status": "healthy",
        "ai_provider": settings.ai_provider,
        "components": {
            "ai_client": ai_client is not None,
            "v4_handler": v4_handler is not None,
            "llama_agent": llama_agent is not None,
            "mcp_server": mcp_server is not None,
            "response_formatter": response_formatter is not None
        }
    }


@app.post("/api/chat", response_model=ChatResponse)
async def process_chat(request: ChatRequest):
    """
    Main chat endpoint that processes user prompts with Recovery Points support
    
    Flow:
    1. Receive user prompt
    2. Send to Together AI inference endpoint
    3. Use LLaMA Agent to determine action and method
    4. Execute appropriate V4 endpoint/method
    5. Return response with data
    """
    try:
        logger.info(f"Processing chat request: {request.prompt[:50]}...")
        
        # Step 1: Get model instructions from AI client (Together AI or NAI)
        model_response = await ai_client.get_inference(
            prompt=request.prompt,
            context=request.context
        )
        
        # Step 2: Use LLaMA Agent to determine action
        agent_decision = await llama_agent.analyze_intent(
            user_prompt=request.prompt,
            model_response=model_response
        )
        
        logger.info(f"Agent decision: action={agent_decision['action_type']}, "
                   f"method={agent_decision.get('method')}, "
                   f"endpoint={agent_decision['endpoint']}")
        
        # Step 3: Execute appropriate endpoint based on action type
        # Check if agent provided a specific method (for recovery points)
        if agent_decision.get("method"):
            # Execute specific V4 handler method (recovery points operations)
            method_name = agent_decision["method"]
            if hasattr(v4_handler, method_name):
                method = getattr(v4_handler, method_name)
                # Combine parameters and data for the method call
                kwargs = {**agent_decision.get("parameters", {})}
                # Add data for write operations
                if agent_decision.get("data"):
                    # Check if method expects 'recovery_point_data', 'restore_config', etc.
                    if "create" in method_name:
                        kwargs["recovery_point_data"] = agent_decision["data"]
                    elif "restore" in method_name:
                        kwargs["restore_config"] = agent_decision["data"]
                    elif "replicate" in method_name:
                        kwargs["replication_config"] = agent_decision["data"]
                    elif "expiration" in method_name:
                        kwargs["expiration_config"] = agent_decision["data"]
                
                result = await method(**kwargs)
                logger.info(f"Executed method {method_name}: success={result.get('success')}")
            else:
                logger.error(f"Method {method_name} not found in V4 handler")
                result = {"success": False, "error": f"Method {method_name} not found"}
        
        # Fallback to generic endpoint execution
        elif agent_decision["action_type"] == "read":
            # Execute GET endpoint
            result = await v4_handler.execute_read_action(
                endpoint=agent_decision["endpoint"],
                parameters=agent_decision["parameters"]
            )
        elif agent_decision["action_type"] in ["write", "restore", "replicate"]:
            # Execute POST endpoint
            result = await v4_handler.execute_write_action(
                endpoint=agent_decision["endpoint"],
                data=agent_decision["data"]
            )
        elif agent_decision["action_type"] == "delete":
            # Execute DELETE endpoint
            result = await v4_handler.execute_delete_action(
                endpoint=agent_decision["endpoint"],
                parameters=agent_decision["parameters"]
            )
        else:
            # No action needed, just return response
            result = {"success": True, "data": None}
        
        # Step 4: Format response using response formatter
        formatted_message = await response_formatter.format_response(
            action_type=agent_decision["action_type"],
            method_name=agent_decision.get("method"),
            result=result,
            endpoint=agent_decision.get("endpoint")
        )
        
        # Step 5: Return human-readable response
        return ChatResponse(
            response=formatted_message,
            action_type=agent_decision["action_type"],
            executed_endpoint=agent_decision.get("endpoint"),
            success=result.get("success", True)
        )
        
    except Exception as e:
        logger.error(f"Error processing chat request: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat/stream")
async def process_chat_stream(request: ChatRequest):
    """
    Streaming chat endpoint for real-time responses
    TODO: Implement Server-Sent Events (SSE) for streaming
    """
    raise HTTPException(status_code=501, detail="Streaming not yet implemented")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

