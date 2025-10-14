"""
MCP (Model Context Protocol) Server Implementation
Handles MCP server functionality for the DRIVA application
Includes Recovery Points query handling
Owners: @alfaz @aman.saraiya
"""

import logging
import json
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, asdict
from enum import Enum

logger = logging.getLogger(__name__)


class MCPMessageType(Enum):
    """Enum for MCP message types"""
    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"
    ERROR = "error"


@dataclass
class MCPMessage:
    """Data class for MCP messages"""
    message_type: str
    content: Dict[str, Any]
    session_id: Optional[str] = None
    timestamp: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class MCPServer:
    """
    MCP Server implementation for handling Model Context Protocol
    Manages context, state, and communication between components
    Includes Recovery Points query handling
    """
    
    def __init__(self, v4_handler=None, llama_agent=None):
        """
        Initialize MCP Server with optional V4 handler and LLaMA agent
        
        Args:
            v4_handler: V4EndpointsHandler instance for recovery points operations
            llama_agent: LLaMAAgent instance for intent analysis
        """
        self.sessions: Dict[str, Dict[str, Any]] = {}
        self.handlers: Dict[str, Callable] = {}
        self.context_store: Dict[str, List[Dict[str, Any]]] = {}
        self.recovery_points_cache: Dict[str, Dict[str, Any]] = {}
        
        # Store references to handlers
        self.v4_handler = v4_handler
        self.llama_agent = llama_agent
        
        self._register_default_handlers()
        logger.info("MCP Server initialized with Recovery Points support")
    
    def _register_default_handlers(self):
        """Register default message handlers including recovery points"""
        self.handlers = {
            # Session management
            "create_session": self._handle_create_session,
            "get_session": self._handle_get_session,
            "update_context": self._handle_update_context,
            "get_context": self._handle_get_context,
            "close_session": self._handle_close_session,
            
            # Recovery Points operations
            "query_recovery_points": self._handle_query_recovery_points,
            "get_recovery_point": self._handle_get_recovery_point,
            "list_recovery_points": self._handle_list_recovery_points,
            "create_recovery_point": self._handle_create_recovery_point,
            "delete_recovery_point": self._handle_delete_recovery_point,
            "restore_recovery_point": self._handle_restore_recovery_point,
            "replicate_recovery_point": self._handle_replicate_recovery_point,
            
            # Entity operations
            "list_vms": self._handle_list_vms,
            "list_volume_groups": self._handle_list_volume_groups,
            "get_entity_protection_summary": self._handle_get_entity_protection_summary,
        }
    
    async def process_message(self, message: MCPMessage) -> MCPMessage:
        """
        Process an incoming MCP message
        
        Args:
            message: MCP message to process
            
        Returns:
            MCP response message
        """
        try:
            logger.info(f"Processing MCP message: {message.message_type}")
            
            # Get handler for message type
            handler = self.handlers.get(message.content.get("action"))
            
            if handler:
                result = await handler(message)
                return MCPMessage(
                    message_type=MCPMessageType.RESPONSE.value,
                    content=result,
                    session_id=message.session_id
                )
            else:
                return MCPMessage(
                    message_type=MCPMessageType.ERROR.value,
                    content={
                        "error": "Unknown action",
                        "action": message.content.get("action")
                    },
                    session_id=message.session_id
                )
                
        except Exception as e:
            logger.error(f"Error processing MCP message: {str(e)}")
            return MCPMessage(
                message_type=MCPMessageType.ERROR.value,
                content={"error": str(e)},
                session_id=message.session_id
            )
    
    async def _handle_create_session(self, message: MCPMessage) -> Dict[str, Any]:
        """
        Handle session creation request
        
        Args:
            message: MCP message
            
        Returns:
            Session information
        """
        import uuid
        from datetime import datetime
        
        session_id = message.session_id or str(uuid.uuid4())
        
        self.sessions[session_id] = {
            "session_id": session_id,
            "created_at": datetime.now().isoformat(),
            "user_id": message.content.get("user_id"),
            "metadata": message.content.get("metadata", {})
        }
        
        self.context_store[session_id] = []
        
        logger.info(f"Created session: {session_id}")
        
        return {
            "success": True,
            "session_id": session_id,
            "session": self.sessions[session_id]
        }
    
    async def _handle_get_session(self, message: MCPMessage) -> Dict[str, Any]:
        """
        Handle get session request
        
        Args:
            message: MCP message
            
        Returns:
            Session information
        """
        session_id = message.session_id
        
        if session_id in self.sessions:
            return {
                "success": True,
                "session": self.sessions[session_id]
            }
        else:
            return {
                "success": False,
                "error": "Session not found"
            }
    
    async def _handle_update_context(self, message: MCPMessage) -> Dict[str, Any]:
        """
        Handle context update request
        
        Args:
            message: MCP message
            
        Returns:
            Update confirmation
        """
        from datetime import datetime
        
        session_id = message.session_id
        
        if session_id not in self.context_store:
            self.context_store[session_id] = []
        
        context_entry = {
            "timestamp": datetime.now().isoformat(),
            "content": message.content.get("context_data"),
            "type": message.content.get("context_type", "general")
        }
        
        self.context_store[session_id].append(context_entry)
        
        logger.info(f"Updated context for session: {session_id}")
        
        return {
            "success": True,
            "context_entries": len(self.context_store[session_id])
        }
    
    async def _handle_get_context(self, message: MCPMessage) -> Dict[str, Any]:
        """
        Handle get context request
        
        Args:
            message: MCP message
            
        Returns:
            Context history
        """
        session_id = message.session_id
        limit = message.content.get("limit", 10)
        
        if session_id in self.context_store:
            context = self.context_store[session_id][-limit:]
            return {
                "success": True,
                "context": context,
                "total_entries": len(self.context_store[session_id])
            }
        else:
            return {
                "success": False,
                "error": "Session not found",
                "context": []
            }
    
    async def _handle_close_session(self, message: MCPMessage) -> Dict[str, Any]:
        """
        Handle session close request
        
        Args:
            message: MCP message
            
        Returns:
            Close confirmation
        """
        session_id = message.session_id
        
        if session_id in self.sessions:
            del self.sessions[session_id]
            if session_id in self.context_store:
                del self.context_store[session_id]
            
            logger.info(f"Closed session: {session_id}")
            
            return {
                "success": True,
                "message": "Session closed"
            }
        else:
            return {
                "success": False,
                "error": "Session not found"
            }
    
    def register_handler(self, action: str, handler: Callable):
        """
        Register a custom message handler
        
        Args:
            action: Action name
            handler: Handler function
        """
        self.handlers[action] = handler
        logger.info(f"Registered handler for action: {action}")
    
    async def broadcast_notification(
        self,
        notification: Dict[str, Any],
        session_ids: Optional[List[str]] = None
    ):
        """
        Broadcast a notification to sessions
        
        Args:
            notification: Notification content
            session_ids: List of session IDs (None for all sessions)
        """
        target_sessions = session_ids or list(self.sessions.keys())
        
        logger.info(f"Broadcasting notification to {len(target_sessions)} sessions")
        
        # TODO: Implement actual broadcasting mechanism
        # This would typically use WebSockets or Server-Sent Events
        
        for session_id in target_sessions:
            logger.debug(f"Notification sent to session: {session_id}")
    
    def get_session_stats(self) -> Dict[str, Any]:
        """
        Get statistics about active sessions
        
        Returns:
            Dictionary with session statistics
        """
        return {
            "active_sessions": len(self.sessions),
            "total_context_entries": sum(
                len(context) for context in self.context_store.values()
            ),
            "sessions": list(self.sessions.keys()),
            "recovery_points_cached": len(self.recovery_points_cache)
        }
    
    # ==================== RECOVERY POINTS HANDLERS ====================
    
    async def _handle_query_recovery_points(self, message: MCPMessage) -> Dict[str, Any]:
        """
        Handle natural language query for recovery points
        Uses LLaMA Agent to parse intent and execute appropriate operation
        
        Args:
            message: MCP message with query
            
        Returns:
            Query result
        """
        if not self.llama_agent or not self.v4_handler:
            return {
                "success": False,
                "error": "Recovery Points handlers not initialized"
            }
        
        try:
            query = message.content.get("query", "")
            logger.info(f"Processing recovery points query: {query}")
            
            # Use LLaMA Agent to analyze intent
            intent = await self.llama_agent.analyze_intent(
                user_prompt=query,
                model_response={"text": "Processing your request..."}
            )
            
            # Execute the appropriate method
            if intent.get("method") and hasattr(self.v4_handler, intent["method"]):
                method = getattr(self.v4_handler, intent["method"])
                kwargs = {**intent.get("parameters", {})}
                
                # Add data for write operations
                if intent.get("data"):
                    if "create" in intent["method"]:
                        kwargs["recovery_point_data"] = intent["data"]
                    elif "restore" in intent["method"]:
                        kwargs["restore_config"] = intent["data"]
                    elif "replicate" in intent["method"]:
                        kwargs["replication_config"] = intent["data"]
                
                result = await method(**kwargs)
                
                # Cache successful list/get operations
                if result.get("success") and intent["action_type"] == "read":
                    cache_key = f"{message.session_id}_{intent['method']}"
                    self.recovery_points_cache[cache_key] = {
                        "timestamp": self._get_timestamp(),
                        "data": result.get("data")
                    }
                
                return {
                    "success": True,
                    "intent": intent,
                    "result": result
                }
            else:
                return {
                    "success": False,
                    "error": "Could not determine appropriate action",
                    "intent": intent
                }
                
        except Exception as e:
            logger.error(f"Error processing recovery points query: {str(e)}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _handle_list_recovery_points(self, message: MCPMessage) -> Dict[str, Any]:
        """
        Handle list recovery points request
        
        Args:
            message: MCP message
            
        Returns:
            List of recovery points
        """
        if not self.v4_handler:
            return {"success": False, "error": "V4 handler not initialized"}
        
        try:
            params = message.content.get("parameters", {})
            result = await self.v4_handler.list_recovery_points(**params)
            
            # Cache the result
            if result.get("success"):
                cache_key = f"{message.session_id}_list"
                self.recovery_points_cache[cache_key] = {
                    "timestamp": self._get_timestamp(),
                    "data": result.get("data")
                }
            
            return result
            
        except Exception as e:
            logger.error(f"Error listing recovery points: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _handle_get_recovery_point(self, message: MCPMessage) -> Dict[str, Any]:
        """
        Handle get specific recovery point request
        
        Args:
            message: MCP message
            
        Returns:
            Recovery point details
        """
        if not self.v4_handler:
            return {"success": False, "error": "V4 handler not initialized"}
        
        try:
            ext_id = message.content.get("ext_id")
            if not ext_id:
                return {"success": False, "error": "ext_id is required"}
            
            result = await self.v4_handler.get_recovery_point_by_id(ext_id)
            return result
            
        except Exception as e:
            logger.error(f"Error getting recovery point: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _handle_create_recovery_point(self, message: MCPMessage) -> Dict[str, Any]:
        """
        Handle create recovery point request
        
        Args:
            message: MCP message
            
        Returns:
            Creation result with task ID
        """
        if not self.v4_handler:
            return {"success": False, "error": "V4 handler not initialized"}
        
        try:
            recovery_point_data = message.content.get("recovery_point_data", {})
            request_id = message.content.get("request_id")
            
            result = await self.v4_handler.create_recovery_point(
                recovery_point_data=recovery_point_data,
                request_id=request_id
            )
            
            # Store in context if successful
            if result.get("success") and message.session_id:
                await self._store_operation_context(
                    session_id=message.session_id,
                    operation="create_recovery_point",
                    result=result
                )
            
            return result
            
        except Exception as e:
            logger.error(f"Error creating recovery point: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _handle_delete_recovery_point(self, message: MCPMessage) -> Dict[str, Any]:
        """
        Handle delete recovery point request
        
        Args:
            message: MCP message
            
        Returns:
            Deletion result with task ID
        """
        if not self.v4_handler:
            return {"success": False, "error": "V4 handler not initialized"}
        
        try:
            ext_id = message.content.get("ext_id")
            if not ext_id:
                return {"success": False, "error": "ext_id is required"}
            
            request_id = message.content.get("request_id")
            
            result = await self.v4_handler.delete_recovery_point_by_id(
                ext_id=ext_id,
                request_id=request_id
            )
            
            # Store in context if successful
            if result.get("success") and message.session_id:
                await self._store_operation_context(
                    session_id=message.session_id,
                    operation="delete_recovery_point",
                    result=result
                )
            
            return result
            
        except Exception as e:
            logger.error(f"Error deleting recovery point: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _handle_restore_recovery_point(self, message: MCPMessage) -> Dict[str, Any]:
        """
        Handle restore from recovery point request
        
        Args:
            message: MCP message
            
        Returns:
            Restore result with task ID
        """
        if not self.v4_handler:
            return {"success": False, "error": "V4 handler not initialized"}
        
        try:
            ext_id = message.content.get("ext_id")
            if not ext_id:
                return {"success": False, "error": "ext_id is required"}
            
            restore_config = message.content.get("restore_config", {})
            request_id = message.content.get("request_id")
            
            result = await self.v4_handler.restore_from_recovery_point(
                ext_id=ext_id,
                restore_config=restore_config,
                request_id=request_id
            )
            
            # Store in context if successful
            if result.get("success") and message.session_id:
                await self._store_operation_context(
                    session_id=message.session_id,
                    operation="restore_recovery_point",
                    result=result
                )
            
            return result
            
        except Exception as e:
            logger.error(f"Error restoring from recovery point: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _handle_replicate_recovery_point(self, message: MCPMessage) -> Dict[str, Any]:
        """
        Handle replicate recovery point request
        
        Args:
            message: MCP message
            
        Returns:
            Replication result with task ID
        """
        if not self.v4_handler:
            return {"success": False, "error": "V4 handler not initialized"}
        
        try:
            ext_id = message.content.get("ext_id")
            if not ext_id:
                return {"success": False, "error": "ext_id is required"}
            
            replication_config = message.content.get("replication_config", {})
            request_id = message.content.get("request_id")
            
            result = await self.v4_handler.replicate_recovery_point(
                ext_id=ext_id,
                replication_config=replication_config,
                request_id=request_id
            )
            
            # Store in context if successful
            if result.get("success") and message.session_id:
                await self._store_operation_context(
                    session_id=message.session_id,
                    operation="replicate_recovery_point",
                    result=result
                )
            
            return result
            
        except Exception as e:
            logger.error(f"Error replicating recovery point: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _store_operation_context(
        self,
        session_id: str,
        operation: str,
        result: Dict[str, Any]
    ):
        """
        Store recovery point operation in session context
        
        Args:
            session_id: Session ID
            operation: Operation name
            result: Operation result
        """
        if session_id not in self.context_store:
            self.context_store[session_id] = []
        
        context_entry = {
            "timestamp": self._get_timestamp(),
            "type": "recovery_point_operation",
            "operation": operation,
            "task_id": result.get("task_id"),
            "success": result.get("success"),
            "endpoint": result.get("endpoint")
        }
        
        self.context_store[session_id].append(context_entry)
        logger.info(f"Stored {operation} context for session: {session_id}")
    
    def _get_timestamp(self) -> str:
        """Get current timestamp as ISO format string"""
        from datetime import datetime
        return datetime.now().isoformat()
    
    # ==================== ENTITY HANDLERS ====================
    
    async def _handle_list_vms(self, message: MCPMessage) -> Dict[str, Any]:
        """
        Handle list VMs request
        
        Args:
            message: MCP message
            
        Returns:
            List of VMs
        """
        if not self.v4_handler:
            return {"success": False, "error": "V4 handler not initialized"}
        
        try:
            params = message.content.get("parameters", {})
            result = await self.v4_handler.list_vms(**params)
            
            # Cache the result
            if result.get("success") and message.session_id:
                cache_key = f"{message.session_id}_vms_list"
                self.recovery_points_cache[cache_key] = {
                    "timestamp": self._get_timestamp(),
                    "data": result.get("data")
                }
            
            return result
            
        except Exception as e:
            logger.error(f"Error listing VMs: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _handle_list_volume_groups(self, message: MCPMessage) -> Dict[str, Any]:
        """
        Handle list volume groups request
        
        Args:
            message: MCP message
            
        Returns:
            List of volume groups
        """
        if not self.v4_handler:
            return {"success": False, "error": "V4 handler not initialized"}
        
        try:
            params = message.content.get("parameters", {})
            result = await self.v4_handler.list_volume_groups(**params)
            
            # Cache the result
            if result.get("success") and message.session_id:
                cache_key = f"{message.session_id}_vgs_list"
                self.recovery_points_cache[cache_key] = {
                    "timestamp": self._get_timestamp(),
                    "data": result.get("data")
                }
            
            return result
            
        except Exception as e:
            logger.error(f"Error listing volume groups: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def _handle_get_entity_protection_summary(self, message: MCPMessage) -> Dict[str, Any]:
        """
        Handle entity protection summary request
        
        Provides a comprehensive analysis of which VMs and VGs are protected
        (have recovery points) and which are not.
        
        Args:
            message: MCP message
            
        Returns:
            Protection summary with statistics and entity lists
        """
        if not self.v4_handler:
            return {"success": False, "error": "V4 handler not initialized"}
        
        try:
            params = message.content.get("parameters", {})
            result = await self.v4_handler.get_entity_protection_summary(**params)
            
            # Cache the result
            if result.get("success") and message.session_id:
                cache_key = f"{message.session_id}_protection_summary"
                self.recovery_points_cache[cache_key] = {
                    "timestamp": self._get_timestamp(),
                    "data": result
                }
            
            return result
            
        except Exception as e:
            logger.error(f"Error getting entity protection summary: {str(e)}")
            return {"success": False, "error": str(e)}


# Example usage
async def test_mcp_server():
    """Test function for MCP Server"""
    server = MCPServer()
    
    # Create session
    create_msg = MCPMessage(
        message_type=MCPMessageType.REQUEST.value,
        content={
            "action": "create_session",
            "user_id": "test_user"
        }
    )
    
    response = await server.process_message(create_msg)
    print("Create Session:", response)
    
    session_id = response.content.get("session_id")
    
    # Update context
    update_msg = MCPMessage(
        message_type=MCPMessageType.REQUEST.value,
        content={
            "action": "update_context",
            "context_data": {"prompt": "Test prompt", "response": "Test response"}
        },
        session_id=session_id
    )
    
    response = await server.process_message(update_msg)
    print("Update Context:", response)
    
    # Get stats
    stats = server.get_session_stats()
    print("Server Stats:", stats)


if __name__ == "__main__":
    import asyncio
    asyncio.run(test_mcp_server())

