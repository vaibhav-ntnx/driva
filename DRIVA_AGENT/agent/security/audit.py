"""
Cryptographically Signed Audit Logging
Maintains tamper-resistant logs of all agent decisions and interactions
"""

import hashlib
import json
from typing import Dict, Any, Optional, List
from datetime import datetime
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class AuditEventType(Enum):
    """Types of audit events."""
    USER_ACTION = "user_action"
    AGENT_DECISION = "agent_decision"
    API_CALL = "api_call"
    SECURITY_EVENT = "security_event"
    APPROVAL = "approval"
    EXCEPTION = "exception"


class AuditLogger:
    """Maintains cryptographically signed audit logs."""
    
    def __init__(self, secret_key: str):
        """
        Initialize audit logger.
        
        Args:
            secret_key: Secret key for signing
        """
        self.secret_key = secret_key
        self.log_chain: List[Dict] = []
        self.previous_hash = None
        logger.info("Audit logger initialized")
    
    def log_event(
        self,
        event_type: AuditEventType,
        user_id: str,
        action: str,
        details: Dict[str, Any],
        result: Optional[str] = None
    ) -> str:
        """
        Log an event with cryptographic signature.
        
        Args:
            event_type: Type of event
            user_id: User identifier
            action: Action taken
            details: Event details
            result: Action result
            
        Returns:
            Log entry ID
        """
        import uuid
        
        event_id = str(uuid.uuid4())
        timestamp = datetime.utcnow().isoformat()
        
        log_entry = {
            "event_id": event_id,
            "timestamp": timestamp,
            "event_type": event_type.value,
            "user_id": user_id,
            "action": action,
            "details": details,
            "result": result,
            "previous_hash": self.previous_hash
        }
        
        # Calculate hash and signature
        entry_hash = self._calculate_hash(log_entry)
        log_entry["hash"] = entry_hash
        
        signature = self._sign_entry(log_entry)
        log_entry["signature"] = signature
        
        # Add to chain
        self.log_chain.append(log_entry)
        self.previous_hash = entry_hash
        
        logger.info(f"Audit event logged: {event_type.value} - {action}")
        
        return event_id
    
    def _calculate_hash(self, entry: Dict) -> str:
        """
        Calculate hash of log entry.
        
        Args:
            entry: Log entry
            
        Returns:
            Hash string
        """
        # Create hashable representation
        hashable = json.dumps(entry, sort_keys=True)
        
        # Calculate SHA-256 hash
        return hashlib.sha256(
            hashable.encode('utf-8')
        ).hexdigest()
    
    def _sign_entry(self, entry: Dict) -> str:
        """
        Create cryptographic signature for entry.
        
        Args:
            entry: Log entry to sign
            
        Returns:
            Signature string
        """
        # Create signature by combining hash with secret key
        signable = f"{entry['hash']}{self.secret_key}"
        signature = hashlib.sha256(
            signable.encode('utf-8')
        ).hexdigest()
        
        return signature
    
    def verify_log_integrity(self) -> bool:
        """
        Verify integrity of audit logs.
        
        Returns:
            True if logs are intact
        """
        if not self.log_chain:
            return True
        
        for i, entry in enumerate(self.log_chain):
            # Verify hash
            entry_copy = entry.copy()
            stored_hash = entry_copy.pop("hash")
            calculated_hash = self._calculate_hash(entry_copy)
            
            if stored_hash != calculated_hash:
                logger.error(f"Hash mismatch at index {i}")
                return False
            
            # Verify signature
            stored_sig = entry["signature"]
            calculated_sig = self._sign_entry(entry)
            
            if stored_sig != calculated_sig:
                logger.error(f"Signature mismatch at index {i}")
                return False
            
            # Verify chain linkage
            if i > 0:
                prev_entry = self.log_chain[i-1]
                if entry["previous_hash"] != prev_entry["hash"]:
                    logger.error(
                        f"Chain broken at index {i}"
                    )
                    return False
        
        logger.info("Audit log integrity verified")
        return True
    
    def get_audit_trail(
        self,
        user_id: Optional[str] = None,
        action: Optional[str] = None,
        since: Optional[datetime] = None
    ) -> List[Dict]:
        """
        Get audit trail with optional filters.
        
        Args:
            user_id: Filter by user
            action: Filter by action
            since: Filter by timestamp
            
        Returns:
            List of log entries
        """
        trail = self.log_chain
        
        if user_id:
            trail = [e for e in trail if e["user_id"] == user_id]
        
        if action:
            trail = [e for e in trail if e["action"] == action]
        
        if since:
            trail = [
                e for e in trail
                if datetime.fromisoformat(e["timestamp"]) > since
            ]
        
        return trail
    
    def export_audit_log(self, filename: Optional[str] = None) -> str:
        """
        Export audit log to file.
        
        Args:
            filename: Output filename
            
        Returns:
            Path to exported file
        """
        import os
        
        if not filename:
            filename = f"audit_log_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
        
        export_data = {
            "exported_at": datetime.utcnow().isoformat(),
            "total_entries": len(self.log_chain),
            "integrity_check": self.verify_log_integrity(),
            "entries": self.log_chain
        }
        
        with open(filename, 'w') as f:
            json.dump(export_data, f, indent=2)
        
        logger.info(f"Audit log exported to: {filename}")
        return filename
    
    def log_user_action(
        self,
        user_id: str,
        action: str,
        details: Dict,
        success: bool
    ):
        """
        Log a user action.
        
        Args:
            user_id: User identifier
            action: Action name
            details: Action details
            success: Whether action succeeded
        """
        self.log_event(
            event_type=AuditEventType.USER_ACTION,
            user_id=user_id,
            action=action,
            details=details,
            result="success" if success else "failure"
        )
    
    def log_agent_decision(
        self,
        user_id: str,
        decision: str,
        reasoning: str,
        confidence: float
    ):
        """
        Log an agent decision.
        
        Args:
            user_id: User identifier
            decision: Decision made
            reasoning: Decision reasoning
            confidence: Confidence score
        """
        self.log_event(
            event_type=AuditEventType.AGENT_DECISION,
            user_id=user_id,
            action=decision,
            details={
                "reasoning": reasoning,
                "confidence": confidence
            }
        )
    
    def log_security_event(
        self,
        user_id: str,
        event: str,
        severity: str,
        details: Dict
    ):
        """
        Log a security event.
        
        Args:
            user_id: User identifier
            event: Event description
            severity: Severity level
            details: Event details
        """
        self.log_event(
            event_type=AuditEventType.SECURITY_EVENT,
            user_id=user_id,
            action=event,
            details={
                "severity": severity,
                **details
            }
        )


# Global audit logger instance
audit_logger = AuditLogger(secret_key="change-me-in-production")

