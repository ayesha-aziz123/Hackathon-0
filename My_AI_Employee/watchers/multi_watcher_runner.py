"""
Multi Watcher Runner - Skill to run both gmail_watcher and whatsapp_watcher simultaneously.

This script runs both watchers in separate processes with health monitoring and graceful shutdown.
"""
import sys
import os
import signal
import time
import multiprocessing
from threading import Thread
import subprocess
import logging
from pathlib import Path

# Add the project root to the path so imports work correctly
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from watchers.gmail_watcher import GmailWatcher
from utils.logger import setup_logger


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
        print("[EMAIL] Gmail watcher started")
        watcher.start()
    except KeyboardInterrupt:
        logger.info("Gmail watcher interrupted")
        print("[EMAIL] Gmail watcher stopped")
    except Exception as e:
        logger.error(f"Error in Gmail watcher: {str(e)}")
        print(f"[EMAIL] Error in Gmail watcher: {str(e)}")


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
        print(f"[WHATSAPP] WhatsApp watcher started on {host}:{port}")
        uvicorn.run(app, host=host, port=port, log_level="info")
    except KeyboardInterrupt:
        logger.info("WhatsApp watcher interrupted")
        print("[WHATSAPP] WhatsApp watcher stopped")
    except Exception as e:
        logger.error(f"Error in WhatsApp watcher: {str(e)}")
        print(f"[WHATSAPP] Error in WhatsApp watcher: {str(e)}")


def health_monitor(processes, logger):
    """
    Monitor the health of running processes and restart if needed.

    Args:
        processes: List of process objects to monitor
        logger: Logger instance for health monitoring
    """
    while True:
        time.sleep(10)  # Check every 10 seconds
        
        for i, (process, name) in enumerate(processes):
            if not process.is_alive():
                logger.warning(f"{name} process died. Restarting...")
                print(f"[HEALTH] {name} process died. Restarting...")
                
                # Restart the process based on its type
                if name == "Gmail Watcher":
                    new_process = multiprocessing.Process(
                        target=run_gmail_watcher,
                        kwargs={
                            'credentials_path': os.getenv('GMAIL_CREDENTIALS_PATH'),
                            'token_path': os.getenv('GMAIL_TOKEN_PATH'),
                            'check_interval': int(os.getenv('GMAIL_WATCHER_INTERVAL', '120')),
                            'important_only': os.getenv('GMAIL_IMPORTANT_ONLY', 'true').lower() == 'true'
                        },
                        daemon=False
                    )
                elif name == "WhatsApp Watcher":
                    new_process = multiprocessing.Process(
                        target=run_whatsapp_watcher,
                        kwargs={
                            'host': os.getenv('WHATSAPP_HOST', '0.0.0.0'),
                            'port': int(os.getenv('WHATSAPP_PORT', '8000'))
                        },
                        daemon=False
                    )
                
                new_process.start()
                processes[i] = (new_process, name)
                logger.info(f"{name} process restarted")
                print(f"[HEALTH] {name} process restarted")


def signal_handler(sig, frame, processes):
    """Handle Ctrl+C gracefully by stopping all processes."""
    print("\n🛑 Received interrupt signal. Stopping all watchers...")

    for process, name in processes:
        if process.is_alive():
            print(f"[SHUTDOWN] Terminating {name}...")
            process.terminate()

    for process, name in processes:
        process.join(timeout=5)  # Wait up to 5 seconds for processes to finish
        if process.is_alive():
            print(f"[SHUTDOWN] Force killing {name}...")
            process.kill()

    print("✅ All watchers stopped.")
    sys.exit(0)


def main():
    """Main function to run both watchers in parallel with health monitoring."""
    logger = setup_logger("multi_watcher.main")

    print("=" * 60)
    print("🤖 MULTI WATCHER RUNNER")
    print("=" * 60)
    print("[LAUNCH] Starting Gmail and WhatsApp Watchers...")
    print("[EMAIL] Gmail Watcher: Checking for new important emails")
    print("[WHATSAPP] WhatsApp Watcher: Listening for incoming WhatsApp messages")
    print("[SYNC] Both watchers will run simultaneously with health monitoring")
    print("=" * 60)

    processes = []

    try:
        # Create and start the Gmail watcher process
        gmail_process = multiprocessing.Process(
            target=run_gmail_watcher,
            kwargs={
                'credentials_path': os.getenv('GMAIL_CREDENTIALS_PATH'),
                'token_path': os.getenv('GMAIL_TOKEN_PATH'),
                'check_interval': int(os.getenv('GMAIL_WATCHER_INTERVAL', '120')),
                'important_only': os.getenv('GMAIL_IMPORTANT_ONLY', 'true').lower() == 'true'
            },
            daemon=False
        )
        gmail_process.start()
        processes.append((gmail_process, "Gmail Watcher"))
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
        processes.append((whatsapp_process, "WhatsApp Watcher"))
        print("[WHATSAPP] WhatsApp watcher process started")

        # Start health monitoring in a separate thread
        health_thread = Thread(target=health_monitor, args=(processes, logger), daemon=True)
        health_thread.start()
        print("[HEALTH] Health monitoring started")

        print("")
        print(f"[SUCCESS] Both watchers are now running in parallel!")
        print(f"[REFRESH] Gmail watcher checking every {os.getenv('GMAIL_WATCHER_INTERVAL', '120')} seconds")
        print(f"[REFRESH] WhatsApp watcher listening on {os.getenv('WHATSAPP_HOST', '0.0.0.0')}:{os.getenv('WHATSAPP_PORT', '8000')}")
        print("")
        print("[INFO] Press Ctrl+C to stop all watchers")
        print("=" * 60)

        # Set up signal handler for graceful shutdown
        signal.signal(signal.SIGINT, lambda sig, frame: signal_handler(sig, frame, processes))

        # Wait for processes to complete (they run indefinitely)
        for process, name in processes:
            process.join()

    except KeyboardInterrupt:
        print("\n🛑 Main process interrupted.")
        signal_handler(None, None, processes)
    except Exception as e:
        logger.error(f"Error running watchers: {str(e)}")
        print(f"[ERROR] Error running watchers: {str(e)}")

        # Clean up processes if there's an error
        for process, name in processes:
            if process.is_alive():
                process.terminate()
                process.join(timeout=2)
        sys.exit(1)


if __name__ == "__main__":
    main()