"""
Safe vault file operations preserving YAML frontmatter
"""
import os
import json
import yaml
from pathlib import Path
import python_frontmatter
from datetime import datetime
from typing import Dict, Any, Optional


def safe_write_to_vault(
    content: str,
    file_path: Path,
    frontmatter: Optional[Dict[str, Any]] = None,
    append: bool = False
) -> bool:
    """
    Safely write content to vault with preserved YAML frontmatter

    Args:
        content: Content to write to the file
        file_path: Path to the vault file
        frontmatter: Optional frontmatter to include
        append: Whether to append to existing file

    Returns:
        bool: True if successful
    """
    try:
        # Ensure parent directory exists
        file_path.parent.mkdir(parents=True, exist_ok=True)

        # Prepare frontmatter
        fm = frontmatter or {}
        if append and file_path.exists():
            # Preserve existing frontmatter when appending
            existing_post = python_frontmatter.read(file_path)
            existing_fm = existing_post.metadata
            fm.update(existing_fm)

        # Add timestamp if not present
        if 'created_at' not in fm:
            fm['created_at'] = datetime.now().isoformat()

        fm['updated_at'] = datetime.now().isoformat()

        # Write with frontmatter
        with open(file_path, 'w', encoding='utf-8') as f:
            # Write frontmatter
            f.write('---\n')
            yaml.dump(fm, f, default_flow_style=False, allow_unicode=True)
            f.write('---\n\n')

            # Write content
            if append and file_path.exists():
                existing_content = python_frontmatter.read(file_path).content
                f.write(existing_content + '\n' + content)
            else:
                f.write(content)

        return True
    except Exception as e:
        print(f"Error writing to vault: {e}")
        return False


def safe_move_file(source_path: Path, dest_path: Path) -> bool:
    """
    Safely move file between vault folders preserving frontmatter

    Args:
        source_path: Source file path
        dest_path: Destination file path

    Returns:
        bool: True if successful
    """
    try:
        # Read content and frontmatter
        if not source_path.exists():
            return False

        post = python_frontmatter.read(source_path)

        # Update frontmatter with move timestamp
        post.metadata['moved_at'] = datetime.now().isoformat()
        post.metadata['destination'] = str(dest_path.parent.name)

        # Ensure destination directory exists
        dest_path.parent.mkdir(parents=True, exist_ok=True)

        # Write to destination
        python_frontmatter.write(post, dest_path, handler=python_frontmatter.default_handlers[-1])

        # Remove source file
        source_path.unlink()

        return True
    except Exception as e:
        print(f"Error moving file: {e}")
        return False


def read_vault_file(file_path: Path) -> tuple[Optional[dict], Optional[str]]:
    """
    Read vault file and return frontmatter and content separately

    Args:
        file_path: Path to the vault file

    Returns:
        tuple: (frontmatter dict, content string) or (None, None) if error
    """
    try:
        if not file_path.exists():
            return None, None

        post = python_frontmatter.read(file_path)
        return post.metadata, post.content
    except Exception as e:
        print(f"Error reading vault file: {e}")
        return None, None