
BRONZE_MODE = True
"""
Gmail watcher implementation for My AI Employee.
Monitors Gmail account for new important emails and creates action items in the vault.
"""

import os
import pickle
import time
import json
from datetime import datetime
from pathlib import Path
import frontmatter
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from config import config
from utils.dedupe_state import DedupeTracker
from utils.logger import setup_logger
from watchers.base_watcher import BaseWatcher



class GmailWatcher(BaseWatcher):
    """
    Gmail watcher that monitors a Gmail account for new important emails and creates action items.
    """

    def __init__(self, credentials_path: str = None, token_path: str = None, check_interval: int = None, important_only: bool = None):
        """
        Initialize the Gmail watcher.

        Args:
            credentials_path: Path to the credentials.json file
            token_path: Path to the token.json file for storing user credentials
            check_interval: Interval in seconds between Gmail checks
            important_only: Whether to only process important emails
        """
        super().__init__("gmail")

        # Set up configuration
        self.credentials_path = credentials_path or os.getenv('GMAIL_CREDENTIALS_PATH', 'credentials.json')
        self.token_path = token_path or os.getenv('GMAIL_TOKEN_PATH', 'token.json')
        self.check_interval = check_interval or int(os.getenv('GMAIL_CHECK_INTERVAL', '120'))
        self.important_only = important_only or os.getenv('GMAIL_IMPORTANT_ONLY', 'true').lower() == 'true'

        # Initialize Gmail service
        self.service = None
        self.dedupe_tracker = DedupeTracker(config.DEDUPE_STATE_FILE)

        # Create vault directories if they don't exist
        self._setup_vault_structure()

    def _setup_vault_structure(self):
        """Create the required vault structure if it doesn't exist."""
        vault_dirs = [
            os.path.join(config.VAULT_PATH, "Inbox"),
            os.path.join(config.VAULT_PATH, "Needs_Action"),
            os.path.join(config.VAULT_PATH, "Done"),
            os.path.join(config.VAULT_PATH, "Plans")
        ]

        for vault_dir in vault_dirs:
            os.makedirs(vault_dir, exist_ok=True)
            self.logger.debug(f"Ensured directory exists: {vault_dir}")

        # Create initial Dashboard.md if it doesn't exist
        dashboard_path = os.path.join(config.VAULT_PATH, "Dashboard.md")
        if not os.path.exists(dashboard_path):
            with open(dashboard_path, 'w') as f:
                f.write("# AI Employee Dashboard\n\n")
                f.write("## Status\n- Last watcher run: Never\n- Pending items: 0\n- Processed today: 0\n\n")
                f.write("## Recent Activity\n- No activity recorded\n\n")
                f.write("## Warnings\n- No warnings\n")

        # Create initial Company_Handbook.md if it doesn't exist
        handbook_path = os.path.join(config.VAULT_PATH, "Company_Handbook.md")
        if not os.path.exists(handbook_path):
            with open(handbook_path, 'w') as f:
                f.write("# Company Handbook\n\n")
                f.write("## Watcher Settings\n- Gmail check interval: 2 minutes\n- Monitor important emails only: Yes\n\n")
                f.write("## Processing Rules\n- High priority: Emails from boss@example.com\n")
                f.write("- Medium priority: Project-related emails\n- Low priority: General notifications\n\n")
                f.write("## Priority Definitions\n- High: Requires response within 24 hours\n")
                f.write("- Medium: Should be addressed within a week\n- Low: Can be deferred indefinitely\n")

    def authenticate(self):
        """
        Authenticate with Gmail API using OAuth2.
        Handles the token refresh and initial authentication flow.
        """
        creds = None

        # Load existing token if it exists
        if os.path.exists(self.token_path):
            with open(self.token_path, 'rb') as token:
                creds = pickle.load(token)

        # If there are no (valid) credentials available, let the user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    self.logger.info("Refreshing expired credentials...")
                    creds.refresh(Request())
                except Exception as e:
                    self.logger.warning(f"Failed to refresh credentials: {e}")
                    # If refresh fails, remove the invalid token and start fresh
                    if os.path.exists(self.token_path):
                        os.remove(self.token_path)
                    creds = None

            if not creds:
                # Run the OAuth flow
                if not os.path.exists(self.credentials_path):
                    raise FileNotFoundError(
                        f"Credentials file not found at {self.credentials_path}. "
                        f"Please ensure you have set up Gmail API credentials."
                    )

                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_path, ['https://www.googleapis.com/auth/gmail.readonly']
                )
                creds = flow.run_local_server(port=0)

            # Save the credentials for the next run
            with open(self.token_path, 'wb') as token:
                pickle.dump(creds, token)

        # Build the Gmail service
        self.service = build('gmail', 'v1', credentials=creds)
        self.logger.info("Successfully authenticated with Gmail API")

    def _get_email_details(self, msg_id: str) -> dict:
        """
        Retrieve detailed information about a specific email.

        Args:
            msg_id: The ID of the email message

        Returns:
            Dictionary containing email details
        """
        try:
            message = self.service.users().messages().get(userId='me', id=msg_id, format='full').execute()

            headers = {header['name']: header['value'] for header in message['payload']['headers']}

            # Extract body content
            body = ""
            if 'parts' in message['payload']:
                for part in message['payload']['parts']:
                    if part['mimeType'] == 'text/plain':
                        import base64
                        body_data = part['body']['data']
                        # Decode base64 encoded body
                        body = base64.urlsafe_b64decode(body_data).decode('utf-8')
                        break
                    elif part['mimeType'] == 'text/html' and not body:
                        import base64
                        body_data = part['body']['data']
                        body = base64.urlsafe_b64decode(body_data).decode('utf-8')
            else:
                # For simple messages without parts
                if 'body' in message['payload'] and 'data' in message['payload']['body']:
                    import base64
                    body_data = message['payload']['body']['data']
                    body = base64.urlsafe_b64decode(body_data).decode('utf-8')

            return {
                'id': msg_id,
                'from': headers.get('From', 'Unknown'),
                'subject': headers.get('Subject', 'No Subject'),
                'date': headers.get('Date', ''),
                'snippet': message.get('snippet', ''),
                'body': body[:2000],  # Limit body length to prevent huge files
                'labels': message.get('labelIds', [])
            }
        except Exception as e:
            self.logger.error(f"Error getting email details for message {msg_id}: {str(e)}")
            return {}

    def _check_new_emails(self) -> list:
        """
        Check for new emails since last check.

        Returns:
            List of email dictionaries
        """
        try:
            # Query for unread emails, optionally filtered for important
            query = 'is:unread'
            if self.important_only:
                query += ' is:important'

            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=20  # Limit to avoid processing too many at once
            ).execute()

            messages = results.get('messages', [])
            new_emails = []

            for message in messages:
                msg_id = message['id']

                # Generate a stable ID for the email to prevent duplicates
                email_id = f"GMAIL_{msg_id}"

                if self.dedupe_tracker.is_processed(email_id):
                    self.logger.debug(f"Skipping duplicate email: {msg_id}")
                    continue

                # Mark as processed before creating action item to prevent race conditions
                self.dedupe_tracker.mark_processed(email_id)

                # Get full email details
                email_details = self._get_email_details(msg_id)
                if email_details:
                    new_emails.append(email_details)

            return new_emails
        except Exception as e:
            self.logger.error(f"Error checking for new emails: {str(e)}")
            return []

    def _create_action_item(self, email_data: dict):
        """
        Create an action item in the Needs_Action folder based on the email.

        Args:
            email_data: Dictionary containing email details
        """
        try:
            # Generate a unique filename for the action item
            subject_clean = "".join(c for c in email_data['subject'] if c.isalnum() or c in (' ', '-', '_')).rstrip()
            if not subject_clean:
                subject_clean = "email"
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            action_item_filename = f"email_{subject_clean}_{timestamp}.md"
            action_item_path = os.path.join(config.VAULT_PATH, "Needs_Action", action_item_filename)

            # Create the action item with YAML frontmatter
            post = frontmatter.Post(content=f"## Email Details\n\n"
                                          f"- From: {email_data['from']}\n"
                                          f"- Subject: {email_data['subject']}\n"
                                          f"- Date: {email_data['date']}\n\n"
                                          f"## Email Content\n\n{email_data['body']}\n\n"
                                          f"## Instructions\n\n"
                                          f"Process this email according to company handbook guidelines.")

            # Determine priority based on labels
            priority = 'high' if 'IMPORTANT' in email_data.get('labels', []) else 'medium'

            # Add required frontmatter fields
            post.metadata = {
                'type': 'email',
                'received': datetime.now().isoformat(),
                'status': 'pending',
                'priority': priority,
                'from': email_data['from'],
                'subject': email_data['subject'],
                'email_id': email_data['id'],
                'source_id': f"GMAIL_{email_data['id']}",
                'labels': email_data.get('labels', []),
                'snippet': email_data.get('snippet', '')
            }

            # Write the action item to the vault
            content = frontmatter.dumps(post)
            with open(action_item_path, 'w', encoding='utf-8') as f:
                f.write(content)

            self.logger.info(f"Created action item for email: {email_data['subject']}")

        except Exception as e:
            self.logger.error(f"Error creating action item for email {email_data.get('id', 'unknown')}: {str(e)}")

    # def start(self):
    #     """
    #     Start the Gmail watcher.
    #     Continuously checks for new emails at the specified interval.
    #     """
    #     try:
    #         # Authenticate with Gmail API
    #         self.authenticate()
    #         self.is_running = True
    #         self.logger.info(f"Started Gmail watcher (checking every {self.check_interval}s, important only: {self.important_only})")

    #         while self.is_running:
    #             try:
    #                 # Check for new emails
    #                 new_emails = self._check_new_emails()

    #                 # Create action items for new emails
    #                 for email_data in new_emails:
    #                     self._create_action_item(email_data)

    #                     # Log the event
    #                     self.log_event("email_processed", {
    #                         "email_id": email_data['id'],
    #                         "subject": email_data['subject'],
    #                         "action_item_created": True
    #                     })

    #                 if new_emails:
    #                     self.logger.info(f"Processed {len(new_emails)} new emails")
    #                 else:
    #                     self.logger.debug("No new emails to process")

    #             except Exception as e:
    #                 self.logger.error(f"Error during email check cycle: {str(e)}")

    #             # Wait for the specified interval before next check
    #             time.sleep(self.check_interval)

    #     except KeyboardInterrupt:
    #         self.logger.info("Gmail watcher interrupted by user")
    #         self.stop()
    #     except Exception as e:
    #         self.logger.error(f"Critical error in Gmail watcher: {str(e)}")
    #         self.stop()

    def start(self):
        """
        Start the Gmail watcher.
        In BRONZE_MODE, Gmail is fully mocked (no OAuth).
        """
        if BRONZE_MODE:
            self.logger.info("[BRONZE MODE] Gmail watcher running in mock mode")
            print("[BRONZE MODE] Gmail integration disabled (no OAuth, no API calls)")

            self.is_running = True
            while self.is_running:
                time.sleep(10)
            return

        # ===== REAL MODE (Silver / Gold) =====
        try:
            self.authenticate()
            self.is_running = True
            self.logger.info(
                f"Started Gmail watcher (checking every {self.check_interval}s)"
            )

            while self.is_running:
                new_emails = self._check_new_emails()

                for email_data in new_emails:
                    self._create_action_item(email_data)
                    self.log_event("email_processed", {
                        "email_id": email_data['id'],
                        "subject": email_data['subject']
                    })

                time.sleep(self.check_interval)

        except KeyboardInterrupt:
            self.stop()
        except Exception as e:
            self.logger.error(f"Gmail watcher error: {e}")
            self.stop()


    
    def stop(self):
        """Stop the Gmail watcher."""
        self.is_running = False
        self.logger.info("Stopped Gmail watcher")