"""
Test cases for action item format validation (User Story 5).
"""
import pytest
import frontmatter
import tempfile
import os
from datetime import datetime
from utils.frontmatter_utils import load_action_item, save_action_item


def test_action_item_has_required_frontmatter():
    """Test that action items have required YAML frontmatter fields."""
    # Create a temporary action item with required fields
    temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False)
    post = frontmatter.Post(content="Test content")
    post.metadata = {
        'type': 'file_drop',
        'received': datetime.now().isoformat(),
        'status': 'pending',
        'priority': 'auto'
    }

    # Use the same approach as the actual implementation
    content = frontmatter.dumps(post)
    with open(temp_file.name, 'w', encoding='utf-8') as f:
        f.write(content)
    temp_file.close()

    # Load the action item and verify required fields exist
    loaded_post = load_action_item(temp_file.name)

    assert 'type' in loaded_post
    assert 'received' in loaded_post
    assert 'status' in loaded_post
    assert 'priority' in loaded_post

    # Clean up
    os.unlink(temp_file.name)


def test_action_item_received_is_iso_timestamp():
    """Test that the received field is in ISO 8601 format."""
    temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False)
    iso_time = datetime.now().isoformat()
    post = frontmatter.Post(content="Test content")
    post.metadata = {
        'type': 'file_drop',
        'received': iso_time,
        'status': 'pending',
        'priority': 'auto'
    }

    # Use the same approach as the actual implementation
    content = frontmatter.dumps(post)
    with open(temp_file.name, 'w', encoding='utf-8') as f:
        f.write(content)
    temp_file.close()

    loaded_post = load_action_item(temp_file.name)

    # Verify the received field is properly formatted
    received_time = loaded_post['received']
    # Should be able to parse as ISO format
    datetime.fromisoformat(received_time.replace('Z', '+00:00'))

    # Clean up
    os.unlink(temp_file.name)


def test_file_drop_references_original_path():
    """Test that action items created from file drops reference the original path."""
    temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False)
    original_path = "/some/original/path.txt"
    post = frontmatter.Post(content="Test content")
    post.metadata = {
        'type': 'file_drop',
        'received': datetime.now().isoformat(),
        'status': 'pending',
        'priority': 'auto',
        'original_path': original_path
    }

    # Use the same approach as the actual implementation
    content = frontmatter.dumps(post)
    with open(temp_file.name, 'w', encoding='utf-8') as f:
        f.write(content)
    temp_file.close()

    loaded_post = load_action_item(temp_file.name)

    assert 'original_path' in loaded_post
    assert loaded_post['original_path'] == original_path

    # Clean up
    os.unlink(temp_file.name)


def test_frontmatter_preservation_on_load_dump():
    """Test that YAML frontmatter is preserved when loading and saving."""
    temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False)
    original_metadata = {
        'type': 'file_drop',
        'received': datetime.now().isoformat(),
        'status': 'pending',
        'priority': 'high',
        'custom_field': 'custom_value'
    }

    post = frontmatter.Post(content="Test content")
    post.metadata = original_metadata

    # Use the same approach as the actual implementation
    content = frontmatter.dumps(post)
    with open(temp_file.name, 'w', encoding='utf-8') as f:
        f.write(content)
    temp_file.close()

    # Load and save the post again
    loaded_post = load_action_item(temp_file.name)
    save_action_item(loaded_post, temp_file.name)

    # Reload and verify all metadata is preserved
    reloaded_post = load_action_item(temp_file.name)

    for key, value in original_metadata.items():
        assert key in reloaded_post
        assert reloaded_post[key] == value

    # Clean up
    os.unlink(temp_file.name)