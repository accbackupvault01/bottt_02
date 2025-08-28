import re
from typing import Optional, List, Dict, Any
from pydantic import validator
import logging

logger = logging.getLogger(__name__)

class InputValidator:
    """Input validation utilities"""
    
    @staticmethod
    def validate_message_content(message: str) -> Dict[str, Any]:
        """Validate chat message content"""
        errors = []
        
        if not message or not message.strip():
            errors.append("Message cannot be empty")
        
        if len(message) > 1000:
            errors.append("Message too long (max 1000 characters)")
        
        if len(message.strip()) < 2:
            errors.append("Message too short (min 2 characters)")
        
        # Check for potentially harmful content
        suspicious_patterns = [
            r'<script[^>]*>.*?</script>',  # Script tags
            r'javascript:',  # JavaScript URLs
            r'data:text/html',  # Data URLs
            r'vbscript:',  # VBScript
        ]
        
        for pattern in suspicious_patterns:
            if re.search(pattern, message, re.IGNORECASE):
                errors.append("Message contains potentially harmful content")
                break
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "sanitized_message": message.strip()
        }
    
    @staticmethod
    def validate_patient_age(age: Optional[int]) -> Dict[str, Any]:
        """Validate patient age"""
        errors = []
        
        if age is not None:
            if not isinstance(age, int):
                errors.append("Age must be a number")
            elif age < 0:
                errors.append("Age cannot be negative")
            elif age > 150:
                errors.append("Age cannot be greater than 150")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors
        }
    
    @staticmethod
    def validate_session_id(session_id: str) -> Dict[str, Any]:
        """Validate session ID format"""
        errors = []
        
        if not session_id:
            errors.append("Session ID is required")
        elif not re.match(r'^[a-zA-Z0-9_-]+$', session_id):
            errors.append("Invalid session ID format")
        elif len(session_id) < 10 or len(session_id) > 100:
            errors.append("Session ID length must be between 10 and 100 characters")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors
        }
    
    @staticmethod
    def validate_file_upload(filename: str, file_size: int, max_size: int = 10485760) -> Dict[str, Any]:
        """Validate file upload parameters"""
        errors = []
        
        if not filename:
            errors.append("Filename is required")
        elif not filename.lower().endswith('.pdf'):
            errors.append("Only PDF files are allowed")
        elif len(filename) > 255:
            errors.append("Filename too long")
        
        if file_size <= 0:
            errors.append("File cannot be empty")
        elif file_size > max_size:
            errors.append(f"File size exceeds maximum allowed size ({max_size} bytes)")
        
        # Check for dangerous filename patterns
        dangerous_patterns = [
            r'\.\./',  # Path traversal
            r'[<>:"|?*]',  # Invalid filename characters
            r'^(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(\.|$)',  # Windows reserved names
        ]
        
        for pattern in dangerous_patterns:
            if re.search(pattern, filename, re.IGNORECASE):
                errors.append("Filename contains invalid characters")
                break
        
        return {
            "valid": len(errors) == 0,
            "errors": errors
        }
    
    @staticmethod
    def validate_search_query(query: str) -> Dict[str, Any]:
        """Validate search query"""
        errors = []
        
        if not query or not query.strip():
            errors.append("Search query cannot be empty")
        elif len(query) > 500:
            errors.append("Search query too long (max 500 characters)")
        elif len(query.strip()) < 2:
            errors.append("Search query too short (min 2 characters)")
        
        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "sanitized_query": query.strip()
        }

class SecurityValidator:
    """Security-focused validation utilities"""
    
    @staticmethod
    def check_sql_injection_patterns(text: str) -> bool:
        """Check for potential SQL injection patterns"""
        sql_patterns = [
            r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|UNION)\b)",
            r"(\b(OR|AND)\s+\d+\s*=\s*\d+)",
            r"(\b(OR|AND)\s+['\"]?\w+['\"]?\s*=\s*['\"]?\w+['\"]?)",
            r"(--|#|/\*|\*/)",
            r"(\bxp_\w+)",
            r"(\bsp_\w+)",
        ]
        
        for pattern in sql_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False
    
    @staticmethod
    def check_xss_patterns(text: str) -> bool:
        """Check for potential XSS patterns"""
        xss_patterns = [
            r"<script[^>]*>.*?</script>",
            r"javascript:",
            r"vbscript:",
            r"onload\s*=",
            r"onerror\s*=",
            r"onclick\s*=",
            r"onmouseover\s*=",
            r"<iframe[^>]*>",
            r"<object[^>]*>",
            r"<embed[^>]*>",
        ]
        
        for pattern in xss_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False
    
    @staticmethod
    def validate_content_security(text: str) -> Dict[str, Any]:
        """Comprehensive security validation of text content"""
        issues = []
        
        if SecurityValidator.check_sql_injection_patterns(text):
            issues.append("Potential SQL injection detected")
        
        if SecurityValidator.check_xss_patterns(text):
            issues.append("Potential XSS content detected")
        
        # Check for excessive special characters
        special_char_ratio = len(re.findall(r'[^a-zA-Z0-9\s]', text)) / len(text) if text else 0
        if special_char_ratio > 0.3:
            issues.append("Excessive special characters detected")
        
        return {
            "safe": len(issues) == 0,
            "issues": issues
        }

def validate_request_data(data: Dict[str, Any], required_fields: List[str]) -> Dict[str, Any]:
    """Validate request data structure"""
    errors = []
    
    # Check required fields
    for field in required_fields:
        if field not in data:
            errors.append(f"Missing required field: {field}")
        elif data[field] is None:
            errors.append(f"Field cannot be null: {field}")
    
    return {
        "valid": len(errors) == 0,
        "errors": errors
    }