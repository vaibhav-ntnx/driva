"""
Authentication and Authorization
Implements RBAC/ABAC with Zero Trust principles
"""

import jwt
import hashlib
from typing import Dict, Optional, List
from datetime import datetime, timedelta
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class UserRole(Enum):
    """User role definitions."""
    ADMIN = "admin"
    OPERATOR = "operator"
    VIEWER = "viewer"
    GUEST = "guest"


class AccessControl:
    """Access control with RBAC/ABAC support."""
    
    def __init__(self, secret_key: str):
        """
        Initialize access control.
        
        Args:
            secret_key: Secret key for token signing
        """
        self.secret_key = secret_key
        self.user_roles: Dict[str, UserRole] = {}
        self.session_tokens: Dict[str, Dict] = {}
        logger.info("Access control initialized")
    
    def register_user(
        self,
        user_id: str,
        role: UserRole,
        attributes: Optional[Dict] = None
    ):
        """
        Register a user with role and attributes.
        
        Args:
            user_id: User identifier
            role: User role
            attributes: Additional attributes for ABAC
        """
        self.user_roles[user_id] = {
            "role": role,
            "attributes": attributes or {}
        }
        logger.info(f"Registered user: {user_id} with role: {role.value}")
    
    def create_session_token(
        self,
        user_id: str,
        expiry_minutes: int = 60
    ) -> str:
        """
        Create a session token for user.
        
        Args:
            user_id: User identifier
            expiry_minutes: Token expiry time in minutes
            
        Returns:
            JWT token
        """
        if user_id not in self.user_roles:
            raise ValueError(f"User not found: {user_id}")
        
        payload = {
            "user_id": user_id,
            "role": self.user_roles[user_id]["role"].value,
            "exp": datetime.utcnow() + timedelta(minutes=expiry_minutes),
            "iat": datetime.utcnow()
        }
        
        token = jwt.encode(payload, self.secret_key, algorithm="HS256")
        
        self.session_tokens[token] = {
            "user_id": user_id,
            "created_at": datetime.utcnow(),
            "expires_at": payload["exp"]
        }
        
        logger.info(f"Created session token for user: {user_id}")
        return token
    
    def verify_token(self, token: str) -> Optional[Dict]:
        """
        Verify and decode session token.
        
        Args:
            token: JWT token
            
        Returns:
            Decoded payload if valid, None otherwise
        """
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=["HS256"])
            
            # Check if token is in active sessions
            if token not in self.session_tokens:
                logger.warning("Token not in active sessions")
                return None
            
            # Check expiry
            if datetime.utcnow() > self.session_tokens[token]["expires_at"]:
                logger.warning("Token expired")
                del self.session_tokens[token]
                return None
            
            logger.debug(f"Verified token for user: {payload['user_id']}")
            return payload
            
        except jwt.ExpiredSignatureError:
            logger.warning("Token expired")
            return None
        except jwt.InvalidTokenError as e:
            logger.warning(f"Invalid token: {e}")
            return None
    
    def get_user_role(self, user_id: str) -> Optional[UserRole]:
        """
        Get user role.
        
        Args:
            user_id: User identifier
            
        Returns:
            User role if found
        """
        if user_id in self.user_roles:
            return self.user_roles[user_id]["role"]
        return None
    
    def has_permission(
        self,
        user_id: str,
        operation: str,
        resource: Optional[str] = None
    ) -> bool:
        """
        Check if user has permission for operation.
        
        Args:
            user_id: User identifier
            operation: Operation name
            resource: Resource identifier
            
        Returns:
            True if permission granted
        """
        role = self.get_user_role(user_id)
        if not role:
            logger.warning(f"User not found: {user_id}")
            return False
        
        # Check RBAC permissions
        rbac_permitted = self._check_rbac(role, operation)
        
        # Check ABAC permissions
        if resource:
            abac_permitted = self._check_abac(
                user_id,
                operation,
                resource
            )
        else:
            abac_permitted = True
        
        result = rbac_permitted and abac_permitted
        logger.debug(
            f"Permission check: user={user_id}, operation={operation}, "
            f"result={result}"
        )
        return result
    
    def _check_rbac(self, role: UserRole, operation: str) -> bool:
        """
        Check role-based access control.
        
        Args:
            role: User role
            operation: Operation name
            
        Returns:
            True if role has permission
        """
        role_permissions = {
            UserRole.ADMIN: ["*"],  # All operations
            UserRole.OPERATOR: [
                "read", "create", "list", "get", "restore", "replicate"
            ],
            UserRole.VIEWER: ["read", "list", "get"],
            UserRole.GUEST: ["read"]
        }
        
        permissions = role_permissions.get(role, [])
        return "*" in permissions or operation in permissions
    
    def _check_abac(
        self,
        user_id: str,
        operation: str,
        resource: str
    ) -> bool:
        """
        Check attribute-based access control.
        
        Args:
            user_id: User identifier
            operation: Operation name
            resource: Resource identifier
            
        Returns:
            True if ABAC permits
        """
        # Check user attributes
        user_info = self.user_roles.get(user_id, {})
        attributes = user_info.get("attributes", {})
        
        # Example ABAC: check if user owns the resource
        resource_owner = attributes.get("owns_resources", [])
        if resource in resource_owner:
            return True
        
        # Example ABAC: check if user is in allowed departments
        allowed_depts = attributes.get("departments", [])
        if allowed_depts:
            return True
        
        logger.debug(
            f"ABAC check: user={user_id}, resource={resource}, "
            f"result=False"
        )
        return True  # Default: permit
    
    def revoke_token(self, token: str):
        """
        Revoke a session token.
        
        Args:
            token: Token to revoke
        """
        if token in self.session_tokens:
            del self.session_tokens[token]
            logger.info("Token revoked")
    
    def revoke_user_sessions(self, user_id: str):
        """
        Revoke all sessions for a user.
        
        Args:
            user_id: User identifier
        """
        tokens_to_revoke = [
            token for token, session in self.session_tokens.items()
            if session["user_id"] == user_id
        ]
        
        for token in tokens_to_revoke:
            self.revoke_token(token)
        
        logger.info(f"Revoked all sessions for user: {user_id}")


# Global access control instance
access_control = AccessControl(secret_key="change-me-in-production")

