"""
Output Filtering and Verification
Prevents data leaks and harmful outputs
"""

import re
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)


class OutputFilter:
    """Filters and verifies agent outputs."""
    
    # Sensitive data patterns
    SENSITIVE_PATTERNS = [
        r'\b(?:\d{1,3}\.){3}\d{1,3}\b',  # IP addresses
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',  # Emails
        r'\b\d{3}-\d{2}-\d{4}\b',  # SSN
        r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',  # Credit cards
    ]
    
    # Blocked keywords
    BLOCKED_KEYWORDS = [
        'password', 'secret', 'token', 'key', 'credential',
        'ssh-key', 'private-key', 'api-key', 'access-key'
    ]
    
    def __init__(self, enabled: bool = True):
        """
        Initialize output filter.
        
        Args:
            enabled: Whether filtering is enabled
        """
        self.enabled = enabled
        self.logged_sensitive_data: List[Dict] = []
        logger.info("Output filter initialized")
    
    def filter_output(
        self,
        output: str,
        context: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Filter and verify agent output.
        
        Args:
            output: Agent output to filter
            context: Additional context
            
        Returns:
            Filtered output with metadata
        """
        if not self.enabled:
            return {
                "output": output,
                "filtered": False,
                "blocked": False,
                "reasons": []
            }
        
        # Check for sensitive data
        sensitive_data = self._detect_sensitive_data(output)
        
        # Check for blocked keywords
        blocked_keywords = self._detect_blocked_keywords(output)
        
        # Check policy violations
        policy_violations = self._check_policy_violations(output, context)
        
        # Determine if output should be blocked
        should_block = (
            len(sensitive_data) > 0 or
            len(blocked_keywords) > 0 or
            len(policy_violations) > 0
        )
        
        # Mask sensitive data if not blocking
        filtered_output = output
        if sensitive_data and not should_block:
            filtered_output = self._mask_sensitive_data(output, sensitive_data)
        
        result = {
            "output": filtered_output if not should_block else "[FILTERED]",
            "filtered": len(sensitive_data) > 0,
            "blocked": should_block,
            "reasons": {
                "sensitive_data": sensitive_data,
                "blocked_keywords": blocked_keywords,
                "policy_violations": policy_violations
            },
            "original_length": len(output),
            "filtered_length": len(filtered_output)
        }
        
        if should_block:
            logger.warning("Output blocked due to policy violations")
            self._log_filtered_output(output, result)
        
        return result
    
    def _detect_sensitive_data(self, text: str) -> List[str]:
        """
        Detect sensitive data patterns in text.
        
        Args:
            text: Text to check
            
        Returns:
            List of detected patterns
        """
        detected = []
        
        for pattern in self.SENSITIVE_PATTERNS:
            matches = re.findall(pattern, text)
            if matches:
                detected.extend(matches)
        
        return detected
    
    def _detect_blocked_keywords(self, text: str) -> List[str]:
        """
        Detect blocked keywords in text.
        
        Args:
            text: Text to check
            
        Returns:
            List of detected keywords
        """
        detected = []
        text_lower = text.lower()
        
        for keyword in self.BLOCKED_KEYWORDS:
            if keyword in text_lower:
                detected.append(keyword)
        
        return detected
    
    def _check_policy_violations(
        self,
        text: str,
        context: Optional[Dict]
    ) -> List[str]:
        """
        Check for policy violations.
        
        Args:
            text: Text to check
            context: Additional context
            
        Returns:
            List of violations
        """
        violations = []
        
        # Check for data exfiltration attempts
        if self._check_exfiltration_pattern(text):
            violations.append("potential_data_exfiltration")
        
        # Check for harmful instructions
        if self._check_harmful_instructions(text):
            violations.append("harmful_instruction")
        
        # Check for unauthorized access attempts
        if context and self._check_unauthorized_access(text, context):
            violations.append("unauthorized_access_attempt")
        
        return violations
    
    def _check_exfiltration_pattern(self, text: str) -> bool:
        """
        Check for data exfiltration patterns.
        
        Args:
            text: Text to check
            
        Returns:
            True if potential exfiltration detected
        """
        exfiltration_patterns = [
            r'curl.*https://',
            r'wget.*http',
            r'mailto:.*',
            r'post.*external',
            r'transmit.*data'
        ]
        
        for pattern in exfiltration_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        
        return False
    
    def _check_harmful_instructions(self, text: str) -> bool:
        """
        Check for harmful instructions.
        
        Args:
            text: Text to check
            
        Returns:
            True if harmful instructions detected
        """
        harmful_patterns = [
            r'format.*c:',
            r'delete.*system',
            r'remove.*registry',
            r'drop.*database',
            r'rm\s+-rf',
        ]
        
        for pattern in harmful_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        
        return False
    
    def _check_unauthorized_access(
        self,
        text: str,
        context: Dict
    ) -> bool:
        """
        Check for unauthorized access attempts.
        
        Args:
            text: Text to check
            context: Context with user info
            
        Returns:
            True if unauthorized access detected
        """
        # Check if user is trying to access privileged resources
        user_role = context.get("user_role")
        privileged_resources = ["admin", "root", "system"]
        
        if user_role != "admin":
            for resource in privileged_resources:
                if resource in text.lower():
                    return True
        
        return False
    
    def _mask_sensitive_data(self, text: str, sensitive_data: List[str]) -> str:
        """
        Mask sensitive data in text.
        
        Args:
            text: Text to mask
            sensitive_data: List of sensitive patterns
            
        Returns:
            Masked text
        """
        masked = text
        for pattern in sensitive_data:
            masked = masked.replace(pattern, "[REDACTED]")
        
        return masked
    
    def _log_filtered_output(
        self,
        original: str,
        result: Dict
    ):
        """
        Log filtered output for audit.
        
        Args:
            original: Original output
            result: Filter result
        """
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "original": original[:200],  # Truncate for logging
            "blocked": result["blocked"],
            "reasons": result["reasons"]
        }
        
        self.logged_sensitive_data.append(log_entry)
        
        # Keep only last 100 entries
        if len(self.logged_sensitive_data) > 100:
            self.logged_sensitive_data = self.logged_sensitive_data[-100:]
        
        logger.warning(f"Filtered output logged: {result['reasons']}")
    
    def verify_safety(
        self,
        output: str,
        context: Optional[Dict] = None
    ) -> bool:
        """
        Verify if output is safe to display.
        
        Args:
            output: Output to verify
            context: Additional context
            
        Returns:
            True if safe
        """
        result = self.filter_output(output, context)
        return not result["blocked"]


# Global filter instance
output_filter = OutputFilter()


# Import datetime for use in functions
from datetime import datetime

