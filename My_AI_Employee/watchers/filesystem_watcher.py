"""
Filesystem watcher implementation for My AI Employee.
Monitors a specified folder for new files and creates action items in the vault.
"""
import os
import time
from datetime import datetime
from pathlib import Path
import frontmatter
from watchdog.observers import Observer
from watchdog.observers.polling import PollingObserver
from watchdog.events import FileSystemEventHandler
from config import config
from utils.dedupe_state import DedupeTracker
from utils.logger import setup_logger
from watchers.base_watcher import BaseWatcher


class FilesystemWatcher(BaseWatcher, FileSystemEventHandler):
    """
    Filesystem watcher that monitors a folder for new files and creates action items.
    """

    def __init__(self, vault_path: str = None, watch_folder: str = None, watch_mode: str = "events"):
        """
        Initialize the filesystem watcher.

        Args:
            vault_path: Path to the Obsidian vault
            watch_folder: Path to the folder being monitored
            watch_mode: "events" for native events, "polling" for polling (for WSL/CIFS)
        """
        super().__init__("filesystem")
        self.vault_path = vault_path or config.VAULT_PATH
        self.watch_folder = watch_folder or config.WATCH_FOLDER
        self.watch_mode = watch_mode
        self.dedupe_tracker = DedupeTracker(config.DEDUPE_STATE_FILE)

        # Create vault directories if they don't exist
        self._setup_vault_structure()

        # Initialize observer based on mode
        if watch_mode == "polling":
            self.observer = PollingObserver()
            self.logger.info("Using PollingObserver (for WSL/CIFS compatibility)")
        else:
            self.observer = Observer()
            self.logger.info("Using native Observer")

    def _setup_vault_structure(self):
        """Create the required vault structure if it doesn't exist."""
        vault_dirs = [
            os.path.join(self.vault_path, "Inbox"),
            os.path.join(self.vault_path, "Needs_Action"),
            os.path.join(self.vault_path, "Done"),
            os.path.join(self.vault_path, "Plans")
        ]

        for vault_dir in vault_dirs:
            os.makedirs(vault_dir, exist_ok=True)
            self.logger.debug(f"Ensured directory exists: {vault_dir}")

        # Create initial Dashboard.md if it doesn't exist
        dashboard_path = os.path.join(self.vault_path, "Dashboard.md")
        if not os.path.exists(dashboard_path):
            with open(dashboard_path, 'w') as f:
                f.write("# AI Employee Dashboard\n\n")
                f.write("## Status\n- Last watcher run: Never\n- Pending items: 0\n- Processed today: 0\n\n")
                f.write("## Recent Activity\n- No activity recorded\n\n")
                f.write("## Warnings\n- No warnings\n")

        # Create initial Company_Handbook.md if it doesn't exist
        handbook_path = os.path.join(self.vault_path, "Company_Handbook.md")
        if not os.path.exists(handbook_path):
            with open(handbook_path, 'w') as f:
                f.write("# Company Handbook\n\n")
                f.write("## Watcher Settings\n- Check interval: 60 seconds\n- Monitored folder: [configured path]\n\n")
                f.write("## Processing Rules\n- High priority: Items from boss@example.com\n")
                f.write("- Medium priority: Project-related items\n- Low priority: General notifications\n\n")
                f.write("## Priority Definitions\n- High: Requires response within 24 hours\n")
                f.write("- Medium: Should be addressed within a week\n- Low: Can be deferred indefinitely\n")

    def on_created(self, event):
        """
        Handle file creation events.
        Simplified to handle files more reliably by focusing on actual files.

        Args:
            event: File system event object
        """
        if event.is_directory:
            return

        try:
            # Extract the actual filename from the event path (remove temporary suffixes)
            actual_file_path = event.src_path

            # If this looks like a temporary file, try to get the actual file
            if '.tmp.' in event.src_path:
                # Extract the base filename without the temporary suffix
                base_part = event.src_path.split('.tmp.')[0]
                if '\\' in base_part:
                    actual_file_path = base_part.replace('\\', os.sep)
                else:
                    actual_file_path = base_part

            # Use the original file path if it exists, otherwise fall back to event path
            final_path = actual_file_path if os.path.exists(actual_file_path) else event.src_path

            # Wait briefly to ensure file is fully written
            import time
            time.sleep(0.2)

            # Sometimes the file name might be different, so let's look for the actual file
            dir_path = os.path.dirname(final_path)
            if dir_path and os.path.exists(dir_path):
                event_filename = os.path.basename(event.src_path)

                # Try to find the actual file by looking for files without temporary suffixes
                if '.tmp.' in event_filename:
                    actual_filename = event_filename.split('.tmp.')[0].split('\\')[-1]
                    actual_file_path = os.path.join(dir_path, actual_filename)

                    # Check if the actual file exists
                    if os.path.exists(actual_file_path):
                        final_path = actual_file_path
                    else:
                        # If actual file doesn't exist yet, wait a bit and check again
                        for _ in range(5):
                            if os.path.exists(actual_file_path):
                                final_path = actual_file_path
                                break
                            time.sleep(0.3)

            # Generate a stable ID for the file to prevent duplicates
            file_id = self._generate_stable_id(final_path)

            if self.dedupe_tracker.is_processed(file_id):
                self.logger.info(f"Skipping duplicate file: {final_path}")
                return

            # Mark as processed before creating action item to prevent race conditions
            self.dedupe_tracker.mark_processed(file_id)

            # Create action item from the new file
            self._create_action_item(final_path)

            self.log_event("file_processed", {
                "file_path": final_path,
                "action_item_created": True
            })

        except Exception as e:
            self.logger.error(f"Error processing file {event.src_path}: {str(e)}")
            # Continue running despite individual file errors

    def _generate_stable_id(self, filepath: str) -> str:
        """
        Generate a stable ID for a file to prevent duplicate processing.

        Args:
            filepath: Path to the file

        Returns:
            Stable identifier for the file
        """
        return self.dedupe_tracker.generate_file_hash(filepath)

    def _create_action_item(self, filepath: str):
        """
        Create an action item in the Needs_Action folder based on the dropped file.

        Args:
            filepath: Path to the dropped file
        """
        try:
            # Generate a unique filename for the action item
            filename = Path(filepath).stem
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            action_item_filename = f"{filename}_{timestamp}.md"
            action_item_path = os.path.join(self.vault_path, "Needs_Action", action_item_filename)

            # Create the action item with YAML frontmatter
            post = frontmatter.Post(content=f"Original file: `{filepath}`\n\nFile content:\n```\n{self._read_file_content(filepath)[:1000]}\n```\n\nProcess this file according to company handbook guidelines.")

            # Add required frontmatter fields
            post.metadata = {
                'type': 'file_drop',
                'received': datetime.now().isoformat(),
                'status': 'pending',
                'priority': 'auto',
                'source_id': f'FILE_{os.path.basename(filepath)}_{timestamp}',
                'original_path': filepath
            }

            # Write the action item to the vault
            content = frontmatter.dumps(post)
            with open(action_item_path, 'w', encoding='utf-8') as f:
                f.write(content)

            self.logger.info(f"Created action item: {action_item_path}")

        except Exception as e:
            self.logger.error(f"Error creating action item for {filepath}: {str(e)}")

    def _read_file_content(self, filepath: str) -> str:
        """
        Safely read file content, handling different file types.
        Improved to handle temporary files and permission issues.

        Args:
            filepath: Path to the file to read

        Returns:
            String content of the file (or error message if unreadable)
        """
        import time
        import os

        # First, try to get the original filename without temporary suffix
        original_filepath = filepath
        if '.tmp.' in filepath:
            # Extract the original filename before the temporary suffix
            base_parts = filepath.split('.tmp.')[0]
            if '\\' in base_parts:
                base_path, original_name = os.path.split(base_parts)
                # Look for the actual file in the same directory
                actual_dir = os.path.dirname(filepath)
                actual_filename = original_name.split('\\')[-1]
                original_filepath = os.path.join(actual_dir, actual_filename)

        # Try the original file path first
        for attempt_path in [original_filepath, filepath]:
            try:
                # Wait briefly to ensure file is not locked
                time.sleep(0.1)

                # Check if file exists and is readable
                if os.path.exists(attempt_path) and os.access(attempt_path, os.R_OK):
                    with open(attempt_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        # Limit content length to prevent huge files
                        return content[:2000]  # Limit to 2000 characters
            except UnicodeDecodeError:
                # If it's not a text file, return a binary indicator
                try:
                    return f"[Binary file: {os.path.getsize(attempt_path)} bytes]"
                except:
                    return "[Binary file: size unknown]"
            except Exception as e:
                # If we can't read this path, try the next one
                continue

        # If all attempts fail, return error message
        return f"[Could not read file: {os.path.basename(filepath)} - File may be temporary or locked during write]"

    def start(self):
        """Start the filesystem watcher."""
        self.observer.schedule(self, self.watch_folder, recursive=False)
        self.observer.start()
        self.is_running = True
        self.logger.info(f"Started filesystem watcher on: {self.watch_folder}")

        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()

    def stop(self):
        """Stop the filesystem watcher."""
        self.observer.stop()
        self.observer.join()
        self.is_running = False
        self.logger.info("Stopped filesystem watcher")