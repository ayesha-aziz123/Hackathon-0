"""
Item archiver for moving processed items to the Done folder.
"""
import os
import shutil
from datetime import datetime
from pathlib import Path
import frontmatter
from ..utils.logger import setup_logger


def archive_to_done(source_file_path: str, vault_path: str, additional_metadata: dict = None) -> str:
    """
    Move a processed action item from Needs_Action to Done folder, preserving frontmatter.

    Args:
        source_file_path: Path to the source action item
        vault_path: Path to the Obsidian vault
        additional_metadata: Additional metadata to add to the archived item

    Returns:
        Path to the archived file in the Done folder
    """
    logger = setup_logger("vault_ops.item_archiver")

    # Load the existing frontmatter
    try:
        post = frontmatter.load(source_file_path)
    except Exception as e:
        logger.error(f"Error loading frontmatter from {source_file_path}: {str(e)}")
        # Create a basic post if loading failed
        with open(source_file_path, 'r') as f:
            content = f.read()
        post = frontmatter.Post(content=content)

    # Update the status to processed
    post.metadata['status'] = 'processed'
    post.metadata['processed'] = datetime.now().isoformat()

    # Add any additional metadata
    if additional_metadata:
        post.metadata.update(additional_metadata)

    # Create Done folder if it doesn't exist
    done_path = os.path.join(vault_path, "Done")
    os.makedirs(done_path, exist_ok=True)

    # Generate destination filename
    source_filename = Path(source_file_path).name
    name_part, ext_part = os.path.splitext(source_filename)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    archived_filename = f"{name_part}_archived_{timestamp}{ext_part}"
    archived_file_path = os.path.join(done_path, archived_filename)

    # Write the updated post to the Done folder
    content = frontmatter.dumps(post)
    with open(archived_file_path, 'w', encoding='utf-8') as f:
        f.write(content)

    # Remove the original file from Needs_Action
    os.remove(source_file_path)

    logger.info(f"Archived item: {source_file_path} -> {archived_file_path}")
    return archived_file_path