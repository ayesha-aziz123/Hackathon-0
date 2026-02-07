"""
Orchestrator base class that watches the /Approved/ folder and executes approved actions
"""
import asyncio
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Callable, Optional, List
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import python_frontmatter
import json
from mcp_servers.common.sanitizer import sanitize_log_message
from mcp_servers.common.retry import API_RETRY_HANDLER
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
            'email': 'http://localhost:8000/send_email',
            'linkedin_post': 'http://localhost:8001/publish_post',
            'whatsapp_message': 'http://localhost:8002/send_whatsapp_message',
            'payment_automation': 'http://localhost:8002/automate_payment',
            'form_filling': 'http://localhost:8002/fill_form'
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
            post = python_frontmatter.read(file_path)
            frontmatter = post.metadata
            content = post.content

            self.logger.info(f"Processing approved file: {file_path.name}")

            # Determine the action type and execute accordingly
            action_type = frontmatter.get('action_type', 'unknown')

            if action_type == 'email':
                success, result = self.execute_email_action(frontmatter, content)
            elif action_type == 'linkedin_post':
                success, result = self.execute_linkedin_action(frontmatter, content)
            elif action_type in ['whatsapp_message', 'payment_automation', 'form_filling']:
                success, result = self.execute_browser_action(action_type, frontmatter, content)
            else:
                self.logger.warning(f"Unknown action type: {action_type}")
                success = False
                result = f"Unknown action type: {action_type}"

            # Move file to appropriate folder based on result
            if success:
                # Create execution record
                execution_record = {
                    'action_item_id': frontmatter.get('id'),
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
                    'action_item_id': frontmatter.get('id'),
                    'executed_at': datetime.now().isoformat(),
                    'executor': 'SilverTierOrchestrator',
                    'result': 'failure',
                    'error_message': str(result)
                }

                # Check if this failure should go to dead letter queue
                retry_count = frontmatter.get('retry_count', 0) + 1
                if self.dead_letter_queue.should_move_to_dead_letter(retry_count):
                    # Move to dead letter queue
                    self.dead_letter_queue.move_to_dead_letter(file_path, str(result), retry_count)
                    self.logger.warning(f"Action moved to dead letter queue after {retry_count} failed attempts: {file_path.name}")
                else:
                    # Move to Failed folder with updated retry count
                    failed_path = self.failed_folder / file_path.name
                    self._move_file_with_execution_record(file_path, failed_path, execution_record)
                    self.logger.error(f"Failed to execute action: {file_path.name}, Error: {result}")

            # Log the action in audit log
            self._log_audit_event(frontmatter, success, result)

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

    def execute_email_action(self, frontmatter: Dict[str, Any], content: str) -> tuple[bool, Any]:
        """
        Execute an email action via the email MCP server

        Args:
            frontmatter: Frontmatter from the action item
            content: Content from the action item

        Returns:
            Tuple of (success: bool, result: Any)
        """
        import requests

        # Prepare the request data
        email_data = {
            'to': frontmatter.get('email_recipient', ''),
            'subject': frontmatter.get('email_subject', frontmatter.get('title', '')),
            'body': content,
            'dry_run': frontmatter.get('dry_run', False)
        }

        # Add CC and BCC if present
        if 'email_cc' in frontmatter:
            email_data['cc'] = frontmatter['email_cc']
        if 'email_bcc' in frontmatter:
            email_data['bcc'] = frontmatter['email_bcc']

        try:
            # Call the email MCP server
            response = API_RETRY_HANDLER.execute_with_retry(
                requests.post,
                self.mcp_endpoints['email'],
                json=email_data,
                headers={'Content-Type': 'application/json'}
            )

            if response[0]:  # Success
                result = response[1].json()
                return result.get('success', False), result
            else:
                return False, response[2]  # Return the exception

        except Exception as e:
            return False, str(e)

    def execute_linkedin_action(self, frontmatter: Dict[str, Any], content: str) -> tuple[bool, Any]:
        """
        Execute a LinkedIn action via the LinkedIn MCP server

        Args:
            frontmatter: Frontmatter from the action item
            content: Content from the action item

        Returns:
            Tuple of (success: bool, result: Any)
        """
        import requests

        # Prepare the request data
        post_data = {
            'text': content,
            'visibility': frontmatter.get('linkedin_visibility', 'PUBLIC'),
            'dry_run': frontmatter.get('dry_run', False)
        }

        # Add hashtags if present
        if 'linkedin_hashtags' in frontmatter:
            post_data['hashtags'] = frontmatter['linkedin_hashtags']

        try:
            # Call the LinkedIn MCP server
            response = API_RETRY_HANDLER.execute_with_retry(
                requests.post,
                self.mcp_endpoints['linkedin_post'],
                json=post_data,
                headers={'Content-Type': 'application/json'}
            )

            if response[0]:  # Success
                result = response[1].json()
                return result.get('success', False), result
            else:
                return False, response[2]  # Return the exception

        except Exception as e:
            return False, str(e)

    def execute_browser_action(self, action_type: str, frontmatter: Dict[str, Any], content: str) -> tuple[bool, Any]:
        """
        Execute a browser-based action (WhatsApp, payment, form) via the browser MCP server

        Args:
            action_type: Type of browser action
            frontmatter: Frontmatter from the action item
            content: Content from the action item

        Returns:
            Tuple of (success: bool, result: Any)
        """
        import requests

        # Prepare the request data based on action type
        if action_type == 'whatsapp_message':
            action_data = {
                'recipient': frontmatter.get('whatsapp_recipient', ''),
                'message': content,
                'dry_run': frontmatter.get('dry_run', False)
            }
            endpoint = self.mcp_endpoints['whatsapp_message']
        elif action_type == 'payment_automation':
            action_data = {
                'url': frontmatter.get('payment_url', ''),
                'payment_data': frontmatter.get('payment_data', {}),
                'dry_run': frontmatter.get('dry_run', False)
            }
            endpoint = self.mcp_endpoints['payment_automation']
        elif action_type == 'form_filling':
            action_data = {
                'url': frontmatter.get('form_url', ''),
                'form_data': frontmatter.get('form_data', {}),
                'dry_run': frontmatter.get('dry_run', False)
            }
            endpoint = self.mcp_endpoints['form_filling']
        else:
            return False, f"Unknown browser action type: {action_type}"

        try:
            # Call the browser MCP server
            response = API_RETRY_HANDLER.execute_with_retry(
                requests.post,
                endpoint,
                json=action_data,
                headers={'Content-Type': 'application/json'}
            )

            if response[0]:  # Success
                result = response[1].json()
                return result.get('success', False), result
            else:
                return False, response[2]  # Return the exception

        except Exception as e:
            return False, str(e)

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
            post = python_frontmatter.read(source_path)

            # Add execution record to frontmatter
            post.metadata['execution_record'] = execution_record

            # Write to destination
            python_frontmatter.write(post, dest_path)

            # Remove the source file
            source_path.unlink()

        except Exception as e:
            self.logger.error(f"Error moving file with execution record: {e}")
            # Fallback: just move the file without execution record
            if source_path.exists():
                source_path.rename(dest_path)

    def _log_audit_event(self, frontmatter: Dict[str, Any], success: bool, result: Any):
        """
        Log an audit event to the JSONL log file

        Args:
            frontmatter: Frontmatter from the action item
            success: Whether the action was successful
            result: Result of the action
        """
        try:
            # Create audit log entry
            audit_entry = {
                'timestamp': datetime.now().isoformat(),
                'action_type': frontmatter.get('action_type', 'unknown'),
                'actor': 'SilverTierOrchestrator',
                'target': frontmatter.get('email_recipient', frontmatter.get('linkedin_target', 'unknown')),
                'approval_status': 'approved',
                'approver_name': frontmatter.get('approved_by', 'system'),
                'execution_result': 'success' if success else 'failure',
                'result_details': sanitize_log_message(result),
                'action_item_id': frontmatter.get('id')
            }

            # Write to today's log file in JSONL format
            today = datetime.now().strftime('%Y-%m-%d')
            log_file = self.logs_folder / f"{today}.json"

            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(audit_entry) + '\n')

        except Exception as e:
            self.logger.error(f"Error writing audit log: {e}")