"""
Deduplication state tracker to prevent processing the same items multiple times.
"""
import json
import os
from typing import Set, Optional
import hashlib


class DedupeTracker:
    """
    Tracks processed items to prevent duplicate action item creation.
    Stores state in a JSON file outside the vault to avoid conflicts.
    """

    def __init__(self, state_file_path: str):
        """
        Initialize the dedupe tracker.

        Args:
            state_file_path: Path to the JSON file for storing dedupe state
        """
        self.state_file_path = state_file_path
        self.processed_ids = self._load_state()

    def _load_state(self) -> Set[str]:
        """Load the set of processed IDs from the state file."""
        if os.path.exists(self.state_file_path):
            with open(self.state_file_path, 'r') as f:
                data = json.load(f)
                return set(data.get('processed_ids', []))
        return set()

    def _save_state(self) -> None:
        """Save the current set of processed IDs to the state file."""
        os.makedirs(os.path.dirname(self.state_file_path), exist_ok=True)
        with open(self.state_file_path, 'w') as f:
            json.dump({'processed_ids': list(self.processed_ids)}, f)

    def is_processed(self, item_id: str) -> bool:
        """
        Check if an item has already been processed.

        Args:
            item_id: Unique identifier for the item

        Returns:
            True if the item has been processed before, False otherwise
        """
        return item_id in self.processed_ids

    def mark_processed(self, item_id: str) -> None:
        """
        Mark an item as processed.

        Args:
            item_id: Unique identifier for the item
        """
        self.processed_ids.add(item_id)
        self._save_state()

    def generate_file_hash(self, filepath: str) -> str:
        """
        Generate a stable hash for a file based on its path and stats.

        Args:
            filepath: Path to the file

        Returns:
            Stable hash string identifying the file
        """
        stat = os.stat(filepath)
        # Combine file path, size, and modification time for a stable ID
        combined = f"{filepath}_{stat.st_size}_{int(stat.st_mtime)}"
        return hashlib.sha256(combined.encode()).hexdigest()