"""
LLaMA Agent Module
Implements agentic approach using LLaMA Agent library with LangChain
Supports Recovery Points API operations
Owner: @abhishek.kumar5
"""

import logging
import json
import re
from typing import Dict, Any, List, Optional
from enum import Enum

logger = logging.getLogger(__name__)


class ActionType(Enum):
    """Enum for different action types"""
    READ = "read"
    WRITE = "write"
    DELETE = "delete"
    RESTORE = "restore"
    REPLICATE = "replicate"
    NONE = "none"


class LLaMAAgent:
    """
    Agent that analyzes user intent and determines appropriate actions
    Uses LLaMA-based reasoning to understand prompts and map them to actions
    """
    
    def __init__(self):
        """Initialize LLaMA Agent with Recovery Points support"""
        self.intent_patterns = self._load_intent_patterns()
        self.resource_patterns = self._load_resource_patterns()
        logger.info("LLaMA Agent initialized with Recovery Points support")
    
    def _load_intent_patterns(self) -> Dict[str, List[str]]:
        """
        Load intent patterns for different action types including recovery points
        
        Returns:
            Dictionary mapping action types to keyword patterns
        """
        return {
            "read": [
                r"get|fetch|retrieve|show|display|list|find|search|query|view",
                r"what is|what are|tell me|show me",
                r"status|information|details|data"
            ],
            "write": [
                r"create|add|insert|new|register|save|store|take|capture",
                r"update|modify|change|edit|set|configure",
                r"post|put|patch"
            ],
            "delete": [
                r"delete|remove|drop|clear|erase|cleanup"
            ],
            "restore": [
                r"restore|recover|rollback|revert|bring back"
            ],
            "replicate": [
                r"replicate|sync|copy|mirror|duplicate|backup to"
            ]
        }
    
    def _load_resource_patterns(self) -> Dict[str, List[str]]:
        """
        Load resource type patterns for recovery points and entities
        
        Returns:
            Dictionary mapping resource types to keyword patterns
        """
        return {
            "recovery_point": [
                r"recovery point|snapshot|backup|restore point",
                r"rp|snap|checkpoint"
            ],
            "vm_recovery_point": [
                r"vm snapshot|vm recovery point|virtual machine snapshot",
                r"vm backup|vm restore point"
            ],
            "vm": [
                r"\bvm\b|virtual machine|vms\b",
                r"virtual machines"
            ],
            "volume_group": [
                r"volume group|vg\b|vgs\b|volume groups",
                r"storage group|disk group"
            ],
            "protection_summary": [
                r"protection|protected|unprotected|coverage",
                r"entity protection|protection status|protection summary",
                r"which entities are protected|what is protected",
                r"backup coverage|backup status"
            ]
        }
    
    async def analyze_intent(
        self,
        user_prompt: str,
        model_response: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Analyze user intent and determine the appropriate action
        
        Args:
            user_prompt: Original user prompt
            model_response: Response from the AI model
            
        Returns:
            Dictionary containing action type, endpoint, parameters, and method name
        """
        try:
            logger.info(f"Analyzing intent for prompt: {user_prompt[:50]}...")
            
            # Add prompt to model_response for resource type detection
            model_response_with_prompt = {**model_response, "prompt": user_prompt}
            
            # Extract action type from prompt
            action_type = self._determine_action_type(user_prompt)
            
            # Extract entities and parameters
            entities = self._extract_entities(user_prompt)
            
            # Map to appropriate endpoint
            endpoint_info = self._map_to_endpoint(action_type, entities, model_response_with_prompt)
            
            result = {
                "action_type": action_type.value,
                "endpoint": endpoint_info.get("endpoint"),
                "method": endpoint_info.get("method"),  # Add method name for recovery points
                "parameters": endpoint_info.get("parameters", {}),
                "data": endpoint_info.get("data", {}),
                "confidence": endpoint_info.get("confidence", 0.0),
                "reasoning": endpoint_info.get("reasoning", "")
            }
            
            logger.info(f"Intent analysis complete. Action: {action_type.value}, Resource: {endpoint_info.get('endpoint')}")
            return result
            
        except Exception as e:
            logger.error(f"Error analyzing intent: {str(e)}")
            return {
                "action_type": ActionType.NONE.value,
                "endpoint": None,
                "method": None,
                "parameters": {},
                "data": {},
                "confidence": 0.0,
                "reasoning": f"Error: {str(e)}"
            }
    
    def _determine_action_type(self, prompt: str) -> ActionType:
        """
        Determine the action type from the prompt
        
        Args:
            prompt: User prompt
            
        Returns:
            ActionType enum
        """
        prompt_lower = prompt.lower()
        
        # Check for specific recovery point actions first (higher priority)
        # Check replicate BEFORE restore (replicate is more specific)
        if re.search(r'\breplicate\b|\bsync\b|\bmirror\b|\bcopy\s+.*\s+to\b', prompt_lower):
            return ActionType.REPLICATE
        
        if re.search(r'\brestore\b|\brecover\b|\brollback\b|\brevert\b', prompt_lower):
            return ActionType.RESTORE
        
        # Check for other action types
        for action, patterns in self.intent_patterns.items():
            # Skip restore and replicate as they're already checked
            if action in ["restore", "replicate"]:
                continue
            for pattern in patterns:
                if re.search(pattern, prompt_lower):
                    logger.debug(f"Matched action '{action}' with pattern: {pattern}")
                    return ActionType[action.upper()]
        
        # Default to READ for questions
        if any(q in prompt_lower for q in ["?", "what", "how", "when", "where", "who"]):
            return ActionType.READ
        
        return ActionType.NONE
    
    def _extract_entities(self, prompt: str) -> Dict[str, Any]:
        """
        Extract entities and parameters from the prompt including recovery point specific data
        
        Args:
            prompt: User prompt
            
        Returns:
            Dictionary of extracted entities
        """
        entities = {}
        prompt_lower = prompt.lower()
        
        # Extract recovery point specific entities
        
        # Extract UUID/ExtId patterns (common in Nutanix APIs)
        uuid_match = re.search(r'\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b', prompt)
        if uuid_match:
            entities["ext_id"] = uuid_match.group(0)
        
        # Extract simple ext_id patterns (alphanumeric with hyphens)
        if not uuid_match:
            # Try explicit ext_id pattern
            ext_id_match = re.search(r'\bext[_-]?id[:\s=]+([a-zA-Z0-9-]+)\b', prompt_lower)
            if ext_id_match:
                entities["ext_id"] = ext_id_match.group(1)
            else:
                # Try to extract ID after "recovery point", "snapshot", etc.
                id_patterns = [
                    r'(?:recovery point|snapshot|rp|backup)\s+([a-zA-Z0-9-]+)',
                    r'(?:from|with|id)\s+([a-zA-Z0-9-]+)'
                ]
                for pattern in id_patterns:
                    match = re.search(pattern, prompt_lower)
                    if match:
                        potential_id = match.group(1)
                        # Only use if it looks like an ID (contains hyphens or is alphanumeric)
                        if '-' in potential_id or len(potential_id) > 6:
                            entities["ext_id"] = potential_id
                            break
        
        # Extract snapshot/recovery point names
        name_patterns = [
            r'(?:name|called|named)\s+["\']?([a-zA-Z0-9_-]+)["\']?',
            r'snapshot\s+["\']?([a-zA-Z0-9_-]+)["\']?',
            r'recovery point\s+["\']?([a-zA-Z0-9_-]+)["\']?'
        ]
        for pattern in name_patterns:
            name_match = re.search(pattern, prompt_lower)
            if name_match:
                entities["name"] = name_match.group(1)
                break
        
        # Extract limit for listing
        limit_match = re.search(r'(?:limit|first|top)\s+(\d+)', prompt_lower)
        if limit_match:
            entities["limit"] = int(limit_match.group(1))
        elif any(word in prompt_lower for word in ["all", "every"]):
            entities["limit"] = 100  # Default large limit for "all"
        
        # Extract page number
        page_match = re.search(r'page\s+(\d+)', prompt_lower)
        if page_match:
            entities["page"] = int(page_match.group(1))
        
        # Extract cluster references
        if "cluster" in prompt_lower:
            cluster_match = re.search(r'cluster[:\s]+([a-zA-Z0-9-]+)', prompt_lower)
            if cluster_match:
                entities["cluster_id"] = cluster_match.group(1)
        
        # Extract VM references
        if "vm" in prompt_lower or "virtual machine" in prompt_lower:
            vm_match = re.search(r'vm[:\s]+([a-zA-Z0-9-]+)', prompt_lower)
            if vm_match:
                entities["vm_id"] = vm_match.group(1)
        
        # Common entities
        id_match = re.search(r'\b(?:id|ID)[\s:=]+(\d+)\b', prompt)
        if id_match:
            entities["id"] = id_match.group(1)
        
        email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', prompt)
        if email_match:
            entities["email"] = email_match.group(0)
        
        date_match = re.search(r'\d{4}-\d{2}-\d{2}', prompt)
        if date_match:
            entities["date"] = date_match.group(0)
        
        logger.debug(f"Extracted entities: {entities}")
        return entities
    
    def _map_to_endpoint(
        self,
        action_type: ActionType,
        entities: Dict[str, Any],
        model_response: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Map the action type and entities to a specific V4 endpoint including recovery points
        
        Args:
            action_type: Type of action
            entities: Extracted entities
            model_response: AI model response
            
        Returns:
            Dictionary with endpoint information including method name for recovery points
        """
        # Determine resource type from entities or prompt
        resource_type = self._determine_resource_type(entities, model_response)
        
        # Recovery Points specific mapping
        if resource_type == "recovery_point":
            return self._map_recovery_point_endpoint(action_type, entities)
        
        # Entity operations mapping (VMs, VGs, Protection Summary)
        if resource_type in ["vm", "volume_group", "protection_summary"]:
            return self._map_entity_endpoint(action_type, resource_type, entities)
        
        # Generic endpoint mapping for other resources
        endpoint_map = {
            ActionType.READ: {
                "default": "/data",
                "user": "/users",
                "profile": "/profile",
                "account": "/account"
            },
            ActionType.WRITE: {
                "default": "/data",
                "user": "/users",
                "profile": "/profile",
                "account": "/account"
            },
            ActionType.DELETE: {
                "default": "/data",
                "user": "/users"
            }
        }
        
        # Get endpoint
        endpoints = endpoint_map.get(action_type, {})
        endpoint = endpoints.get(resource_type, endpoints.get("default"))
        
        # Build parameters/data
        if action_type == ActionType.READ:
            parameters = entities.copy()
            data = {}
        else:
            parameters = {}
            data = entities.copy()
        
        return {
            "endpoint": endpoint,
            "parameters": parameters,
            "data": data,
            "confidence": 0.75,
            "reasoning": f"Mapped {action_type.value} action to {endpoint}"
        }
    
    def _map_recovery_point_endpoint(
        self,
        action_type: ActionType,
        entities: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Map recovery point actions to specific V4 handler methods
        
        Args:
            action_type: Type of action
            entities: Extracted entities
            
        Returns:
            Dictionary with method name and parameters for recovery points API
        """
        # Map action types to recovery point methods
        if action_type == ActionType.READ:
            if "ext_id" in entities:
                # Get specific recovery point
                return {
                    "endpoint": "/recovery-points",
                    "method": "get_recovery_point_by_id",
                    "parameters": {"ext_id": entities["ext_id"]},
                    "data": {},
                    "confidence": 0.9,
                    "reasoning": "Getting specific recovery point by ID"
                }
            else:
                # List recovery points
                params = {}
                if "limit" in entities:
                    params["limit"] = entities["limit"]
                if "page" in entities:
                    params["page"] = entities["page"]
                if "cluster_id" in entities:
                    params["cluster_id"] = entities["cluster_id"]
                
                return {
                    "endpoint": "/recovery-points",
                    "method": "list_recovery_points",
                    "parameters": params,
                    "data": {},
                    "confidence": 0.9,
                    "reasoning": "Listing recovery points with filters"
                }
        
        elif action_type == ActionType.WRITE:
            # Create recovery point
            data = {}
            if "name" in entities:
                data["name"] = entities["name"]
            if "vm_id" in entities:
                data["vmRecoveryPoints"] = [{"vmExtId": entities["vm_id"]}]
            
            return {
                "endpoint": "/recovery-points",
                "method": "create_recovery_point",
                "parameters": {},
                "data": data,
                "confidence": 0.85,
                "reasoning": "Creating new recovery point"
            }
        
        elif action_type == ActionType.DELETE:
            # Delete recovery point
            if "ext_id" in entities:
                return {
                    "endpoint": "/recovery-points",
                    "method": "delete_recovery_point_by_id",
                    "parameters": {"ext_id": entities["ext_id"]},
                    "data": {},
                    "confidence": 0.9,
                    "reasoning": "Deleting recovery point by ID"
                }
        
        elif action_type == ActionType.RESTORE:
            # Restore from recovery point
            if "ext_id" in entities:
                return {
                    "endpoint": "/recovery-points",
                    "method": "restore_from_recovery_point",
                    "parameters": {"ext_id": entities["ext_id"]},
                    "data": {},
                    "confidence": 0.85,
                    "reasoning": "Restoring from recovery point"
                }
        
        elif action_type == ActionType.REPLICATE:
            # Replicate recovery point
            if "ext_id" in entities:
                data = {}
                if "cluster_id" in entities:
                    data["targetAvailabilityZoneExtId"] = entities["cluster_id"]
                
                return {
                    "endpoint": "/recovery-points",
                    "method": "replicate_recovery_point",
                    "parameters": {"ext_id": entities["ext_id"]},
                    "data": data,
                    "confidence": 0.85,
                    "reasoning": "Replicating recovery point to remote cluster"
                }
        
        # Default fallback
        return {
            "endpoint": "/recovery-points",
            "method": "list_recovery_points",
            "parameters": {"limit": 10},
            "data": {},
            "confidence": 0.5,
            "reasoning": "Defaulting to list recovery points"
        }
    
    def _map_entity_endpoint(
        self,
        action_type: ActionType,
        resource_type: str,
        entities: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Map entity operations (VMs, VGs, protection summary) to specific V4 handler methods
        
        Args:
            action_type: Type of action
            resource_type: Type of resource (vm, volume_group, protection_summary)
            entities: Extracted entities
            
        Returns:
            Dictionary with method name and parameters for entity operations
        """
        # Protection summary always uses READ action
        if resource_type == "protection_summary":
            params = {}
            if "vm_limit" in entities:
                params["vm_limit"] = entities["vm_limit"]
            if "vg_limit" in entities:
                params["vg_limit"] = entities["vg_limit"]
            
            return {
                "endpoint": "/vms and /volume-groups",  # Uses list endpoints
                "method": "get_entity_protection_summary",
                "parameters": params,
                "data": {},
                "confidence": 0.95,
                "reasoning": "Getting entity protection summary using list VM and VG endpoints"
            }
        
        # VM operations
        elif resource_type == "vm":
            if action_type == ActionType.READ:
                params = {}
                if "limit" in entities:
                    params["limit"] = entities["limit"]
                if "page" in entities:
                    params["page"] = entities["page"]
                if "filter" in entities:
                    params["filter"] = entities["filter"]
                
                return {
                    "endpoint": "/vms",
                    "method": "list_vms",
                    "parameters": params,
                    "data": {},
                    "confidence": 0.9,
                    "reasoning": "Listing VMs"
                }
        
        # Volume Group operations
        elif resource_type == "volume_group":
            if action_type == ActionType.READ:
                params = {}
                if "limit" in entities:
                    params["limit"] = entities["limit"]
                if "page" in entities:
                    params["page"] = entities["page"]
                if "filter" in entities:
                    params["filter"] = entities["filter"]
                if "expand" in entities:
                    params["expand"] = entities["expand"]
                
                return {
                    "endpoint": "/volume-groups",
                    "method": "list_volume_groups",
                    "parameters": params,
                    "data": {},
                    "confidence": 0.9,
                    "reasoning": "Listing volume groups"
                }
        
        # Default fallback
        return {
            "endpoint": "/data",
            "method": "execute_read_action",
            "parameters": {},
            "data": {},
            "confidence": 0.3,
            "reasoning": "Unknown entity operation"
        }
    
    def _determine_resource_type(
        self,
        entities: Dict[str, Any],
        model_response: Dict[str, Any]
    ) -> str:
        """
        Determine the resource type from entities and model response including recovery points
        
        Args:
            entities: Extracted entities
            model_response: AI model response
            
        Returns:
            Resource type string
        """
        # Get the original prompt from context (stored in model_response if available)
        prompt_text = model_response.get("prompt", "").lower()
        response_text = model_response.get("text", "").lower()
        combined_text = f"{prompt_text} {response_text}"
        
        # Check for protection summary patterns first (highest priority for specific queries)
        if "protection_summary" in self.resource_patterns:
            for pattern in self.resource_patterns["protection_summary"]:
                if re.search(pattern, combined_text):
                    logger.debug(f"Detected resource type: protection_summary")
                    return "protection_summary"
        
        # Check for recovery point patterns (high priority)
        if "recovery_point" in self.resource_patterns:
            for pattern in self.resource_patterns["recovery_point"]:
                if re.search(pattern, combined_text):
                    logger.debug(f"Detected resource type: recovery_point")
                    return "recovery_point"
        
        # Check for other resource types (VM, VG, etc.)
        for resource_type, patterns in self.resource_patterns.items():
            if resource_type in ["protection_summary", "recovery_point"]:
                continue  # Already checked above
            for pattern in patterns:
                if re.search(pattern, combined_text):
                    logger.debug(f"Detected resource type: {resource_type}")
                    return resource_type
        
        # Check if entities contain specific resource indicators
        if "ext_id" in entities:
            # ExtId typically indicates recovery point in our context
            return "recovery_point"
        
        if "email" in entities or ("name" in entities and "vm_id" not in entities):
            return "user"
        
        # Check model response text for other resource types
        if any(word in combined_text for word in ["user", "account", "profile"]):
            return "user"
        
        return "default"
    
    async def plan_multi_step_action(
        self,
        user_prompt: str,
        model_response: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Plan a multi-step action sequence for complex requests
        
        Args:
            user_prompt: User prompt
            model_response: AI model response
            
        Returns:
            List of action steps
        """
        # TODO: Implement multi-step action planning
        # This would break down complex requests into multiple API calls
        logger.info("Multi-step action planning not yet implemented")
        return []
    
    def update_knowledge_base(self, feedback: Dict[str, Any]):
        """
        Update agent's knowledge base based on feedback
        
        Args:
            feedback: Feedback on agent's performance
        """
        # TODO: Implement learning mechanism
        logger.info("Knowledge base update not yet implemented")


# Example usage
async def test_llama_agent():
    """Test function for LLaMA Agent with Recovery Points support"""
    agent = LLaMAAgent()
    
    print("=" * 80)
    print("LLaMA Agent Test - Recovery Points Support")
    print("=" * 80)
    
    test_prompts = [
        # Recovery Points operations
        "List all snapshots",
        "Show me the first 5 recovery points",
        "Get recovery point with ext_id abc-123-def",
        "Create a snapshot named my-backup",
        "Create a snapshot for VM vm-uuid-123",
        "Delete recovery point abc-123-def",
        "Restore from snapshot xyz-456-abc",
        "Replicate recovery point abc-123 to cluster cluster-456",
        
        # Generic operations (for comparison)
        "Show me all users",
        "Create a new user with name John Doe",
        "Delete user with ID 123",
    ]
    
    for i, prompt in enumerate(test_prompts, 1):
        result = await agent.analyze_intent(
            user_prompt=prompt,
            model_response={"text": "I'll help you with that."}
        )
        print(f"\n{i}. Prompt: {prompt}")
        print(f"   Action: {result['action_type']}")
        print(f"   Endpoint: {result['endpoint']}")
        if result.get('method'):
            print(f"   Method: {result['method']}")
        print(f"   Parameters: {result['parameters']}")
        if result['data']:
            print(f"   Data: {result['data']}")
        print(f"   Confidence: {result['confidence']}")
        print(f"   Reasoning: {result['reasoning']}")
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    import asyncio
    asyncio.run(test_llama_agent())

