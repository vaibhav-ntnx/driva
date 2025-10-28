"""
Security Policies
Defines security rules, roles, and behavioral constraints
"""

from typing import Dict, List, Optional
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class SecurityLevel(Enum):
    """Security levels for operations."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class OperationType(Enum):
    """Types of operations for policy enforcement."""
    READ = "read"
    WRITE = "write"
    DELETE = "delete"
    RESTORE = "restore"
    REPLICATE = "replicate"
    PROMOTE = "promote"


class Policy:
    """Security policy definition."""
    
    def __init__(
        self,
        name: str,
        description: str,
        security_level: SecurityLevel,
        requires_approval: bool = False,
        rate_limit: Optional[int] = None,
        allowed_roles: Optional[List[str]] = None
    ):
        """
        Initialize a security policy.
        
        Args:
            name: Policy name
            description: Policy description
            security_level: Security level required
            requires_approval: Whether human approval is needed
            rate_limit: Max operations per time window
            allowed_roles: Allowed roles for this policy
        """
        self.name = name
        self.description = description
        self.security_level = security_level
        self.requires_approval = requires_approval
        self.rate_limit = rate_limit
        self.allowed_roles = allowed_roles or []
    
    def check_role_permission(self, user_role: str) -> bool:
        """
        Check if a role has permission for this policy.
        
        Args:
            user_role: User role to check
            
        Returns:
            True if role has permission
        """
        if not self.allowed_roles:
            return True
        return user_role in self.allowed_roles


class PolicyManager:
    """Manages security policies for agent operations."""
    
    def __init__(self):
        """Initialize policy manager with default policies."""
        self.policies: Dict[str, Policy] = {}
        self._load_default_policies()
        logger.info("Policy manager initialized")
    
    def _load_default_policies(self):
        """Load default security policies."""
        # Read operations
        self.register_policy(
            Policy(
                name="list_recovery_points",
                description="List recovery points",
                security_level=SecurityLevel.LOW,
                requires_approval=False,
                rate_limit=100
            )
        )
        
        # Write operations
        self.register_policy(
            Policy(
                name="create_recovery_point",
                description="Create recovery point",
                security_level=SecurityLevel.MEDIUM,
                requires_approval=False,
                rate_limit=20,
                allowed_roles=["admin", "operator"]
            )
        )
        
        # Critical operations
        self.register_policy(
            Policy(
                name="delete_recovery_point",
                description="Delete recovery point",
                security_level=SecurityLevel.CRITICAL,
                requires_approval=True,
                rate_limit=10,
                allowed_roles=["admin"]
            )
        )
        
        self.register_policy(
            Policy(
                name="restore_recovery_point",
                description="Restore from recovery point",
                security_level=SecurityLevel.HIGH,
                requires_approval=True,
                rate_limit=5,
                allowed_roles=["admin", "operator"]
            )
        )
        
        self.register_policy(
            Policy(
                name="replicate_recovery_point",
                description="Replicate recovery point",
                security_level=SecurityLevel.HIGH,
                requires_approval=False,
                rate_limit=10,
                allowed_roles=["admin", "operator"]
            )
        )
        
        self.register_policy(
            Policy(
                name="promote_protected_resource",
                description="Promote replica to primary",
                security_level=SecurityLevel.CRITICAL,
                requires_approval=True,
                rate_limit=2,
                allowed_roles=["admin"]
            )
        )
    
    def register_policy(self, policy: Policy):
        """
        Register a security policy.
        
        Args:
            policy: Policy to register
        """
        self.policies[policy.name] = policy
        logger.debug(f"Registered policy: {policy.name}")
    
    def get_policy(self, operation_name: str) -> Optional[Policy]:
        """
        Get policy for an operation.
        
        Args:
            operation_name: Operation name
            
        Returns:
            Policy if found, None otherwise
        """
        return self.policies.get(operation_name)
    
    def check_permission(
        self,
        operation: str,
        user_role: str
    ) -> bool:
        """
        Check if user has permission for operation.
        
        Args:
            operation: Operation name
            user_role: User role
            
        Returns:
            True if permission granted
        """
        policy = self.get_policy(operation)
        if not policy:
            logger.warning(f"No policy found for: {operation}")
            return False
        
        return policy.check_role_permission(user_role)
    
    def requires_approval(self, operation: str) -> bool:
        """
        Check if operation requires human approval.
        
        Args:
            operation: Operation name
            
        Returns:
            True if approval needed
        """
        policy = self.get_policy(operation)
        return policy.requires_approval if policy else False
    
    def get_security_level(self, operation: str) -> SecurityLevel:
        """
        Get security level for operation.
        
        Args:
            operation: Operation name
            
        Returns:
            Security level
        """
        policy = self.get_policy(operation)
        return policy.security_level if policy else SecurityLevel.MEDIUM


# Global policy manager instance
policy_manager = PolicyManager()

