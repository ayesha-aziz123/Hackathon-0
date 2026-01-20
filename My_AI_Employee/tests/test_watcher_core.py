"""
Test cases for watcher core functionality (User Story 1).
"""
import pytest
import tempfile
import os
from unittest.mock import Mock, patch
from datetime import datetime
from watchers.filesystem_watcher import FilesystemWatcher
from utils.dedupe_state import DedupeTracker


def test_watcher_creates_action_item():
    """Test that the watcher creates an action item when a file is dropped."""
    with tempfile.TemporaryDirectory() as temp_dir:
        vault_path = os.path.join(temp_dir, "vault")
        watch_folder = os.path.join(temp_dir, "watch")
        os.makedirs(vault_path)
        os.makedirs(watch_folder)

        # Create a test file in the watch folder
        test_file = os.path.join(watch_folder, "test.txt")
        with open(test_file, 'w') as f:
            f.write("Test content")

        # Create the watcher
        watcher = FilesystemWatcher(
            vault_path=vault_path,
            watch_folder=watch_folder,
            watch_mode="polling"  # Use polling for tests
        )

        # Simulate the file creation event
        mock_event = Mock()
        mock_event.is_directory = False
        mock_event.src_path = test_file

        # Call on_created to simulate the event
        watcher.on_created(mock_event)

        # Check that an action item was created in Needs_Action
        needs_action_dir = os.path.join(vault_path, "Needs_Action")
        assert os.path.exists(needs_action_dir)

        action_files = os.listdir(needs_action_dir)
        assert len(action_files) > 0

        # Check that the action item has proper frontmatter
        action_file = os.path.join(needs_action_dir, action_files[0])
        import frontmatter
        post = frontmatter.load(action_file)

        assert 'type' in post
        assert 'received' in post
        assert 'status' in post


def test_watcher_prevents_duplicates():
    """Test that the watcher prevents duplicate action items."""
    with tempfile.TemporaryDirectory() as temp_dir:
        vault_path = os.path.join(temp_dir, "vault")
        watch_folder = os.path.join(temp_dir, "watch")
        os.makedirs(vault_path)
        os.makedirs(watch_folder)

        # Create a test file in the watch folder
        test_file = os.path.join(watch_folder, "test.txt")
        with open(test_file, 'w') as f:
            f.write("Test content")

        # Create the watcher
        watcher = FilesystemWatcher(
            vault_path=vault_path,
            watch_folder=watch_folder,
            watch_mode="polling"
        )

        # Simulate the same file creation event twice
        mock_event = Mock()
        mock_event.is_directory = False
        mock_event.src_path = test_file

        # First call
        watcher.on_created(mock_event)

        # Second call with same file
        watcher.on_created(mock_event)

        # Check that only one action item was created
        needs_action_dir = os.path.join(vault_path, "Needs_Action")
        action_files = os.listdir(needs_action_dir) if os.path.exists(needs_action_dir) else []

        # Should have only one action item despite two events
        assert len(action_files) == 1


def test_watcher_continues_after_error():
    """Test that the watcher continues running after encountering an error."""
    with tempfile.TemporaryDirectory() as temp_dir:
        vault_path = os.path.join(temp_dir, "vault")
        watch_folder = os.path.join(temp_dir, "watch")
        os.makedirs(vault_path)
        os.makedirs(watch_folder)

        # Create a test file in the watch folder
        test_file = os.path.join(watch_folder, "test.txt")
        with open(test_file, 'w') as f:
            f.write("Test content")

        # Create the watcher
        watcher = FilesystemWatcher(
            vault_path=vault_path,
            watch_folder=watch_folder,
            watch_mode="polling"
        )

        # Mock the _create_action_item method to raise an exception
        with patch.object(watcher, '_create_action_item', side_effect=Exception("Test error")):
            # This should not crash the watcher
            mock_event = Mock()
            mock_event.is_directory = False
            mock_event.src_path = test_file

            # This call should handle the error gracefully
            watcher.on_created(mock_event)

        # The watcher should still be functional
        assert hasattr(watcher, 'logger')  # Should still have logger