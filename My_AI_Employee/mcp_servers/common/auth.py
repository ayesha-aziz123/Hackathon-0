"""
OAuth management utility for Silver Tier services
"""
import os
import json
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from pathlib import Path
import base64
import secrets


class OAuthManager:
    """
    Manages OAuth tokens and authentication for various services
    """

    def __init__(self, config_path: Optional[Path] = None):
        """
        Initialize the OAuth manager

        Args:
            config_path: Path to store/load OAuth configuration
        """
        self.config_path = config_path or Path.home() / '.silver_tier_oauth.json'
        self.tokens = self._load_tokens()

    def _load_tokens(self) -> Dict[str, Any]:
        """
        Load OAuth tokens from configuration file

        Returns:
            Dictionary of stored tokens
        """
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    return json.load(f)
            except Exception:
                # If there's an error loading the config, start fresh
                return {}
        return {}

    def _save_tokens(self):
        """
        Save OAuth tokens to configuration file
        """
        # Ensure parent directory exists
        self.config_path.parent.mkdir(parents=True, exist_ok=True)

        try:
            with open(self.config_path, 'w') as f:
                json.dump(self.tokens, f, indent=2)
        except Exception as e:
            print(f"Error saving OAuth tokens: {e}")

    def store_token(self, service: str, token_data: Dict[str, Any]):
        """
        Store OAuth token data for a service

        Args:
            service: Service name (e.g., 'gmail', 'linkedin')
            token_data: Token data including access_token, refresh_token, expires_at, etc.
        """
        if 'tokens' not in self.tokens:
            self.tokens['tokens'] = {}

        # Add timestamp
        token_data['stored_at'] = datetime.now().isoformat()
        self.tokens['tokens'][service] = token_data
        self._save_tokens()

    def get_token(self, service: str) -> Optional[Dict[str, Any]]:
        """
        Get stored OAuth token data for a service

        Args:
            service: Service name

        Returns:
            Token data dictionary or None if not found
        """
        tokens = self.tokens.get('tokens', {})
        token_data = tokens.get(service)

        if token_data:
            # Check if token is expired
            expires_at = token_data.get('expires_at')
            if expires_at:
                try:
                    exp_time = datetime.fromisoformat(expires_at.replace('Z', '+00:00'))
                    if datetime.now() >= exp_time:
                        # Token is expired
                        return None
                except ValueError:
                    # If there's an issue parsing the timestamp, assume valid
                    pass

            return token_data

        return None

    def is_token_valid(self, service: str) -> bool:
        """
        Check if OAuth token for a service is valid

        Args:
            service: Service name

        Returns:
            True if token is valid, False otherwise
        """
        token_data = self.get_token(service)
        return token_data is not None

    def invalidate_token(self, service: str):
        """
        Invalidate/remove OAuth token for a service

        Args:
            service: Service name
        """
        if 'tokens' in self.tokens and service in self.tokens['tokens']:
            del self.tokens['tokens'][service]
            self._save_tokens()

    def refresh_token(self, service: str, refresh_func) -> Optional[Dict[str, Any]]:
        """
        Refresh OAuth token using a refresh function

        Args:
            service: Service name
            refresh_func: Function that takes refresh_token and returns new token data

        Returns:
            New token data or None if refresh failed
        """
        token_data = self.get_token(service)
        if not token_data or 'refresh_token' not in token_data:
            return None

        refresh_token = token_data['refresh_token']
        try:
            new_token_data = refresh_func(refresh_token)
            if new_token_data:
                self.store_token(service, new_token_data)
                return new_token_data
        except Exception as e:
            print(f"Error refreshing token for {service}: {e}")
            # Invalidate the current token if refresh failed
            self.invalidate_token(service)

        return None

    def get_access_token(self, service: str) -> Optional[str]:
        """
        Get access token for a service

        Args:
            service: Service name

        Returns:
            Access token string or None if not available
        """
        token_data = self.get_token(service)
        return token_data.get('access_token') if token_data else None


class GmailOAuthManager(OAuthManager):
    """
    Specialized OAuth manager for Gmail API
    """

    def __init__(self, config_path: Optional[Path] = None):
        super().__init__(config_path)
        self.service_name = 'gmail'

    def get_credentials_from_env(self) -> Optional[Dict[str, str]]:
        """
        Get Gmail credentials from environment variables

        Returns:
            Dictionary with client_id, client_secret, and refresh_token
        """
        client_id = os.getenv('GMAIL_CLIENT_ID')
        client_secret = os.getenv('GMAIL_CLIENT_SECRET')
        refresh_token = os.getenv('GMAIL_REFRESH_TOKEN')

        if client_id and client_secret and refresh_token:
            return {
                'client_id': client_id,
                'client_secret': client_secret,
                'refresh_token': refresh_token
            }

        return None

    def is_configured(self) -> bool:
        """
        Check if Gmail OAuth is properly configured

        Returns:
            True if configured, False otherwise
        """
        env_creds = self.get_credentials_from_env()
        saved_token = self.get_token(self.service_name)

        return bool(env_creds or saved_token)

    def get_authorization_header(self) -> Optional[Dict[str, str]]:
        """
        Get authorization header for Gmail API requests

        Returns:
            Authorization header dictionary or None
        """
        access_token = self.get_access_token(self.service_name)
        if access_token:
            return {'Authorization': f'Bearer {access_token}'}

        return None


class LinkedInOAuthManager(OAuthManager):
    """
    Specialized OAuth manager for LinkedIn API
    """

    def __init__(self, config_path: Optional[Path] = None):
        super().__init__(config_path)
        self.service_name = 'linkedin'

    def get_credentials_from_env(self) -> Optional[Dict[str, str]]:
        """
        Get LinkedIn credentials from environment variables

        Returns:
            Dictionary with client_id, client_secret, and access_token
        """
        client_id = os.getenv('LINKEDIN_CLIENT_ID')
        client_secret = os.getenv('LINKEDIN_CLIENT_SECRET')
        access_token = os.getenv('LINKEDIN_ACCESS_TOKEN')

        if client_id and client_secret and access_token:
            return {
                'client_id': client_id,
                'client_secret': client_secret,
                'access_token': access_token
            }

        return None

    def is_configured(self) -> bool:
        """
        Check if LinkedIn OAuth is properly configured

        Returns:
            True if configured, False otherwise
        """
        env_creds = self.get_credentials_from_env()
        saved_token = self.get_token(self.service_name)

        return bool(env_creds or saved_token)

    def get_authorization_header(self) -> Optional[Dict[str, str]]:
        """
        Get authorization header for LinkedIn API requests

        Returns:
            Authorization header dictionary or None
        """
        access_token = self.get_access_token(self.service_name)
        if access_token:
            return {'Authorization': f'Bearer {access_token}'}

        return None


class WhatsAppOAuthManager(OAuthManager):
    """
    Specialized OAuth manager for WhatsApp (session management)
    Note: WhatsApp Web doesn't use traditional OAuth but we'll manage session tokens
    """

    def __init__(self, config_path: Optional[Path] = None):
        super().__init__(config_path)
        self.service_name = 'whatsapp'

    def store_session_token(self, session_data: Dict[str, Any]):
        """
        Store WhatsApp session data

        Args:
            session_data: Session data including cookies, local storage, etc.
        """
        self.store_token(self.service_name, {
            'session_data': session_data,
            'created_at': datetime.now().isoformat(),
            'expires_at': (datetime.now() + timedelta(days=30)).isoformat()  # 30-day session
        })

    def get_session_token(self) -> Optional[Dict[str, Any]]:
        """
        Get stored WhatsApp session data

        Returns:
            Session data dictionary or None
        """
        token_data = self.get_token(self.service_name)
        return token_data.get('session_data') if token_data else None

    def is_session_valid(self) -> bool:
        """
        Check if WhatsApp session is valid

        Returns:
            True if session is valid, False otherwise
        """
        return self.is_token_valid(self.service_name)


# Global instances for convenience
_gmail_oauth_manager: Optional[GmailOAuthManager] = None
_linkedin_oauth_manager: Optional[LinkedInOAuthManager] = None
_whatsapp_oauth_manager: Optional[WhatsAppOAuthManager] = None


def get_gmail_oauth_manager(config_path: Optional[Path] = None) -> GmailOAuthManager:
    """
    Get or create a Gmail OAuth manager instance

    Args:
        config_path: Path to store/load OAuth configuration

    Returns:
        GmailOAuthManager instance
    """
    global _gmail_oauth_manager
    if _gmail_oauth_manager is None:
        _gmail_oauth_manager = GmailOAuthManager(config_path)
    return _gmail_oauth_manager


def get_linkedin_oauth_manager(config_path: Optional[Path] = None) -> LinkedInOAuthManager:
    """
    Get or create a LinkedIn OAuth manager instance

    Args:
        config_path: Path to store/load OAuth configuration

    Returns:
        LinkedInOAuthManager instance
    """
    global _linkedin_oauth_manager
    if _linkedin_oauth_manager is None:
        _linkedin_oauth_manager = LinkedInOAuthManager(config_path)
    return _linkedin_oauth_manager


def get_whatsapp_oauth_manager(config_path: Optional[Path] = None) -> WhatsAppOAuthManager:
    """
    Get or create a WhatsApp OAuth manager instance

    Args:
        config_path: Path to store/load OAuth configuration

    Returns:
        WhatsAppOAuthManager instance
    """
    global _whatsapp_oauth_manager
    if _whatsapp_oauth_manager is None:
        _whatsapp_oauth_manager = WhatsAppOAuthManager(config_path)
    return _whatsapp_oauth_manager


def get_service_oauth_manager(service: str, config_path: Optional[Path] = None) -> OAuthManager:
    """
    Get the appropriate OAuth manager for a service

    Args:
        service: Service name ('gmail', 'linkedin', 'whatsapp')
        config_path: Path to store/load OAuth configuration

    Returns:
        OAuthManager instance for the service
    """
    if service.lower() == 'gmail':
        return get_gmail_oauth_manager(config_path)
    elif service.lower() == 'linkedin':
        return get_linkedin_oauth_manager(config_path)
    elif service.lower() == 'whatsapp':
        return get_whatsapp_oauth_manager(config_path)
    else:
        # Return generic OAuth manager for other services
        return OAuthManager(config_path)