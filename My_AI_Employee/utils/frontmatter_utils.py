"""
Frontmatter utilities for handling YAML frontmatter in markdown files.
"""
import frontmatter
import os
from typing import Dict, Any


def load_action_item(filepath: str) -> frontmatter.Post:
    """
    Load a markdown file with YAML frontmatter as an action item.

    Args:
        filepath: Path to the markdown file

    Returns:
        frontmatter.Post object containing metadata and content
    """
    with open(filepath, 'r', encoding='utf-8') as f:
        post = frontmatter.load(f)
    return post


def save_action_item(post: frontmatter.Post, filepath: str) -> None:
    """
    Save a frontmatter.Post object to a markdown file, preserving YAML frontmatter.

    Args:
        post: frontmatter.Post object to save
        filepath: Path where to save the markdown file
    """
    content = frontmatter.dumps(post)
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)