"""
Response Formatter Module
Handles formatting and summarization of V4 API responses for human readability
Uses hybrid approach: Templates for write operations, LLM for read operations
Owner: @Vaibhav
"""

import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class ResponseFormatter:
    """Formats API responses into human-readable messages"""
    
    def __init__(self, ai_client):
        """
        Initialize response formatter with AI client for summarization
        
        Args:
            ai_client: AI client instance (TogetherAI or NAI) for LLM summarization
        """
        self.ai_client = ai_client
        logger.info("ResponseFormatter initialized")
    
    # ==================== WRITE OPERATION TEMPLATES ====================
    
    WRITE_TEMPLATES = {
        "restore_from_recovery_point": {
            "success": "✓ Restore operation initiated successfully. Task ID: {task_id}. You can track the progress using this task ID.",
            "error": "✗ Failed to initiate restore operation. {error_message}"
        },
        "create_recovery_point": {
            "success": "✓ Recovery point creation initiated successfully. Task ID: {task_id}. The snapshot is being created.",
            "error": "✗ Failed to create recovery point. {error_message}"
        },
        "delete_recovery_point_by_id": {
            "success": "✓ Recovery point deletion initiated successfully. Task ID: {task_id}. The recovery point is being deleted.",
            "error": "✗ Failed to delete recovery point. {error_message}"
        },
        "replicate_recovery_point": {
            "success": "✓ Replication operation initiated successfully. Task ID: {task_id}. The recovery point is being replicated.",
            "error": "✗ Failed to initiate replication. {error_message}"
        },
        "set_recovery_point_expiration_time": {
            "success": "✓ Expiration time update initiated successfully. Task ID: {task_id}. The expiration time is being updated.",
            "error": "✗ Failed to update expiration time. {error_message}"
        },
        "execute_write_action": {
            "success": "✓ Operation completed successfully. Task ID: {task_id}.",
            "error": "✗ Operation failed. {error_message}"
        },
        "execute_delete_action": {
            "success": "✓ Delete operation completed successfully. Task ID: {task_id}.",
            "error": "✗ Delete operation failed. {error_message}"
        },
        "default_write": {
            "success": "✓ Operation initiated successfully. Task ID: {task_id}.",
            "error": "✗ Operation failed. {error_message}"
        }
    }
    
    # ==================== SUMMARIZATION PROMPTS ====================
    
    READ_SUMMARY_PROMPTS = {
        "list_recovery_points": """Summarize the following recovery points data in a clear, concise format.
Focus on: number of recovery points, their IDs, creation times, and associated clusters.
Keep it brief and human-readable.

Data: {data}

Provide a natural language summary.""",
        
        "get_recovery_point_by_id": """Summarize this specific recovery point information.
Highlight these key fields: VM UUID, VM creation time, and Cluster UUID.
Keep it concise and easy to understand.

Data: {data}

Provide a natural language summary focusing on the key fields mentioned.""",
        
        "get_vm_recovery_point": """Summarize this VM recovery point information.
Highlight: VM UUID, VM creation time, and Cluster UUID.
Keep it brief and clear.

Data: {data}

Provide a natural language summary.""",
        
        "execute_read_action": """Summarize the following data in a clear, human-readable format.
Focus on the most important information and key identifiers.
Keep it concise.

Data: {data}

Provide a natural language summary.""",
        
        "list_vms": """Summarize the list of VMs in a clear format.
Focus on: total number of VMs, their names and IDs.
Keep it brief and organized.

Data: {data}

Provide a natural language summary.""",
        
        "list_volume_groups": """Summarize the list of volume groups in a clear format.
Focus on: total number of VGs, their names and IDs.
Keep it brief and organized.

Data: {data}

Provide a natural language summary.""",
        
        "get_entity_protection_summary": """Create a comprehensive protection status report based on this data.
Present the information in this structure:
1. Overall Statistics (total entities, protection percentage)
2. Protected Entities (count and names of VMs and VGs)
3. Unprotected Entities (count and names of VMs and VGs that need protection)
4. Recommendations if there are unprotected entities

Make it clear, actionable, and easy to understand.

Data: {data}

Provide a well-formatted summary that helps administrators understand their protection coverage.""",
        
        "default_read": """Summarize the following data in a clear, human-readable format.
Extract and present the most important information.

Data: {data}

Provide a concise, natural language summary."""
    }
    
    ERROR_SUMMARY_PROMPT = """Make this error message more user-friendly and understandable.
Original error: {error}

Provide a clear, helpful error message that a non-technical user can understand."""
    
    # ==================== PUBLIC METHODS ====================
    
    async def format_response(
        self,
        action_type: str,
        method_name: Optional[str],
        result: Dict[str, Any],
        endpoint: Optional[str] = None
    ) -> str:
        """
        Format API response into human-readable message
        
        Args:
            action_type: Type of action (read, write, delete, restore, etc.)
            method_name: Specific method name if available
            result: API result dictionary
            endpoint: Endpoint path if available
            
        Returns:
            Human-readable formatted message
        """
        try:
            # Check if operation was successful
            success = result.get("success", False)
            
            if not success:
                # Format error message
                return await self._format_error(result)
            
            # Route to appropriate formatter based on action type
            if action_type in ["write", "delete", "restore", "replicate"]:
                return self._format_write_response(method_name, result)
            elif action_type == "read":
                return await self._format_read_response(method_name, result)
            else:
                # Default formatting
                return "Operation completed successfully."
                
        except Exception as e:
            logger.error(f"Error formatting response: {str(e)}")
            return f"Operation completed, but response formatting failed: {str(e)}"
    
    # ==================== PRIVATE METHODS ====================
    
    def _format_write_response(
        self,
        method_name: Optional[str],
        result: Dict[str, Any]
    ) -> str:
        """
        Format write operation response using templates
        
        Args:
            method_name: Name of the method executed
            result: API result dictionary
            
        Returns:
            Formatted success message with task ID
        """
        # Extract task ID from response
        task_id = result.get("task_id")
        if not task_id:
            # Try to extract from nested data
            data = result.get("data", {})
            if isinstance(data, dict):
                task_data = data.get("data", {})
                task_id = task_data.get("extId", "N/A")
        
        # Get appropriate template
        template_key = method_name if method_name in self.WRITE_TEMPLATES else "default_write"
        template = self.WRITE_TEMPLATES[template_key]["success"]
        
        # Format message
        message = template.format(task_id=task_id or "N/A")
        
        logger.info(f"Formatted write response: {message}")
        return message
    
    async def _format_read_response(
        self,
        method_name: Optional[str],
        result: Dict[str, Any]
    ) -> str:
        """
        Format read operation response using LLM summarization
        
        Args:
            method_name: Name of the method executed
            result: API result dictionary
            
        Returns:
            LLM-generated summary of the data
        """
        try:
            # Extract data from result
            # For protection summary, data is in root (summary, protected_vms, etc.)
            if method_name == "get_entity_protection_summary":
                data = {
                    "summary": result.get("summary", {}),
                    "protected_vms": result.get("protected_vms", []),
                    "unprotected_vms": result.get("unprotected_vms", []),
                    "protected_vgs": result.get("protected_vgs", []),
                    "unprotected_vgs": result.get("unprotected_vgs", [])
                }
            else:
                data = result.get("data", {})
            
            # Handle empty data
            if not data:
                return "No data found."
            
            # Get appropriate prompt template
            template_key = method_name if method_name in self.READ_SUMMARY_PROMPTS else "default_read"
            prompt = self.READ_SUMMARY_PROMPTS[template_key]
            
            # Format prompt with data
            formatted_prompt = prompt.format(data=str(data)[:5000])  # Limit data size
            
            # Get LLM summary
            logger.info(f"Requesting LLM summary for {method_name}")
            summary_response = await self.ai_client.get_inference(
                prompt=formatted_prompt,
                temperature=0.3,  # Lower temperature for more consistent summaries
                max_tokens=300
            )
            
            summary = summary_response.get("text", "").strip()
            
            logger.info(f"Generated summary: {summary[:100]}...")
            return summary
            
        except Exception as e:
            logger.error(f"Error generating LLM summary: {str(e)}")
            # Fallback to basic summary
            return self._basic_summary(result)
    
    async def _format_error(self, result: Dict[str, Any]) -> str:
        """
        Format error message using LLM to make it user-friendly
        
        Args:
            result: API result dictionary with error information
            
        Returns:
            User-friendly error message
        """
        try:
            # Extract error information
            error = result.get("error", "Unknown error")
            message = result.get("message", "")
            details = result.get("details", "")
            
            # Combine error information
            error_text = f"{error}. {message} {details}".strip()
            
            # Use LLM to make error user-friendly
            prompt = self.ERROR_SUMMARY_PROMPT.format(error=error_text)
            
            logger.info("Requesting LLM to format error message")
            error_response = await self.ai_client.get_inference(
                prompt=prompt,
                temperature=0.3,
                max_tokens=200
            )
            
            friendly_error = error_response.get("text", "").strip()
            
            logger.info(f"Generated friendly error: {friendly_error}")
            return f"✗ {friendly_error}"
            
        except Exception as e:
            logger.error(f"Error formatting error message: {str(e)}")
            # Fallback to basic error format
            return f"✗ Operation failed: {result.get('error', 'Unknown error')}"
    
    def _basic_summary(self, result: Dict[str, Any]) -> str:
        """
        Create basic summary without LLM (fallback)
        
        Args:
            result: API result dictionary
            
        Returns:
            Basic text summary
        """
        data = result.get("data", {})
        
        # Try to extract key information
        if isinstance(data, dict):
            if "data" in data and isinstance(data["data"], list):
                count = len(data["data"])
                return f"Retrieved {count} item(s) successfully."
            elif "data" in data and isinstance(data["data"], dict):
                return "Retrieved item details successfully."
        
        return "Data retrieved successfully."
    
    # ==================== UTILITY METHODS ====================
    
    @staticmethod
    def extract_key_fields(data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract key fields from recovery point data
        
        Args:
            data: Raw data dictionary
            
        Returns:
            Dictionary with extracted key fields
        """
        key_fields = {}
        
        # Navigate nested structure
        if isinstance(data, dict):
            data_obj = data.get("data", {})
            if isinstance(data_obj, dict):
                # Extract VM UUID
                vm_info = data_obj.get("vmInfo", {})
                if vm_info:
                    key_fields["vm_uuid"] = vm_info.get("extId", "N/A")
                
                # Extract creation time
                key_fields["creation_time"] = data_obj.get("creationTime", "N/A")
                
                # Extract cluster UUID
                key_fields["cluster_uuid"] = data_obj.get("clusterExtId", "N/A")
        
        return key_fields


# Example usage and testing
async def test_response_formatter():
    """Test function for response formatter"""
    from together_ai_integration import TogetherAIClient
    
    ai_client = TogetherAIClient()
    formatter = ResponseFormatter(ai_client)
    
    try:
        print("=" * 80)
        print("Testing Response Formatter")
        print("=" * 80)
        
        # Test 1: Write operation (restore)
        print("\n1. Testing write operation formatting:")
        write_result = {
            "success": True,
            "data": {
                "data": {
                    "extId": "ZXJnb24=:fb23653e-9e77-49cf-87b8-96f8de3022e2"
                }
            },
            "task_id": "ZXJnb24=:fb23653e-9e77-49cf-87b8-96f8de3022e2"
        }
        message = await formatter.format_response(
            action_type="restore",
            method_name="restore_from_recovery_point",
            result=write_result
        )
        print(f"   {message}")
        
        # Test 2: Read operation (list)
        print("\n2. Testing read operation formatting:")
        read_result = {
            "success": True,
            "data": {
                "data": [
                    {"extId": "rp-1", "creationTime": "2024-01-01T10:00:00Z"},
                    {"extId": "rp-2", "creationTime": "2024-01-02T10:00:00Z"}
                ]
            }
        }
        message = await formatter.format_response(
            action_type="read",
            method_name="list_recovery_points",
            result=read_result
        )
        print(f"   {message}")
        
        # Test 3: Error formatting
        print("\n3. Testing error formatting:")
        error_result = {
            "success": False,
            "error": "HTTP 404",
            "message": "Recovery point not found"
        }
        message = await formatter.format_response(
            action_type="read",
            method_name="get_recovery_point_by_id",
            result=error_result
        )
        print(f"   {message}")
        
        print("\n" + "=" * 80)
        
    except Exception as e:
        print(f"Error during testing: {str(e)}")
    finally:
        if hasattr(ai_client, 'close'):
            await ai_client.close()


if __name__ == "__main__":
    import asyncio
    asyncio.run(test_response_formatter())

