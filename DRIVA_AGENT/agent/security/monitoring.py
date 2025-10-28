"""
Real-time Monitoring and Anomaly Detection
Tracks agent behavior and alerts on suspicious activities
"""

from typing import Dict, List, Optional
from datetime import datetime, timedelta
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)


class AnomalyType:
    """Types of anomalies to detect."""
    EXCESSIVE_REQUESTS = "excessive_requests"
    UNUSUAL_PATTERN = "unusual_pattern"
    FAILED_AUTH = "failed_auth"
    SUSPICIOUS_OPERATION = "suspicious_operation"
    DATA_EXFILTRATION = "data_exfiltration"


class AnomalyDetector:
    """Detects anomalies in agent behavior."""
    
    def __init__(
        self,
        request_threshold: int = 100,
        time_window_minutes: int = 5
    ):
        """
        Initialize anomaly detector.
        
        Args:
            request_threshold: Max requests per time window
            time_window_minutes: Time window in minutes
        """
        self.request_threshold = request_threshold
        self.time_window = timedelta(minutes=time_window_minutes)
        self.request_history: Dict[str, List[datetime]] = defaultdict(list)
        self.anomalies: List[Dict] = []
        logger.info("Anomaly detector initialized")
    
    def record_request(
        self,
        user_id: str,
        operation: str,
        resource: Optional[str] = None
    ):
        """
        Record a request for monitoring.
        
        Args:
            user_id: User identifier
            operation: Operation name
            resource: Resource identifier
        """
        now = datetime.utcnow()
        self.request_history[user_id].append(now)
        
        # Check for excessive requests
        self._check_excessive_requests(user_id, now)
        
        # Check for suspicious patterns
        self._check_patterns(user_id, operation)
    
    def _check_excessive_requests(self, user_id: str, now: datetime):
        """
        Check for excessive requests from a user.
        
        Args:
            user_id: User identifier
            now: Current timestamp
        """
        # Remove old requests outside time window
        cutoff = now - self.time_window
        self.request_history[user_id] = [
            req_time for req_time in self.request_history[user_id]
            if req_time > cutoff
        ]
        
        # Check threshold
        request_count = len(self.request_history[user_id])
        if request_count > self.request_threshold:
            anomaly = {
                "type": AnomalyType.EXCESSIVE_REQUESTS,
                "user_id": user_id,
                "timestamp": now.isoformat(),
                "details": f"{request_count} requests in time window",
                "severity": "high"
            }
            self.anomalies.append(anomaly)
            logger.warning(f"Anomaly detected: {anomaly}")
    
    def _check_patterns(self, user_id: str, operation: str):
        """
        Check for suspicious patterns.
        
        Args:
            user_id: User identifier
            operation: Operation name
        """
        recent_operations = self.get_recent_operations(user_id, limit=10)
        
        # Check for rapid delete operations
        if operation == "delete" and len([
            op for op in recent_operations
            if op == "delete"
        ]) >= 3:
            anomaly = {
                "type": AnomalyType.SUSPICIOUS_OPERATION,
                "user_id": user_id,
                "timestamp": datetime.utcnow().isoformat(),
                "details": "Multiple delete operations",
                "severity": "high"
            }
            self.anomalies.append(anomaly)
            logger.warning(f"Anomaly detected: {anomaly}")
    
    def get_recent_operations(
        self,
        user_id: str,
        limit: int = 10
    ) -> List[str]:
        """
        Get recent operations for a user.
        
        Args:
            user_id: User identifier
            limit: Number of operations to return
            
        Returns:
            List of operation names
        """
        # This is a simplified version
        # In production, you'd maintain a separate operations log
        return []
    
    def get_anomalies(
        self,
        since: Optional[datetime] = None,
        severity: Optional[str] = None
    ) -> List[Dict]:
        """
        Get detected anomalies.
        
        Args:
            since: Get anomalies since this time
            severity: Filter by severity level
            
        Returns:
            List of anomalies
        """
        anomalies = self.anomalies
        
        if since:
            anomalies = [
                a for a in anomalies
                if datetime.fromisoformat(a["timestamp"]) > since
            ]
        
        if severity:
            anomalies = [
                a for a in anomalies
                if a.get("severity") == severity
            ]
        
        return anomalies
    
    def clear_anomalies(self):
        """Clear recorded anomalies."""
        self.anomalies.clear()
        logger.info("Anomalies cleared")


class ActivityMonitor:
    """Monitors agent activities in real-time."""
    
    def __init__(self):
        """Initialize activity monitor."""
        self.activities: List[Dict] = []
        self.metrics = defaultdict(int)
        logger.info("Activity monitor initialized")
    
    def log_activity(
        self,
        user_id: str,
        operation: str,
        status: str,
        details: Optional[Dict] = None
    ):
        """
        Log an activity.
        
        Args:
            user_id: User identifier
            operation: Operation name
            status: Status (success/failure)
            details: Additional details
        """
        activity = {
            "timestamp": datetime.utcnow().isoformat(),
            "user_id": user_id,
            "operation": operation,
            "status": status,
            "details": details or {}
        }
        
        self.activities.append(activity)
        self.metrics[f"{operation}_{status}"] += 1
        
        logger.debug(f"Activity logged: {operation} by {user_id}")
        
        # Keep only last 1000 activities
        if len(self.activities) > 1000:
            self.activities = self.activities[-1000:]
    
    def get_activity_summary(
        self,
        since: Optional[datetime] = None
    ) -> Dict:
        """
        Get summary of activities.
        
        Args:
            since: Get activities since this time
            
        Returns:
            Summary dictionary
        """
        if since:
            activities = [
                a for a in self.activities
                if datetime.fromisoformat(a["timestamp"]) > since
            ]
        else:
            activities = self.activities
        
        return {
            "total_activities": len(activities),
            "success_rate": self._calculate_success_rate(activities),
            "operation_breakdown": self._get_operation_breakdown(activities),
            "metrics": dict(self.metrics)
        }
    
    def _calculate_success_rate(self, activities: List[Dict]) -> float:
        """
        Calculate success rate.
        
        Args:
            activities: List of activities
            
        Returns:
            Success rate percentage
        """
        if not activities:
            return 0.0
        
        successful = sum(
            1 for a in activities
            if a.get("status") == "success"
        )
        return (successful / len(activities)) * 100
    
    def _get_operation_breakdown(self, activities: List[Dict]) -> Dict:
        """
        Get breakdown by operation type.
        
        Args:
            activities: List of activities
            
        Returns:
            Breakdown dictionary
        """
        breakdown = defaultdict(int)
        for activity in activities:
            breakdown[activity["operation"]] += 1
        return dict(breakdown)


# Global instances
anomaly_detector = AnomalyDetector()
activity_monitor = ActivityMonitor()

