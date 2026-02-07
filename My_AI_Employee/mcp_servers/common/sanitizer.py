"""
Credential sanitization utility for audit logs
"""
import re
from typing import Any, Dict, Union, List
import json


class CredentialSanitizer:
    """
    Utility to sanitize credentials and sensitive data from logs and data structures
    """

    # Patterns for detecting sensitive information
    SENSITIVE_PATTERNS = [
        # API keys
        r'(?i)(api[_-]?key)["\']?\s*[=:]\s*["\']?([A-Za-z0-9_-]{20,})["\']?',
        r'(?i)(token)["\']?\s*[=:]\s*["\']?([A-Za-z0-9_-]{20,})["\']?',
        r'(?i)(authorization)["\']?\s*[=:]\s*["\']?(\w+)\s+([A-Za-z0-9._-]+)["\']?',

        # Passwords
        r'(?i)(password|pwd|pass)["\']?\s*[=:]\s*["\']?([^"\',}>\s]+)["\']?',

        # Credit cards (basic pattern)
        r'\b(\d{4}[-\s]?){3}\d{4}\b',
        r'\b(\d{4}[-\s]?){2}\d{4}[-\s]?\d{4}\b',

        # Email addresses (sometimes contain sensitive info)
        r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',

        # Phone numbers
        r'\b(\+\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b',
    ]

    # Keys that typically contain sensitive data
    SENSITIVE_KEYS = {
        'password', 'pwd', 'pass', 'secret', 'token', 'api_key', 'access_token',
        'refresh_token', 'client_secret', 'private_key', 'certificate',
        'credit_card', 'cc_number', 'cvv', 'cvv2', 'pin', 'ssn', 'social_security',
        'api_key', 'authorization', 'auth', 'bearer', 'cookie', 'session_id',
        'jwt', 'oauth_token', 'oauth_verifier', 'verification_code'
    }

    @classmethod
    def sanitize_text(cls, text: str) -> str:
        """
        Sanitize a text string by removing or obfuscating sensitive information

        Args:
            text: Text to sanitize

        Returns:
            Sanitized text
        """
        if not isinstance(text, str):
            return text

        result = text

        # Apply pattern-based sanitization
        for pattern in cls.SENSITIVE_PATTERNS:
            result = re.sub(pattern, lambda m: cls._replace_match(m), result, flags=re.IGNORECASE)

        return result

    @classmethod
    def _replace_match(cls, match) -> str:
        """
        Replace a matched sensitive pattern with sanitized version
        """
        groups = match.groups()
        if len(groups) >= 2:
            key = groups[0]  # The key (e.g., 'password', 'api_key')
            value = groups[-1]  # The value to sanitize

            if key.lower() in ['password', 'pwd', 'pass']:
                return f'{match.group(1)}: "[SANITIZED_PASSWORD]"'
            elif key.lower() in ['api_key', 'token', 'access_token', 'refresh_token']:
                # Show first 4 chars and last 4 chars, hide the middle
                if len(value) > 8:
                    sanitized_value = f"{value[:4]}***{value[-4:]}"
                elif len(value) > 4:
                    sanitized_value = f"{value[:2]}***"
                else:
                    sanitized_value = "***"
                return f'{match.group(1)}: "{sanitized_value}"'
            else:
                # For other sensitive values, show first few chars and hide the rest
                if len(value) > 8:
                    sanitized_value = f"{value[:4]}***{value[-4:]}"
                elif len(value) > 4:
                    sanitized_value = f"{value[:2]}***"
                else:
                    sanitized_value = "***"
                return f'{match.group(1)}: "{sanitized_value}"'

        return '[SANITIZED]'

    @classmethod
    def sanitize_dict(cls, data: Dict[str, Any], depth: int = 0, max_depth: int = 5) -> Dict[str, Any]:
        """
        Recursively sanitize a dictionary by removing or obfuscating sensitive information

        Args:
            data: Dictionary to sanitize
            depth: Current recursion depth
            max_depth: Maximum recursion depth

        Returns:
            Sanitized dictionary
        """
        if depth > max_depth:
            return data

        sanitized = {}
        for key, value in data.items():
            clean_key = key.lower().strip('_')

            if clean_key in cls.SENSITIVE_KEYS:
                # Sanitize sensitive values
                if isinstance(value, str):
                    sanitized[key] = cls._sanitize_sensitive_value(key, value)
                elif isinstance(value, (int, float)):
                    sanitized[key] = cls._sanitize_sensitive_value(key, str(value))
                else:
                    sanitized[key] = '[SANITIZED]'
            elif isinstance(value, dict):
                # Recursively sanitize nested dictionaries
                sanitized[key] = cls.sanitize_dict(value, depth + 1, max_depth)
            elif isinstance(value, list):
                # Sanitize list items
                sanitized[key] = cls.sanitize_list(value, depth + 1, max_depth)
            elif isinstance(value, str):
                # Sanitize string values that might contain sensitive info
                sanitized[key] = cls.sanitize_text(value)
            else:
                sanitized[key] = value

        return sanitized

    @classmethod
    def sanitize_list(cls, data: List[Any], depth: int = 0, max_depth: int = 5) -> List[Any]:
        """
        Sanitize a list by removing or obfuscating sensitive information

        Args:
            data: List to sanitize
            depth: Current recursion depth
            max_depth: Maximum recursion depth

        Returns:
            Sanitized list
        """
        if depth > max_depth:
            return data

        sanitized = []
        for item in data:
            if isinstance(item, dict):
                sanitized.append(cls.sanitize_dict(item, depth + 1, max_depth))
            elif isinstance(item, list):
                sanitized.append(cls.sanitize_list(item, depth + 1, max_depth))
            elif isinstance(item, str):
                sanitized.append(cls.sanitize_text(item))
            else:
                sanitized.append(item)

        return sanitized

    @classmethod
    def _sanitize_sensitive_value(cls, key: str, value: str) -> str:
        """
        Sanitize a specific sensitive value based on its key

        Args:
            key: The key associated with the value
            value: The value to sanitize

        Returns:
            Sanitized value
        """
        key_lower = key.lower()

        if key_lower in ['password', 'pwd', 'pass', 'secret', 'pin']:
            return '[SANITIZED_PASSWORD]'
        elif key_lower in ['credit_card', 'cc_number', 'ssn', 'social_security']:
            # For credit cards and SSNs, show last 4 digits
            if len(value) >= 4:
                return f'[SANITIZED_{len(value)}_DIGITS]: ...{value[-4:]}'
            else:
                return '[SANITIZED]'
        elif key_lower in ['api_key', 'token', 'access_token', 'refresh_token']:
            # Show first 4 chars and last 4 chars, hide the middle
            if len(value) > 8:
                return f"{value[:4]}***{value[-4:]}"
            elif len(value) > 4:
                return f"{value[:2]}***"
            else:
                return "***"
        else:
            # Generic sanitization for other sensitive keys
            if len(value) > 8:
                return f"{value[:4]}***{value[-4:]}"
            elif len(value) > 4:
                return f"{value[:2]}***"
            else:
                return "***"

    @classmethod
    def sanitize_json(cls, json_str: str) -> str:
        """
        Sanitize a JSON string by parsing, sanitizing, and re-stringifying

        Args:
            json_str: JSON string to sanitize

        Returns:
            Sanitized JSON string
        """
        try:
            parsed = json.loads(json_str)
            if isinstance(parsed, dict):
                sanitized = cls.sanitize_dict(parsed)
            elif isinstance(parsed, list):
                sanitized = cls.sanitize_list(parsed)
            else:
                sanitized = parsed

            return json.dumps(sanitized, ensure_ascii=False)
        except json.JSONDecodeError:
            # If it's not valid JSON, treat as text
            return cls.sanitize_text(json_str)

    @classmethod
    def sanitize_object(cls, obj: Any) -> Any:
        """
        Sanitize any object (dict, list, string, or other)

        Args:
            obj: Object to sanitize

        Returns:
            Sanitized object
        """
        if isinstance(obj, dict):
            return cls.sanitize_dict(obj)
        elif isinstance(obj, list):
            return cls.sanitize_list(obj)
        elif isinstance(obj, str):
            return cls.sanitize_text(obj)
        else:
            return obj


# Convenience functions for common use cases
def sanitize_log_message(message: Union[str, Dict, List]) -> Union[str, Dict, List]:
    """
    Sanitize a log message which could be a string, dict, or list

    Args:
        message: Message to sanitize

    Returns:
        Sanitized message
    """
    return CredentialSanitizer.sanitize_object(message)


def sanitize_api_request(request_data: Union[Dict, List]) -> Union[Dict, List]:
    """
    Sanitize API request data before logging

    Args:
        request_data: Request data to sanitize

    Returns:
        Sanitized request data
    """
    return CredentialSanitizer.sanitize_object(request_data)


def sanitize_api_response(response_data: Union[Dict, List]) -> Union[Dict, List]:
    """
    Sanitize API response data before logging

    Args:
        response_data: Response data to sanitize

    Returns:
        Sanitized response data
    """
    return CredentialSanitizer.sanitize_object(response_data)