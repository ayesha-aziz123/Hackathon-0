"""
Master script to run all watchers simultaneously for My AI Employee.
This script runs the filesystem watcher, Gmail watcher, and WhatsApp watcher in parallel.
"""
import sys
import os
import signal
import time
import multiprocessing
from threading import Thread
import queue
import subprocess
import logging

# Add the project root to the path so imports work correctly
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from watchers.filesystem_watcher import FilesystemWatcher
from watchers.gmail_watcher import GmailWatcher
from utils.logger import setup_logger


def run_filesystem_watcher(vault_path=None, watch_folder=None, watch_mode=None):
    """
    Function to run the filesystem watcher in a separate process.

    Args:
        vault_path: Path to the Obsidian vault
        watch_folder: Path to the folder being monitored
        watch_mode: Watch mode (events or polling)
    """
    logger = setup_logger("filesystem_watcher.process")

    try:
        watcher = FilesystemWatcher(vault_path=vault_path, watch_folder=watch_folder, watch_mode=watch_mode)
        logger.info("Starting filesystem watcher...")
        watcher.start()
    except KeyboardInterrupt:
        logger.info("Filesystem watcher interrupted")
    except Exception as e:
        logger.error(f"Error in filesystem watcher: {str(e)}")


def run_gmail_watcher(credentials_path=None, token_path=None, check_interval=None, important_only=None):
    """
    Function to run the Gmail watcher in a separate process.

    Args:
        credentials_path: Path to the credentials.json file
        token_path: Path to the token.json file
        check_interval: Interval between Gmail checks
        important_only: Whether to only process important emails
    """
    logger = setup_logger("gmail_watcher.process")

    try:
        watcher = GmailWatcher(
            credentials_path=credentials_path,
            token_path=token_path,
            check_interval=check_interval,
            important_only=important_only
        )
        logger.info("Starting Gmail watcher...")
        watcher.start()
    except KeyboardInterrupt:
        logger.info("Gmail watcher interrupted")
    except Exception as e:
        logger.error(f"Error in Gmail watcher: {str(e)}")


def run_whatsapp_watcher(host='0.0.0.0', port=8000):
    """
    Function to run the WhatsApp watcher (FastAPI server) in a separate process.

    Args:
        host: Host for the FastAPI server
        port: Port for the FastAPI server
    """
    logger = setup_logger("whatsapp_watcher.process")
    
    try:
        import uvicorn
        from watchers.whatsapp_watcher import app
        
        logger.info(f"Starting WhatsApp watcher server on {host}:{port}...")
        uvicorn.run(app, host=host, port=port, log_level="info")
    except KeyboardInterrupt:
        logger.info("WhatsApp watcher interrupted")
    except Exception as e:
        logger.error(f"Error in WhatsApp watcher: {str(e)}")


def signal_handler(sig, frame, processes):
    """Handle Ctrl+C gracefully by stopping all processes."""
    print("\n🛑 Received interrupt signal. Stopping all watchers...")

    for process in processes:
        if process.is_alive():
            process.terminate()

    for process in processes:
        process.join(timeout=5)  # Wait up to 5 seconds for processes to finish

    print("✅ All watchers stopped.")
    sys.exit(0)


def main():
    """Main function to run all watchers in parallel."""
    logger = setup_logger("all_watchers.main")

    print("[LAUNCH] Starting All Watchers for My AI Employee...")
    print("[FOLDER] Filesystem Watcher: Monitoring watch folder for new files")
    print("[EMAIL] Gmail Watcher: Checking for new important emails")
    print("[WHATSAPP] WhatsApp Watcher: Listening for incoming WhatsApp messages")
    print("[SYNC] All watchers will run simultaneously")
    print("")

    processes = []

    try:
        # Create and start the filesystem watcher process
        fs_process = multiprocessing.Process(
            target=run_filesystem_watcher,
            kwargs={
                'vault_path': os.getenv('VAULT_PATH'),
                'watch_folder': os.getenv('WATCH_FOLDER'),
                'watch_mode': os.getenv('WATCH_MODE', 'events')
            },
            daemon=False
        )
        fs_process.start()
        processes.append(fs_process)
        print("[FOLDER] Filesystem watcher process started")

        # Create and start the Gmail watcher process
        gmail_process = multiprocessing.Process(
            target=run_gmail_watcher,
            kwargs={
                'credentials_path': os.getenv('GMAIL_CREDENTIALS_PATH'),
                'token_path': os.getenv('GMAIL_TOKEN_PATH'),
                'check_interval': int(os.getenv('GMAIL_CHECK_INTERVAL', '120')),
                'important_only': os.getenv('GMAIL_IMPORTANT_ONLY', 'true').lower() == 'true'
            },
            daemon=False
        )
        gmail_process.start()
        processes.append(gmail_process)
        print("[EMAIL] Gmail watcher process started")

        # Create and start the WhatsApp watcher process
        whatsapp_process = multiprocessing.Process(
            target=run_whatsapp_watcher,
            kwargs={
                'host': os.getenv('WHATSAPP_HOST', '0.0.0.0'),
                'port': int(os.getenv('WHATSAPP_PORT', '8000'))
            },
            daemon=False
        )
        whatsapp_process.start()
        processes.append(whatsapp_process)
        print("[WHATSAPP] WhatsApp watcher process started")

        print(f"[SUCCESS] All watchers are now running in parallel!")
        print(f"[REFRESH] Filesystem watcher monitoring: {os.getenv('WATCH_FOLDER', './watch_folder')}")
        print(f"[REFRESH] Gmail watcher checking every {os.getenv('GMAIL_CHECK_INTERVAL', '120')} seconds")
        print(f"[REFRESH] WhatsApp watcher listening on {os.getenv('WHATSAPP_HOST', '0.0.0.0')}:{os.getenv('WHATSAPP_PORT', '8000')}")
        print("")
        print("[INFO] Press Ctrl+C to stop all watchers")
        print("")

        # Set up signal handler for graceful shutdown
        original_sigint = signal.signal(signal.SIGINT, lambda sig, frame: signal_handler(sig, frame, processes))

        # Wait for processes to complete (they run indefinitely)
        for process in processes:
            process.join()

    except KeyboardInterrupt:
        print("\n🛑 Main process interrupted.")
        signal_handler(None, None, processes)
    except Exception as e:
        logger.error(f"Error running watchers: {str(e)}")
        print(f"[ERROR] Error running watchers: {str(e)}")

        # Clean up processes if there's an error
        for process in processes:
            if process.is_alive():
                process.terminate()
                process.join(timeout=2)
        sys.exit(1)


if __name__ == "__main__":
    main()