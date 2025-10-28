"""
Behavioral Guardrails
Enforces constraints and requires human approval for sensitive actions
"""

from typing import Dict, Optional, List, Any
from datetime import datetime
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class ApprovalStatus(Enum):
    """Approval status for operations."""
    PENDING = "pending"
    APPROVED = "approved"
    DENIED = "denied"
    EXPIRED = "expired"


class GuardrailManager:
    """Manages behavioral guardrails and human approvals."""
    
    def __init__(self):
        """Initialize guardrail manager."""
        self.pending_approvals: Dict[str, Dict] = {}
        self.approval_history: List[Dict] = []
        logger.info("Guardrail manager initialized")
    
    def check_requires_approval(
        self,
        operation: str,
        context: Dict
    ) -> bool:
        """
        Check if operation requires human approval.
        
        Args:
            operation: Operation name
            context: Operation context
            
        Returns:
            True if approval required
        """
        # Import policies to check requirements
        from .policies import policy_manager
        
        policy = policy_manager.get_policy(operation)
        if not policy:
            # Default: require approval for destructive operations
            if operation in ["delete", "restore", "promote"]:
                return True
            return False
        
        return policy.requires_approval
    
    def request_approval(
        self,
        operation: str,
        user_id: str,
        context: Dict,
        urgency: str = "normal"
    ) -> str:
        """
        Request approval for an operation.
        
        Args:
            operation: Operation name
            user_id: User identifier
            context: Operation context
            urgency: Urgency level
            
        Returns:
            Approval request ID
        """
        import uuid
        
        request_id = str(uuid.uuid4())
        expires_at = datetime.utcnow().timestamp() + (3600 if urgency == "normal" else 300)
        
        approval_request = {
            "request_id": request_id,
            "operation": operation,
            "user_id": user_id,
            "context": context,
            "urgency": urgency,
            "status": ApprovalStatus.PENDING.value,
            "created_at": datetime.utcnow().isoformat(),
            "expires_at": expires_at
        }
        
        self.pending_approvals[request_id] = approval_request
        logger.info(f"Approval requested: {request_id} for {operation}")
        
        return request_id
    
    def check_approval_status(self, request_id: str) -> Optional[str]:
        """
        Check status of approval request.
        
        Args:
            request_id: Approval request ID
            
        Returns:
            Current status or None if not found
        """
        if request_id not in self.pending_approvals:
            return None
        
        request = self.pending_approvals[request_id]
        
        # Check expiry
        if datetime.utcnow().timestamp() > request["expires_at"]:
            request["status"] = ApprovalStatus.EXPIRED.value
            self._record_approval(request_id, "expired", "System")
            return ApprovalStatus.EXPIRED.value
        
        return request["status"]
    
    def approve_operation(
        self,
        request_id: str,
        approver_id: str,
        notes: Optional[str] = None
    ) -> bool:
        """
        Approve an operation.
        
        Args:
            request_id: Approval request ID
            approver_id: Approver identifier
            notes: Optional notes
            
        Returns:
            True if approval successful
        """
        if request_id not in self.pending_approvals:
            logger.error(f"Approval request not found: {request_id}")
            return False
        
        request = self.pending_approvals[request_id]
        
        # Check if already approved/denied
        if request["status"] != ApprovalStatus.PENDING.value:
            logger.warning(f"Request already processed: {request_id}")
            return False
        
        request["status"] = ApprovalStatus.APPROVED.value
        request["approver_id"] = approver_id
        request["approved_at"] = datetime.utcnow().isoformat()
        request["notes"] = notes
        
        logger.info(f"Operation approved: {request_id} by {approver_id}")
        self._record_approval(request_id, "approved", approver_id)
        
        return True
    
    def deny_operation(
        self,
        request_id: str,
        denier_id: str,
        reason: str
    ) -> bool:
        """
        Deny an operation.
        
        Args:
            request_id: Approval request ID
            denier_id: Denier identifier
            reason: Denial reason
            
        Returns:
            True if denial successful
        """
        if request_id not in self.pending_approvals:
            logger.error(f"Approval request not found: {request_id}")
            return False
        
        request = self.pending_approvals[request_id]
        
        if request["status"] != ApprovalStatus.PENDING.value:
            logger.warning(f"Request already processed: {request_id}")
            return False
        
        request["status"] = ApprovalStatus.DENIED.value
        request["denier_id"] = denier_id
        request["denied_at"] = datetime.utcnow().isoformat()
        request["denial_reason"] = reason
        
        logger.warning(f"Operation denied: {request_id} by {denier_id}: {reason}")
        self._record_approval(request_id, "denied", denier_id)
        
        return True
    
    def get_pending_approvals(self, user_id: Optional[str] = None) -> List[Dict]:
        """
        Get pending approval requests.
        
        Args:
            user_id: Optional user ID to filter by
            
        Returns:
            List of approval requests
        """
        pending = []
        
        for request_id, request in self.pending_approvals.items():
            if request["status"] == ApprovalStatus.PENDING.value:
                if user_id is None or request["user_id"] == user_id:
                    # Remove sensitive context
                    safe_request = {
                        "request_id": request_id,
                        "operation": request["operation"],
                        "user_id": request["user_id"],
                        "urgency": request["urgency"],
                        "created_at": request["created_at"]
                    }
                    pending.append(safe_request)
        
        return pending
    
    def _record_approval(
        self,
        request_id: str,
        action: str,
        actor_id: str
    ):
        """
        Record approval action in history.
        
        Args:
            request_id: Request ID
            action: Action taken
            actor_id: Actor identifier
        """
        if request_id in self.pending_approvals:
            request = self.pending_approvals[request_id]
            
            history_entry = {
                "request_id": request_id,
                "operation": request["operation"],
                "action": action,
                "actor_id": actor_id,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            self.approval_history.append(history_entry)
            
            # Remove from pending if resolved
            if action in ["approved", "denied", "expired"]:
                del self.pending_approvals[request_id]


# Global guardrail manager instance
guardrail_manager = GuardrailManager()

