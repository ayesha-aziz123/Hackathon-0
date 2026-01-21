"""
Script to run the Gmail watcher for My AI Employee.
"""
import sys
import os
import signal
import time

# Add the project root to the path so imports work correctly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from watchers.gmail_watcher import GmailWatcher
from utils.logger import setup_logger


def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully."""
    print("\nReceived interrupt signal. Stopping Gmail watcher...")
    if hasattr(signal_handler, 'watcher'):
        signal_handler.watcher.stop()
    sys.exit(0)


def main():
    """Main function to run the Gmail watcher."""
    logger = setup_logger("gmail_watcher.main")

    print("[LAUNCH] Starting Gmail Watcher for My AI Employee...")
    print("[EMAIL] This will monitor your Gmail account for new important emails")
    print("[ACTION] Action items will be created in the Needs_Action folder")
    print("")

    try:
        # Create and start the Gmail watcher
        watcher = GmailWatcher()
        signal_handler.watcher = watcher  # Store reference for signal handler

        # Set up signal handler for graceful shutdown
        signal.signal(signal.SIGINT, signal_handler)

        print("[LOCK] Authenticating with Gmail API...")
        print("[BROWSER] If this is your first time, a browser window will open for OAuth authentication.")
        print("[AUTH] Please complete the authentication flow in the browser.")
        print("")

        # Start the watcher (this will run indefinitely until interrupted)
        watcher.start()

    except KeyboardInterrupt:
        print("\n🛑 Gmail watcher stopped by user.")
    except Exception as e:
        logger.error(f"Error running Gmail watcher: {str(e)}")
        print(f"[ERROR] Error running Gmail watcher: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()