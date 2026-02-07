"""
Dead letter queue for failed actions in the Silver Tier AI Employee system.
Handles actions that consistently fail after multiple retries.
"""
import json
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Any, Optional
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__)))

from mcp_servers.common.sanitizer import sanitize_log_message


class DeadLetterQueue:
    """
    Dead letter queue to handle actions that consistently fail after multiple retries.
    """

    def __init__(self, vault_path: Path, max_retries: int = 3):
        """
        Initialize the dead letter queue.

        Args:
            vault_path: Path to the vault directory
            max_retries: Maximum number of retries before moving to dead letter queue
        """
        self.vault_path = vault_path
        self.dead_letter_folder = vault_path / "Dead_Letter"
        self.failed_folder = vault_path / "Failed"
        self.max_retries = max_retries

        # Ensure dead letter directory exists
        self.dead_letter_folder.mkdir(parents=True, exist_ok=True)

    def move_to_dead_letter(self, file_path: Path, error_details: str, retry_count: int = 0):
        """
        Move a failed action item to the dead letter queue.

        Args:
            file_path: Path to the action item file to move
            error_details: Details about why the action failed
            retry_count: Number of retries attempted
        """
        try:
            # Read the original file
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Add dead letter information to the frontmatter
            import frontmatter
            post = frontmatter.read(file_path)

            # Update frontmatter with dead letter information
            post.metadata['status'] = 'dead_letter'
            post.metadata['moved_to_dead_letter_at'] = datetime.now().isoformat()
            post.metadata['final_error'] = error_details
            post.metadata['retry_count'] = retry_count
            post.metadata['dead_letter_reason'] = 'Exceeded maximum retry attempts'

            # Create a new filename with timestamp to avoid conflicts
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            original_stem = file_path.stem
            dead_letter_filename = f"{original_stem}_dead_letter_{timestamp}.md"
            dead_letter_path = self.dead_letter_folder / dead_letter_filename

            # Write to dead letter queue
            frontmatter.write(post, dead_letter_path)

            # Remove the original file
            file_path.unlink()

            print(f"Moved failed action to dead letter queue: {dead_letter_path.name}")

        except Exception as e:
            print(f"Error moving file to dead letter queue: {e}")
            # If we can't move to dead letter, at least move to failed
            try:
                failed_path = self.failed_folder / file_path.name
                shutil.move(str(file_path), str(failed_path))
            except:
                # If all else fails, just log the error
                print(f"Could not move file anywhere: {file_path}")

    def should_move_to_dead_letter(self, retry_count: int) -> bool:
        """
        Determine if an action should be moved to the dead letter queue.

        Args:
            retry_count: Number of retries attempted

        Returns:
            True if the action should be moved to dead letter queue
        """
        return retry_count >= self.max_retries

    def get_dead_letter_items(self) -> list:
        """
        Get all items currently in the dead letter queue.

        Returns:
            List of file paths for items in the dead letter queue
        """
        return list(self.dead_letter_folder.glob("*.md"))

    def retry_dead_letter_item(self, file_path: Path, approved_folder: Path) -> bool:
        """
        Move an item from dead letter queue back to approved for retry (if approved by user).

        Args:
            file_path: Path to the dead letter item to retry
            approved_folder: Path to the approved folder

        Returns:
            True if the item was successfully moved to approved folder
        """
        try:
            # Read the dead letter file
            import frontmatter
            post = frontmatter.read(file_path)

            # Reset retry counter and status
            post.metadata['retry_count'] = 0
            post.metadata['status'] = 'retry_approved'
            post.metadata['retried_from_dead_letter_at'] = datetime.now().isoformat()

            # Move back to approved folder
            approved_path = approved_folder / file_path.name
            frontmatter.write(post, approved_path)

            # Remove from dead letter queue
            file_path.unlink()

            print(f"Retried dead letter item: {approved_path.name}")
            return True

        except Exception as e:
            print(f"Error retrying dead letter item: {e}")
            return False

    def cleanup_old_dead_letters(self, days_to_keep: int = 90):
        """
        Remove dead letter items older than the specified number of days.

        Args:
            days_to_keep: Number of days to keep dead letter items before removal
        """
        cutoff_date = datetime.now() - timedelta(days=days_to_keep)

        for file_path in self.dead_letter_folder.glob("*.md"):
            # Get file modification time
            mod_time = datetime.fromtimestamp(file_path.stat().st_mtime)

            if mod_time < cutoff_date:
                try:
                    file_path.unlink()
                    print(f"Removed old dead letter item: {file_path.name}")
                except Exception as e:
                    print(f"Error removing old dead letter item {file_path.name}: {e}")


# Global instance for convenience
_dead_letter_queue: Optional[DeadLetterQueue] = None


def get_dead_letter_queue(vault_path: Path) -> DeadLetterQueue:
    """
    Get or create a dead letter queue instance.

    Args:
        vault_path: Path to the vault directory

    Returns:
        DeadLetterQueue instance
    """
    global _dead_letter_queue
    if _dead_letter_queue is None:
        _dead_letter_queue = DeadLetterQueue(vault_path)
    return _dead_letter_queue