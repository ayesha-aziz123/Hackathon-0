"""
Orchestrator that watches the /Approved/ folder and executes approved actions
"""
import asyncio
import time
import requests
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Callable, Optional, List
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import frontmatter
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from mcp_servers.common.sanitizer import sanitize_log_message
from dead_letter_queue import DeadLetterQueue
import logging


def get_logger(name):
    """Simple logger function"""
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    return logger


class ApprovedFolderHandler(FileSystemEventHandler):
    """
    Handler for watching the /Approved/ folder for new files
    """

    def __init__(self, callback: Callable[[Path], None]):
        super().__init__()
        self.callback = callback

    def on_created(self, event):
        if not event.is_directory and event.src_path.endswith('.md'):
            file_path = Path(event.src_path)
            self.callback(file_path)

    def on_modified(self, event):
        if not event.is_directory and event.src_path.endswith('.md'):
            file_path = Path(event.src_path)
            self.callback(file_path)


class Orchestrator:
    """
    Orchestrator that watches the /Approved/ folder and executes approved actions
    """

    def __init__(self, vault_path: Path, interval: float = 5.0):
        """
        Initialize the orchestrator

        Args:
            vault_path: Path to the vault directory
            interval: Polling interval in seconds (default 5 seconds)
        """
        self.vault_path = vault_path
        self.approved_folder = vault_path / "Approved"
        self.done_folder = vault_path / "Done"
        self.failed_folder = vault_path / "Failed"
        self.logs_folder = vault_path / "Logs"
        self.interval = interval
        self.running = False
        self.observer = Observer()
        self.logger = get_logger(__name__)

        # MCP server endpoints mapping
        self.mcp_endpoints = {
            'send_email': 'http://localhost:8000/send_email',
            'send_whatsapp_message': 'http://localhost:8002/send_whatsapp_message',
            'publish_post': 'http://localhost:8001/publish_post'
        }

        # Action type to endpoint mapping
        self.action_endpoint_mapping = {
            'email': 'send_email',
            'whatsapp_message': 'send_whatsapp_message',
            'linkedin_post': 'publish_post'
        }

        # Initialize dead letter queue
        self.dead_letter_queue = DeadLetterQueue(vault_path)

        # Ensure directories exist
        self.approved_folder.mkdir(parents=True, exist_ok=True)
        self.done_folder.mkdir(parents=True, exist_ok=True)
        self.failed_folder.mkdir(parents=True, exist_ok=True)
        self.logs_folder.mkdir(parents=True, exist_ok=True)

    def start_monitoring(self):
        """
        Start monitoring the /Approved/ folder
        """
        self.running = True

        # Set up file system watcher
        event_handler = ApprovedFolderHandler(self.process_approved_file)
        self.observer.schedule(event_handler, str(self.approved_folder), recursive=False)
        self.observer.start()

        self.logger.info(f"Orchestrator started, monitoring: {self.approved_folder}")

        try:
            while self.running:
                # Process any files that might have been missed
                self.process_existing_approved_files()

                # Sleep for the polling interval
                time.sleep(self.interval)
        except KeyboardInterrupt:
            self.stop()

    def stop(self):
        """
        Stop the orchestrator
        """
        self.running = False
        self.observer.stop()
        self.observer.join()
        self.logger.info("Orchestrator stopped")

    def process_existing_approved_files(self):
        """
        Process any existing files in the Approved folder
        """
        for file_path in self.approved_folder.glob("*.md"):
            self.process_approved_file(file_path)

    def process_approved_file(self, file_path: Path):
        """
        Process an approved action item file

        Args:
            file_path: Path to the approved action item file
        """
        try:
            # Read the action item
            post = frontmatter.load(file_path)
            metadata = post.metadata
            content = post.content

            self.logger.info(f"Processing approved file: {file_path.name}")

            # Determine the action type and execute accordingly
            action_type = metadata.get('action_type', 'unknown')

            # Map action type to endpoint
            if action_type in self.action_endpoint_mapping:
                endpoint_name = self.action_endpoint_mapping[action_type]
                # Call the appropriate MCP server with retry logic
                success, result = self.call_mcp_server_with_retry(endpoint_name, metadata, content)
            else:
                self.logger.warning(f"Unknown action type: {action_type}")
                success = False
                result = f"Unknown action type: {action_type}"

            # Move file to appropriate folder based on result
            if success:
                # Create execution record
                execution_record = {
                    'action_item_id': metadata.get('id'),
                    'executed_at': datetime.now().isoformat(),
                    'executor': 'SilverTierOrchestrator',
                    'result': 'success',
                    'confirmation_details': result
                }

                # Move to Done folder
                done_path = self.done_folder / file_path.name
                self._move_file_with_execution_record(file_path, done_path, execution_record)

                self.logger.info(f"Successfully executed action: {file_path.name}")
            else:
                # Create execution record with error
                execution_record = {
                    'action_item_id': metadata.get('id'),
                    'executed_at': datetime.now().isoformat(),
                    'executor': 'SilverTierOrchestrator',
                    'result': 'failure',
                    'error_message': str(result)
                }

                # Check if this failure should go to dead letter queue
                retry_count = metadata.get('retry_count', 0) + 1
                if retry_count >= 3:  # After 3 failed attempts
                    # Move to dead letter queue
                    self.dead_letter_queue.move_to_dead_letter(file_path, str(result), retry_count)
                    self.logger.warning(f"Action moved to dead letter queue after {retry_count} failed attempts: {file_path.name}")
                else:
                    # Update retry count in metadata and move to Failed folder
                    post.metadata['retry_count'] = retry_count
                    # Write back to file with updated retry count
                    frontmatter.dump(post, file_path)
                    
                    # Move to Failed folder with updated retry count
                    failed_path = self.failed_folder / file_path.name
                    self._move_file_with_execution_record(file_path, failed_path, execution_record)
                    self.logger.error(f"Failed to execute action: {file_path.name}, Error: {result}")

            # Log the action in audit log
            self._log_audit_event(metadata, success, result)

        except Exception as e:
            self.logger.error(f"Error processing approved file {file_path}: {str(e)}")

            # Move to Failed folder with error info
            execution_record = {
                'action_item_id': None,
                'executed_at': datetime.now().isoformat(),
                'executor': 'SilverTierOrchestrator',
                'result': 'failure',
                'error_message': str(e)
            }

            failed_path = self.failed_folder / file_path.name
            self._move_file_with_execution_record(file_path, failed_path, execution_record)

    def call_mcp_server_with_retry(self, endpoint_name: str, frontmatter: Dict[str, Any], content: str) -> tuple[bool, Any]:
        """
        Call the appropriate MCP server with retry logic (immediate, 25s, 2h)

        Args:
            endpoint_name: Name of the endpoint to call
            frontmatter: Frontmatter from the action item
            content: Content from the action item

        Returns:
            Tuple of (success: bool, result: Any)
        """
        if endpoint_name not in self.mcp_endpoints:
            return False, f"Unknown endpoint: {endpoint_name}"

        endpoint_url = self.mcp_endpoints[endpoint_name]
        max_retries = 3
        retry_delays = [0, 25, 2 * 3600]  # Immediate, 25 seconds, 2 hours

        for attempt in range(max_retries):
            try:
                self.logger.info(f"Attempt {attempt + 1}/{max_retries} for {endpoint_name}")

                # Prepare the request data based on the endpoint
                request_data = self._prepare_request_data(endpoint_name, frontmatter, content)

                # Make the HTTP request to the MCP server
                response = requests.post(
                    endpoint_url,
                    json=request_data,
                    headers={'Content-Type': 'application/json'},
                    timeout=30  # 30 second timeout
                )

                if response.status_code == 200:
                    result = response.json()
                    if result.get('success', False):
                        self.logger.info(f"Successfully executed {endpoint_name} on attempt {attempt + 1}")
                        return True, result
                    else:
                        error_msg = result.get('error_message', 'Unknown error from MCP server')
                        self.logger.error(f"MCP server returned failure on attempt {attempt + 1}: {error_msg}")
                        if attempt < max_retries - 1:
                            delay = retry_delays[attempt + 1]
                            self.logger.info(f"Retrying in {delay} seconds...")
                            time.sleep(delay)
                        else:
                            return False, error_msg
                else:
                    error_msg = f"HTTP {response.status_code}: {response.text}"
                    self.logger.error(f"HTTP error on attempt {attempt + 1}: {error_msg}")
                    if attempt < max_retries - 1:
                        delay = retry_delays[attempt + 1]
                        self.logger.info(f"Retrying in {delay} seconds...")
                        time.sleep(delay)
                    else:
                        return False, error_msg

            except requests.exceptions.Timeout:
                error_msg = f"Request timeout on attempt {attempt + 1}"
                self.logger.error(error_msg)
                if attempt < max_retries - 1:
                    delay = retry_delays[attempt + 1]
                    self.logger.info(f"Retrying in {delay} seconds...")
                    time.sleep(delay)
                else:
                    return False, error_msg
            except requests.exceptions.ConnectionError:
                error_msg = f"Connection error on attempt {attempt + 1}"
                self.logger.error(error_msg)
                if attempt < max_retries - 1:
                    delay = retry_delays[attempt + 1]
                    self.logger.info(f"Retrying in {delay} seconds...")
                    time.sleep(delay)
                else:
                    return False, error_msg
            except Exception as e:
                error_msg = f"Unexpected error on attempt {attempt + 1}: {str(e)}"
                self.logger.error(error_msg)
                if attempt < max_retries - 1:
                    delay = retry_delays[attempt + 1]
                    self.logger.info(f"Retrying in {delay} seconds...")
                    time.sleep(delay)
                else:
                    return False, error_msg

        return False, f"Failed after {max_retries} attempts"

    def _prepare_request_data(self, endpoint_name: str, frontmatter: Dict[str, Any], content: str) -> Dict[str, Any]:
        """
        Prepare request data based on the endpoint and action type

        Args:
            endpoint_name: Name of the endpoint to call
            frontmatter: Frontmatter from the action item
            content: Content from the action item

        Returns:
            Dictionary with request data
        """
        if endpoint_name == 'send_email':
            # Prepare email request data
            request_data = {
                'to': frontmatter.get('email_recipient', frontmatter.get('to', '')),
                'subject': frontmatter.get('email_subject', frontmatter.get('subject', frontmatter.get('title', ''))),
                'body': content,
                'dry_run': frontmatter.get('dry_run', False)
            }

            # Add optional fields if present
            if 'email_cc' in frontmatter:
                request_data['cc'] = frontmatter['email_cc']
            if 'email_bcc' in frontmatter:
                request_data['bcc'] = frontmatter['email_bcc']
            if 'attachments' in frontmatter:
                request_data['attachments'] = frontmatter['attachments']

            return request_data

        elif endpoint_name == 'send_whatsapp_message':
            # Prepare WhatsApp request data
            request_data = {
                'recipient': frontmatter.get('whatsapp_recipient', frontmatter.get('recipient', '')),
                'message': content,
                'dry_run': frontmatter.get('dry_run', False)
            }

            return request_data

        elif endpoint_name == 'publish_post':
            # Prepare LinkedIn post request data
            request_data = {
                'text': content,
                'visibility': frontmatter.get('linkedin_visibility', frontmatter.get('visibility', 'PUBLIC')),
                'dry_run': frontmatter.get('dry_run', False)
            }

            # Add optional fields if present
            if 'hashtags' in frontmatter:
                request_data['hashtags'] = frontmatter['hashtags']
            if 'image_urls' in frontmatter:
                request_data['image_urls'] = frontmatter['image_urls']

            return request_data

        else:
            # Unknown endpoint, return empty data
            return {}

    def _move_file_with_execution_record(self, source_path: Path, dest_path: Path, execution_record: Dict[str, Any]):
        """
        Move a file to destination and add execution record to frontmatter

        Args:
            source_path: Source file path
            dest_path: Destination file path
            execution_record: Execution record to add to frontmatter
        """
        try:
            # Read the original file
            post = frontmatter.load(source_path)

            # Add execution record to frontmatter
            post.metadata['execution_record'] = execution_record

            # Write to destination
            frontmatter.dump(post, dest_path)

            # Remove the source file
            source_path.unlink()

        except Exception as e:
            self.logger.error(f"Error moving file with execution record: {e}")
            # Fallback: just move the file without execution record
            if source_path.exists():
                source_path.rename(dest_path)

    def _log_audit_event(self, metadata: Dict[str, Any], success: bool, result: Any):
        """
        Log an audit event to the JSONL log file

        Args:
            metadata: Metadata from the action item
            success: Whether the action was successful
            result: Result of the action
        """
        try:
            # Create audit log entry
            audit_entry = {
                'timestamp': datetime.now().isoformat(),
                'action_type': metadata.get('action_type', 'unknown'),
                'actor': 'SilverTierOrchestrator',
                'target': metadata.get('email_recipient', metadata.get('linkedin_target', metadata.get('recipient', 'unknown'))),
                'approval_status': 'approved',
                'approver_name': metadata.get('approved_by', 'system'),
                'execution_result': 'success' if success else 'failure',
                'sanitized_result': sanitize_log_message(result),
                'action_item_id': metadata.get('id'),
                'execution_details': {
                    'endpoint_called': self.action_endpoint_mapping.get(metadata.get('action_type', 'unknown'), 'unknown'),
                    'retry_count': metadata.get('retry_count', 0)
                }
            }

            # Write to today's log file in JSONL format
            today = datetime.now().strftime('%Y-%m-%d')
            log_file = self.logs_folder / f"{today}.jsonl"  # Changed to .jsonl for JSON Lines format

            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(audit_entry) + '\n')

        except Exception as e:
            self.logger.error(f"Error writing audit log: {e}")


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python orchestrator.py <vault_path>")
        sys.exit(1)

    vault_path = Path(sys.argv[1])
    orchestrator = Orchestrator(vault_path)
    try:
        orchestrator.start_monitoring()
    except KeyboardInterrupt:
        print("\nShutting down orchestrator...")
        orchestrator.stop()