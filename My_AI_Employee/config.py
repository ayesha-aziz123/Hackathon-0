"""
Configuration management for My AI Employee.
"""
import os
from typing import Optional


class Config:
    """
    Centralized configuration management for the AI Employee.
    """

    def __init__(self):
        # Vault configuration
        self.VAULT_PATH = os.getenv('VAULT_PATH', './AI_Employee_Vault')

        # Watch folder configuration
        self.WATCH_FOLDER = os.getenv('WATCH_FOLDER', './watch_folder')

        # Watcher configuration
        self.WATCHER_INTERVAL = int(os.getenv('WATCHER_INTERVAL', '60'))
        self.USE_POLLING = os.getenv('USE_POLLING', 'false').lower() == 'true'

        # Dedupe state file path (outside vault to prevent conflicts)
        self.DEDUPE_STATE_FILE = os.getenv('DEDUPE_STATE_FILE', './.state/dedupe.json')

        # Logging configuration
        self.LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

    def validate_paths(self) -> bool:
        """
        Validate that required paths exist or can be created.

        Returns:
            True if paths are valid, False otherwise
        """
        try:
            # Check if vault path is accessible
            vault_dir = os.path.dirname(self.VAULT_PATH) if '.' in self.VAULT_PATH else self.VAULT_PATH
            if vault_dir and not os.path.exists(vault_dir):
                os.makedirs(vault_dir, exist_ok=True)

            # Check if watch folder exists or can be created
            if not os.path.exists(self.WATCH_FOLDER):
                os.makedirs(self.WATCH_FOLDER, exist_ok=True)

            # Check if dedupe state directory exists or can be created
            dedupe_dir = os.path.dirname(self.DEDUPE_STATE_FILE)
            if dedupe_dir and not os.path.exists(dedupe_dir):
                os.makedirs(dedupe_dir, exist_ok=True)

            return True
        except Exception:
            return False


# Global configuration instance
config = Config()