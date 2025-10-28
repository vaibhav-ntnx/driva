"""
Input Validation and Sanitization
Prevents injection attacks and malicious payloads
"""

import re
import html
from typing import Any, Dict, List, Optional, Union
import logging

logger = logging.getLogger(__name__)


class InputValidator:
    """Validates and sanitizes user inputs."""
    
    # Dangerous patterns to block
    DANGEROUS_PATTERNS = [
        r'<script[^>]*>.*?</script>',
        r'javascript:',
        r'onerror=',
        r'onclick=',
        r'eval\(',
        r'exec\(',
        r'import\s+os',
        r'subprocess',
        r'__import__'
    ]
    
    # SQL injection patterns
    SQL_INJECTION_PATTERNS = [
        r"('|(\\')|(;|\||&).*--|#",
        r"(?:union|select|insert|update|delete).*from",
        r"drop\s+table",
        r"exec\s*\(",
        r"xp_cmdshell"
    ]
    
    # UUID format pattern
    UUID_PATTERN = re.compile(
        r'^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-'
        r'[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$'
    )
    
    def __init__(self):
        """Initialize input validator."""
        self.blocked_patterns = (
            self.DANGEROUS_PATTERNS + self.SQL_INJECTION_PATTERNS
        )
        logger.info("Input validator initialized")
    
    def sanitize(self, text: str) -> str:
        """
        Sanitize user input by escaping HTML and removing dangerous patterns.
        
        Args:
            text: Input text to sanitize
            
        Returns:
            Sanitized text
        """
        if not text:
            return ""
        
        # Escape HTML entities
        sanitized = html.escape(text)
        
        # Remove dangerous patterns
        for pattern in self.blocked_patterns:
            if re.search(pattern, sanitized, re.IGNORECASE):
                logger.warning(f"Blocked dangerous pattern: {pattern}")
                sanitized = re.sub(pattern, "", sanitized, flags=re.IGNORECASE)
        
        return sanitized
    
    def validate_uuid(self, uuid_string: str) -> bool:
        """
        Validate UUID format.
        
        Args:
            uuid_string: UUID string to validate
            
        Returns:
            True if valid UUID
        """
        return bool(self.UUID_PATTERN.match(uuid_string))
    
    def validate_string(
        self,
        value: str,
        min_length: int = 1,
        max_length: int = 256,
        pattern: Optional[str] = None
    ) -> bool:
        """
        Validate string input.
        
        Args:
            value: String to validate
            min_length: Minimum length
            max_length: Maximum length
            pattern: Optional regex pattern
            
        Returns:
            True if valid
        """
        if not isinstance(value, str):
            return False
        
        if len(value) < min_length or len(value) > max_length:
            return False
        
        if pattern:
            return bool(re.match(pattern, value))
        
        return True
    
    def validate_integer(
        self,
        value: Any,
        min_value: int = 0,
        max_value: int = 10000
    ) -> bool:
        """
        Validate integer input.
        
        Args:
            value: Value to validate
            min_value: Minimum value
            max_value: Maximum value
            
        Returns:
            True if valid integer
        """
        try:
            int_value = int(value)
            return min_value <= int_value <= max_value
        except (ValueError, TypeError):
            return False
    
    def validate_dict(
        self,
        value: Any,
        required_keys: List[str],
        allowed_keys: Optional[List[str]] = None
    ) -> bool:
        """
        Validate dictionary structure.
        
        Args:
            value: Dict to validate
            required_keys: Required keys
            allowed_keys: Allowed keys
            
        Returns:
            True if valid
        """
        if not isinstance(value, dict):
            return False
        
        # Check required keys
        for key in required_keys:
            if key not in value:
                logger.warning(f"Missing required key: {key}")
                return False
        
        # Check allowed keys
        if allowed_keys:
            for key in value.keys():
                if key not in allowed_keys:
                    logger.warning(f"Disallowed key: {key}")
                    return False
        
        return True
    
    def check_injection(self, text: str) -> bool:
        """
        Check for injection attacks.
        
        Args:
            text: Text to check
            
        Returns:
            True if potential injection detected
        """
        for pattern in self.blocked_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                logger.warning(f"Potential injection detected: {pattern}")
                return True
        return False
    
    def validate_parameters(
        self,
        params: Dict[str, Any],
        schema: Dict[str, Dict]
    ) -> bool:
        """
        Validate parameters against a schema.
        
        Args:
            params: Parameters to validate
            schema: Validation schema
            
        Returns:
            True if all parameters valid
        """
        for key, value in params.items():
            if key not in schema:
                logger.warning(f"Unknown parameter: {key}")
                continue
            
            field_schema = schema[key]
            field_type = field_schema.get("type")
            
            if field_type == "string":
                if not self.validate_string(
                    value,
                    min_length=field_schema.get("min_length", 1),
                    max_length=field_schema.get("max_length", 256)
                ):
                    logger.warning(f"Invalid string parameter: {key}")
                    return False
            
            elif field_type == "integer":
                if not self.validate_integer(
                    value,
                    min_value=field_schema.get("min_value", 0),
                    max_value=field_schema.get("max_value", 10000)
                ):
                    logger.warning(f"Invalid integer parameter: {key}")
                    return False
            
            elif field_type == "uuid":
                if not self.validate_uuid(value):
                    logger.warning(f"Invalid UUID parameter: {key}")
                    return False
        
        return True


# Global validator instance
input_validator = InputValidator()

