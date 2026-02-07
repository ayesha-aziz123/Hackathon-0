#!/usr/bin/env python3
"""
Entry point script to run the watchers for My AI Employee (Bronze and Silver tiers).
"""
import argparse
import sys
import os
from pathlib import Path

# Add the project root to the path so imports work correctly
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def main():
    parser = argparse.ArgumentParser(description="Run the watchers for My AI Employee (Bronze and Silver tiers)")
    parser.add_argument("--vault-path", type=str, help="Path to the Obsidian vault")
    parser.add_argument("--watch-folder", type=str, help="Path to the folder to monitor")
    parser.add_argument("--watch-mode", type=str, choices=["events", "polling"],
                        default="events", help="Watch mode: events (native) or polling (for WSL)")
    parser.add_argument("--watcher", choices=["filesystem", "gmail", "whatsapp", "linkedin", "all"],
                        default="filesystem", help="Specify which watcher(s) to run")

    args = parser.parse_args()

    if args.watcher == "all":
        # Import and run the multi-watcher runner
        from watchers.multi_watcher_runner import main as multi_watcher_main
        # Set up arguments for the multi-watcher runner
        import sys
        original_argv = sys.argv[:]
        sys.argv = ['run_watcher.py', '--watcher', 'all']

        # Add any additional arguments if provided
        if args.vault_path:
            sys.argv.extend(['--vault-path', args.vault_path])
        if args.watch_folder:
            sys.argv.extend(['--watch-folder', args.watch_folder])
        if args.watch_mode:
            sys.argv.extend(['--watch-mode', args.watch_mode])

        try:
            multi_watcher_main()
        except KeyboardInterrupt:
            print("\nStopping all watchers...")
        finally:
            sys.argv = original_argv
    elif args.watcher == "filesystem":
        # Original filesystem watcher functionality
        from watchers.filesystem_watcher import FilesystemWatcher

        # Use config values if not provided via command line
        vault_path = args.vault_path
        watch_folder = args.watch_folder
        watch_mode = args.watch_mode

        # Create and start the watcher
        watcher = FilesystemWatcher(vault_path=vault_path, watch_folder=watch_folder, watch_mode=watch_mode)

        try:
            watcher.start()
        except KeyboardInterrupt:
            print("\nStopping filesystem watcher...")
            watcher.stop()
    else:
        # Import and run specific watcher
        if args.watcher == "gmail":
            from watchers.gmail_watcher import GmailWatcher
            watcher = GmailWatcher()
        elif args.watcher == "whatsapp":
            from watchers.whatsapp_watcher import SyncWhatsAppWatcher
            watcher = SyncWhatsAppWatcher()
        elif args.watcher == "linkedin":
            from watchers.linkedin_watcher import LinkedInWatcher
            watcher = LinkedInWatcher()

        try:
            watcher.start()
        except KeyboardInterrupt:
            print(f"\nStopping {args.watcher} watcher...")
            if hasattr(watcher, 'stop'):
                watcher.stop()


if __name__ == "__main__":
    main()