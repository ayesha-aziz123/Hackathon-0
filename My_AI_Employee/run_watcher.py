#!/usr/bin/env python3
"""
Entry point script to run the filesystem watcher.
"""
import argparse
import sys
import os
from pathlib import Path

# Add the project root to the path so imports work correctly
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# from My_AI_Employee.watchers.filesystem_watcher import FilesystemWatcher
from watchers.filesystem_watcher import FilesystemWatcher


def main():
    parser = argparse.ArgumentParser(description="Run the filesystem watcher for My AI Employee")
    parser.add_argument("--vault-path", type=str, help="Path to the Obsidian vault")
    parser.add_argument("--watch-folder", type=str, help="Path to the folder to monitor")
    parser.add_argument("--watch-mode", type=str, choices=["events", "polling"],
                        default="events", help="Watch mode: events (native) or polling (for WSL)")

    args = parser.parse_args()

    # Use config values if not provided via command line
    vault_path = args.vault_path
    watch_folder = args.watch_folder
    watch_mode = args.watch_mode

    # Create and start the watcher
    watcher = FilesystemWatcher(vault_path=vault_path, watch_folder=watch_folder, watch_mode=watch_mode)

    try:
        watcher.start()
    except KeyboardInterrupt:
        print("\nStopping watcher...")
        watcher.stop()


if __name__ == "__main__":
    main()