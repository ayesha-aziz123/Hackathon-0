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

        Args:
            event: File system event object
        """
        if event.is_directory:
            return

        try:
            # Generate a stable ID for the file to prevent duplicates
            file_id = self._generate_stable_id(event.src_path)

            if self.dedupe_tracker.is_processed(file_id):
                self.logger.info(f"Skipping duplicate file: {event.src_path}")
                return

            # Mark as processed before creating action item to prevent race conditions
            self.dedupe_tracker.mark_processed(file_id)

            # Create action item from the new file
            self._create_action_item(event.src_path)

            self.log_event("file_processed", {
                "file_path": event.src_path,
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

        Args:
            filepath: Path to the file to read

        Returns:
            String content of the file (or error message if unreadable)
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return f.read()
        except UnicodeDecodeError:
            # If it's not a text file, return a binary indicator
            return f"[Binary file: {os.path.getsize(filepath)} bytes]"
        except Exception as e:
            return f"[Could not read file: {str(e)}]"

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