"""
Emergency Protocols and Privilege Revocation
Implements immediate suspension and revocation capabilities
"""

from typing import Dict, List, Optional
from datetime import datetime
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class EmergencyLevel(Enum):
    """Emergency severity levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class EmergencyProtocols:
    """Manages emergency protocols and privilege management."""
    
    def __init__(self):
        """Initialize emergency protocols."""
        self.suspended_users: List[str] = []
        self.revoked_sessions: List[str] = []
        self.active_emergencies: List[Dict] = []
        logger.info("Emergency protocols initialized")
    
    def declare_emergency(
        self,
        level: EmergencyLevel,
        reason: str,
        affected_users: Optional[List[str]] = None
    ) -> str:
        """
        Declare an emergency situation.
        
        Args:
            level: Emergency level
            reason: Reason for emergency
            affected_users: List of affected user IDs
            
        Returns:
            Emergency ID
        """
        import uuid
        
        emergency_id = str(uuid.uuid4())
        
        emergency = {
            "emergency_id": emergency_id,
            "level": level.value,
            "reason": reason,
            "affected_users": affected_users or [],
            "declared_at": datetime.utcnow().isoformat(),
            "status": "active"
        }
        
        self.active_emergencies.append(emergency)
        logger.critical(f"Emergency declared: {level.value} - {reason}")
        
        # Auto-suspend affected users if critical
        if level == EmergencyLevel.CRITICAL and affected_users:
            for user_id in affected_users:
                self.suspend_user(user_id, "emergency_declaration")
        
        return emergency_id
    
    def suspend_user(self, user_id: str, reason: str):
        """
        Immediately suspend a user.
        
        Args:
            user_id: User identifier
            reason: Suspension reason
        """
        if user_id not in self.suspended_users:
            self.suspended_users.append(user_id)
            
            suspension_record = {
                "user_id": user_id,
                "reason": reason,
                "suspended_at": datetime.utcnow().isoformat()
            }
            
            logger.warning(f"User suspended: {user_id} - {reason}")
            
            # Import and use audit logger
            from .audit import audit_logger, AuditEventType
            audit_logger.log_security_event(
                user_id=user_id,
                event="user_suspended",
                severity="high",
                details={"reason": reason}
            )
    
    def unsuspend_user(self, user_id: str, reason: str):
        """
        Remove user suspension.
        
        Args:
            user_id: User identifier
            reason: Unsuspension reason
        """
        if user_id in self.suspended_users:
            self.suspended_users.remove(user_id)
            logger.info(f"User unsuspended: {user_id} - {reason}")
    
    def is_user_suspended(self, user_id: str) -> bool:
        """
        Check if user is suspended.
        
        Args:
            user_id: User identifier
            
        Returns:
            True if suspended
        """
        return user_id in self.suspended_users
    
    def revoke_session(
        self,
        session_token: str,
        reason: str
    ):
        """
        Immediately revoke a session.
        
        Args:
            session_token: Session token to revoke
            reason: Revocation reason
        """
        if session_token not in self.revoked_sessions:
            self.revoked_sessions.append(session_token)
            
            logger.warning(f"Session revoked: {reason}")
            
            # Import and use audit logger
            from .audit import audit_logger, AuditEventType
            audit_logger.log_security_event(
                user_id="system",
                event="session_revoked",
                severity="high",
                details={"reason": reason}
            )
    
    def revoke_all_user_sessions(self, user_id: str, reason: str):
        """
        Revoke all sessions for a user.
        
        Args:
            user_id: User identifier
            reason: Revocation reason
        """
        from .auth import access_control
        access_control.revoke_user_sessions(user_id)
        
        logger.warning(
            f"All sessions revoked for user: {user_id} - {reason}"
        )
    
    def check_user_privileges(self, user_id: str) -> Dict:
        """
        Check user privilege status.
        
        Args:
            user_id: User identifier
            
        Returns:
            Privilege status dictionary
        """
        suspended = self.is_user_suspended(user_id)
        is_in_emergency = any(
            user_id in emergency.get("affected_users", [])
            for emergency in self.active_emergencies
        )
        
        status = {
            "user_id": user_id,
            "suspended": suspended,
            "in_emergency": is_in_emergency,
            "active_emergencies": [
                e for e in self.active_emergencies
                if user_id in e.get("affected_users", [])
            ]
        }
        
        return status
    
    def resolve_emergency(self, emergency_id: str, notes: str):
        """
        Resolve an active emergency.
        
        Args:
            emergency_id: Emergency ID
            notes: Resolution notes
        """
        for emergency in self.active_emergencies:
            if emergency["emergency_id"] == emergency_id:
                emergency["status"] = "resolved"
                emergency["resolved_at"] = datetime.utcnow().isoformat()
                emergency["resolution_notes"] = notes
                
                logger.info(
                    f"Emergency resolved: {emergency_id} - {notes}"
                )
                
                return True
        
        logger.error(f"Emergency not found: {emergency_id}")
        return False
    
    def get_active_emergencies(self) -> List[Dict]:
        """
        Get list of active emergencies.
        
        Returns:
            List of active emergencies
        """
        return [
            e for e in self.active_emergencies
            if e["status"] == "active"
        ]
    
    def emergency_shutdown(self, reason: str):
        """
        Emergency shutdown - suspend all users and revoke all sessions.
        
        Args:
            reason: Shutdown reason
        """
        logger.critical(f"EMERGENCY SHUTDOWN: {reason}")
        
        from .auth import access_control
        
        # Get all user IDs from access control
        all_users = list(access_control.user_roles.keys())
        
        # Suspend all users
        for user_id in all_users:
            self.suspend_user(user_id, reason)
        
        # Revoke all sessions
        for session_token in list(access_control.session_tokens.keys()):
            self.revoke_session(session_token, reason)
        
        # Log critical event
        from .audit import audit_logger
        audit_logger.log_security_event(
            user_id="system",
            event="emergency_shutdown",
            severity="critical",
            details={"reason": reason}
        )


# Global emergency protocols instance
emergency_protocols = EmergencyProtocols()

