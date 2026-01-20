"""
Action item reader for processing pending items in the vault.
"""
import os
from pathlib import Path
from typing import List
import frontmatter
from ..utils.logger import setup_logger


def read_pending_items(vault_path: str) -> List[tuple[str, frontmatter.Post]]:
    """
    Read all pending action items from the Needs_Action folder.

    Args:
        vault_path: Path to the Obsidian vault

    Returns:
        List of tuples containing (file_path, frontmatter.Post) for each pending item
    """
    logger = setup_logger("vault_ops.action_item_reader")

    needs_action_path = os.path.join(vault_path, "Needs_Action")
    pending_items = []

    if not os.path.exists(needs_action_path):
        logger.warning(f"Needs_Action folder does not exist: {needs_action_path}")
        return []

    for filename in os.listdir(needs_action_path):
        if filename.endswith('.md'):
            file_path = os.path.join(needs_action_path, filename)
            try:
                post = frontmatter.load(file_path)

                # Check if item is truly pending (status is pending or missing)
                status = post.metadata.get('status', 'pending')
                if status.lower() == 'pending':
                    pending_items.append((file_path, post))
                    logger.debug(f"Found pending item: {filename}")

            except Exception as e:
                logger.error(f"Error reading action item {file_path}: {str(e)}")
                # Add to results anyway so the main process can handle malformed items
                pending_items.append((file_path, None))

    logger.info(f"Found {len(pending_items)} pending action items")
    return pending_items