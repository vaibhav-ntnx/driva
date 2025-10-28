"""
LangChain Tools
Defines tools for the LangChain agent to interact with V4 APIs
"""

from typing import Optional, List, Dict, Any
from langchain.tools import StructuredTool
from pydantic import BaseModel, Field
import logging

logger = logging.getLogger(__name__)


# Tool Input Schemas
class ListRecoveryPointsInput(BaseModel):
    """Input for listing recovery points."""
    page: Optional[int] = Field(None, description="Page number")
    limit: Optional[int] = Field(None, description="Items per page")
    filter_expr: Optional[str] = Field(None, description="Filter expression")


class GetRecoveryPointInput(BaseModel):
    """Input for getting a recovery point."""
    ext_id: str = Field(..., description="Recovery point UUID")


class CreateRecoveryPointInput(BaseModel):
    """Input for creating a recovery point."""
    name: str = Field(..., description="Recovery point name")
    vm_ext_ids: List[str] = Field(..., description="List of VM UUIDs")


class DeleteRecoveryPointInput(BaseModel):
    """Input for deleting a recovery point."""
    ext_id: str = Field(..., description="Recovery point UUID")


class RestoreRecoveryPointInput(BaseModel):
    """Input for restoring from recovery point."""
    recovery_point_ext_id: str = Field(..., description="Recovery point UUID")
    cluster_ext_id: str = Field(..., description="Target cluster UUID")


class ReplicateRecoveryPointInput(BaseModel):
    """Input for replicating recovery point."""
    recovery_point_ext_id: str = Field(..., description="Recovery point UUID")
    pc_ext_id: str = Field(..., description="Prism Central UUID")
    cluster_ext_id: str = Field(..., description="Target cluster UUID")


class GetProtectedResourceInput(BaseModel):
    """Input for getting protected resource."""
    ext_id: str = Field(..., description="Protected resource UUID")


def create_langchain_tools(v4_handler, mcp_server) -> List[StructuredTool]:
    """
    Create LangChain tools from V4 API handlers.
    
    Args:
        v4_handler: V4 endpoints handler instance
        mcp_server: MCP server instance
        
    Returns:
        List of LangChain tools
    """
    tools = []
    
    # List Recovery Points Tool
    def list_recovery_points_handler(
        page: Optional[int] = None,
        limit: Optional[int] = None,
        filter_expr: Optional[str] = None
    ) -> str:
        """List recovery points with optional filtering."""
        try:
            params = {}
            if page:
                params["page"] = page
            if limit:
                params["limit"] = limit
            if filter_expr:
                params["filter"] = filter_expr
            
            # Call through MCP server or directly
            if mcp_server and hasattr(mcp_server.v4_handler, 'list_recovery_points'):
                from typing import MCPMessage
                from mcp_server import MCPMessageType
                
                message = MCPMessage(
                    message_type=MCPMessageType.REQUEST.value,
                    content={
                        "action": "list_recovery_points",
                        "parameters": params
                    }
                )
                result = await mcp_server.process_message(message)
                return result.content.get("result", {})
            
            return "Tool not available"
        except Exception as e:
            logger.error(f"Error in list_recovery_points: {e}")
            return f"Error: {str(e)}"
    
    tools.append(
        StructuredTool(
            name="list_recovery_points",
            description="List all recovery points with optional filtering. Use this to query available snapshots and backup points.",
            func=list_recovery_points_handler,
            args_schema=ListRecoveryPointsInput
        )
    )
    
    # Get Recovery Point Tool
    def get_recovery_point_handler(ext_id: str) -> str:
        """Get details of a specific recovery point."""
        try:
            # Implementation would call V4 handler
            return f"Getting recovery point: {ext_id}"
        except Exception as e:
            logger.error(f"Error in get_recovery_point: {e}")
            return f"Error: {str(e)}"
    
    tools.append(
        StructuredTool(
            name="get_recovery_point",
            description="Get details of a specific recovery point by UUID. Use this to retrieve snapshot information.",
            func=get_recovery_point_handler,
            args_schema=GetRecoveryPointInput
        )
    )
    
    # Create Recovery Point Tool
    def create_recovery_point_handler(
        name: str,
        vm_ext_ids: List[str]
    ) -> str:
        """Create a recovery point for VMs."""
        try:
            # Implementation would call V4 handler
            return f"Creating recovery point: {name} for {len(vm_ext_ids)} VMs"
        except Exception as e:
            logger.error(f"Error in create_recovery_point: {e}")
            return f"Error: {str(e)}"
    
    tools.append(
        StructuredTool(
            name="create_recovery_point",
            description="Create a new recovery point (snapshot) for specified VMs. Requires approval for production systems.",
            func=create_recovery_point_handler,
            args_schema=CreateRecoveryPointInput
        )
    )
    
    # Delete Recovery Point Tool
    def delete_recovery_point_handler(ext_id: str) -> str:
        """Delete a recovery point. Requires human approval."""
        try:
            # Implementation would call V4 handler
            # This operation requires approval
            return f"Deleting recovery point: {ext_id} (requires approval)"
        except Exception as e:
            logger.error(f"Error in delete_recovery_point: {e}")
            return f"Error: {str(e)}"
    
    tools.append(
        StructuredTool(
            name="delete_recovery_point",
            description="Delete a recovery point. This is a CRITICAL operation that requires human approval.",
            func=delete_recovery_point_handler,
            args_schema=DeleteRecoveryPointInput
        )
    )
    
    # Restore Recovery Point Tool
    def restore_recovery_point_handler(
        recovery_point_ext_id: str,
        cluster_ext_id: str
    ) -> str:
        """Restore VMs from a recovery point. Requires approval."""
        try:
            # Implementation would call V4 handler
            # This operation requires approval
            return (
                f"Restoring recovery point {recovery_point_ext_id} "
                f"to cluster {cluster_ext_id} (requires approval)"
            )
        except Exception as e:
            logger.error(f"Error in restore_recovery_point: {e}")
            return f"Error: {str(e)}"
    
    tools.append(
        StructuredTool(
            name="restore_recovery_point",
            description="Restore VMs and volumes from a recovery point to a target cluster. This is a CRITICAL operation.",
            func=restore_recovery_point_handler,
            args_schema=RestoreRecoveryPointInput
        )
    )
    
    # Replicate Recovery Point Tool
    def replicate_recovery_point_handler(
        recovery_point_ext_id: str,
        pc_ext_id: str,
        cluster_ext_id: str
    ) -> str:
        """Replicate recovery point to another location."""
        try:
            # Implementation would call V4 handler
            return (
                f"Replicating recovery point {recovery_point_ext_id} "
                f"to PC {pc_ext_id} cluster {cluster_ext_id}"
            )
        except Exception as e:
            logger.error(f"Error in replicate_recovery_point: {e}")
            return f"Error: {str(e)}"
    
    tools.append(
        StructuredTool(
            name="replicate_recovery_point",
            description="Replicate a recovery point to another Prism Central/cluster.",
            func=replicate_recovery_point_handler,
            args_schema=ReplicateRecoveryPointInput
        )
    )
    
    logger.info(f"Created {len(tools)} LangChain tools")
    return tools

