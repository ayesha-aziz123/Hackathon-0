"""
Duplicate detection for action items to prevent processing the same event multiple times
"""
import hashlib
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, Optional, Set
import pickle


class DuplicateDetector:
    """
    Detects duplicate action items to prevent processing the same event multiple times
    """

    def __init__(self, state_file: Path):
        """
        Initialize the duplicate detector

        Args:
            state_file: Path to store the duplicate detection state
        """
        self.state_file = state_file
        self.state = self._load_state()

    def _load_state(self) -> Dict[str, datetime]:
        """Load the duplicate detection state from file"""
        if self.state_file.exists():
            try:
                with open(self.state_file, 'rb') as f:
                    return pickle.load(f)
            except Exception:
                # If there's an error loading the state, start fresh
                return {}
        return {}

    def _save_state(self):
        """Save the duplicate detection state to file"""
        # Remove expired entries before saving
        self._cleanup_expired()

        # Ensure parent directory exists
        self.state_file.parent.mkdir(parents=True, exist_ok=True)

        try:
            with open(self.state_file, 'wb') as f:
                pickle.dump(self.state, f)
        except Exception as e:
            print(f"Error saving duplicate detector state: {e}")

    def _cleanup_expired(self, max_age_days: int = 7):
        """Remove entries older than max_age_days"""
        cutoff_time = datetime.now() - timedelta(days=max_age_days)
        expired_keys = [
            key for key, timestamp in self.state.items()
            if timestamp < cutoff_time
        ]

        for key in expired_keys:
            del self.state[key]

    def _generate_hash(self, data: Dict[str, Any]) -> str:
        """
        Generate a hash for the given data to use as a unique identifier

        Args:
            data: Dictionary containing the data to hash

        Returns:
            str: Hash of the data
        """
        # Sort the keys to ensure consistent hashing
        sorted_data = json.dumps(data, sort_keys=True, default=str)
        return hashlib.sha256(sorted_data.encode()).hexdigest()

    def is_duplicate(self, data: Dict[str, Any], max_age_minutes: int = 120) -> bool:
        """
        Check if the given data represents a duplicate action

        Args:
            data: Dictionary containing the action data to check
            max_age_minutes: Maximum age in minutes to consider for duplicates

        Returns:
            bool: True if the action is a duplicate, False otherwise
        """
        data_hash = self._generate_hash(data)

        if data_hash in self.state:
            # Check if the entry is still within the time window
            timestamp = self.state[data_hash]
            cutoff_time = datetime.now() - timedelta(minutes=max_age_minutes)

            if timestamp >= cutoff_time:
                return True

        # Clean up expired entries periodically
        if len(self.state) % 10 == 0:  # Every 10th call
            self._cleanup_expired()

        return False

    def record_seen(self, data: Dict[str, Any]):
        """
        Record that we've seen the given data

        Args:
            data: Dictionary containing the action data to record
        """
        data_hash = self._generate_hash(data)
        self.state[data_hash] = datetime.now()
        self._save_state()

    def check_and_record(self, data: Dict[str, Any], max_age_minutes: int = 120) -> bool:
        """
        Check if the data is a duplicate and record it if it's not

        Args:
            data: Dictionary containing the action data to check
            max_age_minutes: Maximum age in minutes to consider for duplicates

        Returns:
            bool: True if this is NOT a duplicate (i.e., it's new), False if it's a duplicate
        """
        if self.is_duplicate(data, max_age_minutes):
            return False

        self.record_seen(data)
        return True


def create_vault_based_duplicate_detector(vault_path: Path) -> DuplicateDetector:
    """
    Create a duplicate detector using the vault's state directory

    Args:
        vault_path: Path to the vault directory

    Returns:
        DuplicateDetector instance
    """
    state_dir = vault_path / ".state"
    state_file = state_dir / "duplicate_detection.pkl"
    return DuplicateDetector(state_file)


# Global instance for convenience (though it's better to create per-vault)
_global_detector: Optional[DuplicateDetector] = None


def get_global_duplicate_detector(vault_path: Path) -> DuplicateDetector:
    """
    Get or create a global duplicate detector instance

    Args:
        vault_path: Path to the vault directory

    Returns:
        DuplicateDetector instance
    """
    global _global_detector
    if _global_detector is None:
        _global_detector = create_vault_based_duplicate_detector(vault_path)
    return _global_detector