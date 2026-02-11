"""
Gmail watcher implementation for My AI Employee.
Monitors Gmail account for new important emails and creates action items in the vault.
"""

import os
import pickle
import time
import json
import base64
import re
from datetime import datetime
from pathlib import Path
import frontmatter
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from config import config
from watchers.common.duplicate_detector import create_vault_based_duplicate_detector
from watchers.base_watcher import BaseWatcher


class GmailWatcher(BaseWatcher):
    """
    Gmail watcher that monitors a Gmail account for new important emails and creates action items.
    """

    def __init__(self, credentials_path: str = None, token_path: str = None, check_interval: int = 60, 
                 important_only: bool = False, known_contacts: list = None):
        """
        Initialize the Gmail watcher.

        Args:
            credentials_path: Path to the credentials.json file
            token_path: Path to the token.json file for storing user credentials
            check_interval: Interval in seconds between Gmail checks (default: 280 seconds = 4 minutes and 40 seconds)
            important_only: Whether to only process important emails (default: True)
            known_contacts: List of email addresses considered important regardless of labels
        """
        super().__init__("gmail")

        # Set up configuration
        self.credentials_path = credentials_path or os.getenv('GMAIL_CREDENTIALS_PATH', 'credentials.json')
        self.token_path = token_path or os.getenv('GMAIL_TOKEN_PATH', 'token.json')
        self.check_interval = check_interval or int(os.getenv('GMAIL_CHECK_INTERVAL', '280'))
        self.important_only = important_only if important_only is not None else os.getenv('GMAIL_IMPORTANT_ONLY', 'true').lower() == 'true'
        self.known_contacts = known_contacts or json.loads(os.getenv('KNOWN_CONTACTS', '[]'))

        # Initialize Gmail service
        self.service = None
        self.duplicate_detector = create_vault_based_duplicate_detector(Path(config.VAULT_PATH))

        # Track processed email IDs to avoid duplicates
        self.processed_emails = set()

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
            try:
                creds = Credentials.from_authorized_user_file(self.token_path, ['https://www.googleapis.com/auth/gmail.readonly'])
            except Exception as e:
                self.logger.warning(f"Could not load existing token: {e}")
                creds = None

        # If there are no (valid) credentials available, let the user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    self.logger.info("Refreshing expired credentials...")
                    creds.refresh(Request())
                    # Save the refreshed credentials
                    with open(self.token_path, 'w') as token:
                        token.write(creds.to_json())
                except Exception as e:
                    self.logger.warning(f"Failed to refresh credentials: {e}")
                    # If refresh fails, remove the invalid token and start fresh
                    if os.path.exists(self.token_path):
                        os.remove(self.token_path)
                    creds = None

            if not creds:
                # Try to get credentials from the file
                if os.path.exists(self.credentials_path):
                    try:
                        from google.oauth2.service_account import Credentials as ServiceCredentials
                        
                        # Try to load service account credentials
                        service_creds = ServiceCredentials.from_service_account_file(
                            self.credentials_path,
                            scopes=['https://www.googleapis.com/auth/gmail.readonly']
                        )
                        
                        # Use service account credentials
                        service_creds.refresh(Request())
                        creds = service_creds
                    except Exception as e:
                        self.logger.warning(f"Service account credentials failed: {e}")
                        
                        # Try to use application default credentials
                        try:
                            import google.auth
                            creds, project = google.auth.default(scopes=['https://www.googleapis.com/auth/gmail.readonly'])
                        except Exception as e2:
                            self.logger.warning(f"Application default credentials failed: {e2}")
                            
                            # Run the OAuth flow for user credentials
                            if not os.path.exists(self.credentials_path):
                                raise FileNotFoundError(
                                    f"Credentials file not found at {self.credentials_path}. "
                                    f"Please ensure you have set up Gmail API credentials."
                                )

                            flow = InstalledAppFlow.from_client_secrets_file(
                                self.credentials_path, ['https://www.googleapis.com/auth/gmail.readonly']
                            )
                            creds = flow.run_local_server(port=0)

            # Save the credentials for the next run if they're user credentials
            if hasattr(creds, 'token'):
                with open(self.token_path, 'w') as token:
                    token.write(creds.to_json())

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

            headers = {header['name'].lower(): header['value'] for header in message['payload']['headers']}

            # Extract body content
            body = ""
            if 'parts' in message['payload']:
                for part in message['payload']['parts']:
                    if part['mimeType'] == 'text/plain':
                        body_data = part['body']['data']
                        # Decode base64 encoded body
                        body = base64.urlsafe_b64decode(body_data).decode('utf-8')
                        break
                    elif part['mimeType'] == 'text/html' and not body:
                        body_data = part['body']['data']
                        body = base64.urlsafe_b64decode(body_data).decode('utf-8')
            else:
                # For simple messages without parts
                if 'body' in message['payload'] and 'data' in message['payload']['body']:
                    body_data = message['payload']['body']['data']
                    body = base64.urlsafe_b64decode(body_data).decode('utf-8')

            return {
                'id': msg_id,
                'from': headers.get('from', 'Unknown'),
                'subject': headers.get('subject', 'No Subject'),
                'date': headers.get('date', ''),
                'snippet': message.get('snippet', ''),
                'body': body[:2000],  # Limit body length to prevent huge files
                'labels': message.get('labelIds', [])
            }
        except HttpError as e:
            self.logger.error(f"HTTP error getting email details for message {msg_id}: {str(e)}")
            if e.resp.status == 403:  # Quota exceeded
                self.logger.warning("Gmail API quota limit reached. Pausing for 60 seconds.")
                time.sleep(60)
            return {}
        except Exception as e:
            self.logger.error(f"Error getting email details for message {msg_id}: {str(e)}")
            return {}

    def _extract_email_address(self, from_field: str) -> str:
        """
        Extract email address from 'From' field which may contain name and email.
        
        Args:
            from_field: The 'From' header value (e.g., "John Doe <john@example.com>")
            
        Returns:
            The extracted email address
        """
        # Regular expression to extract email address
        email_pattern = r'<([^>]+)>|([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})'
        match = re.search(email_pattern, from_field)
        if match:
            # Return the first captured group (email in angle brackets) or the second (bare email)
            return match.group(1) or match.group(2)
        return from_field  # Return original if no match

    def _check_new_emails(self) -> list:
        """
        Check for new emails since last check.
        Looks for emails with "IMPORTANT" label OR from known contacts.

        Returns:
            List of email dictionaries
        """
        try:
            # Build query based on importance settings
            if self.important_only:
                # Look for important emails or emails from known contacts
                if self.known_contacts:
                    # Create an OR query for known contacts
                    contact_query_parts = [f"from:{contact}" for contact in self.known_contacts]
                    contact_query = " OR ".join(contact_query_parts)
                    query = f'(is:important OR ({contact_query})) is:unread'
                else:
                    query = 'is:important is:unread'
            else:
                # Check all unread emails
                query = 'is:unread'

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

                # Use duplicate detector to check if this email has been processed
                email_data_for_dup_check = {
                    'id': msg_id,
                    'from': '',  # Will be filled after getting details
                    'subject': '',  # Will be filled after getting details
                    'timestamp': datetime.now().isoformat()
                }

                if not self.duplicate_detector.check_and_record(email_data_for_dup_check):
                    self.logger.debug(f"Skipping duplicate email: {msg_id}")
                    continue

                # Get full email details
                email_details = self._get_email_details(msg_id)
                if email_details:
                    # Update the data for duplicate check with actual details
                    email_data_for_dup_check['from'] = email_details['from']
                    email_data_for_dup_check['subject'] = email_details['subject']
                    
                    # Re-check with actual details to ensure uniqueness
                    if not self.duplicate_detector.check_and_record(email_data_for_dup_check):
                        self.logger.debug(f"Skipping duplicate email (after detail fetch): {msg_id}")
                        continue
                    
                    new_emails.append(email_details)

            return new_emails
        except HttpError as e:
            self.logger.error(f"HTTP error checking for new emails: {str(e)}")
            if e.resp.status == 403:  # Quota exceeded
                self.logger.warning("Gmail API quota limit reached. Pausing for 60 seconds.")
                time.sleep(60)
            return []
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
            timestamp = int(datetime.now().timestamp())
            action_item_filename = f"EMAIL_{email_data['id']}_{timestamp}.md"
            action_item_path = os.path.join(config.VAULT_PATH, "Needs_Action", action_item_filename)

            # Determine priority based on labels and sender
            priority = 'low'  # default
            if 'IMPORTANT' in email_data.get('labels', []):
                priority = 'high'
            elif any(contact in self._extract_email_address(email_data['from']) for contact in self.known_contacts):
                priority = 'high'
            else:
                priority = 'medium'

            # Create the action item content with suggested actions checklist
            content = f"""## Email Content

{email_data['body']}

## Instructions

Based on the content of this email, please take the following actions:

- [ ] Read the email carefully
- [ ] Determine if a response is required
- [ ] Draft a response if needed
- [ ] Schedule time to address the matters raised
- [ ] Follow up as appropriate

## Email Metadata

- From: {email_data['from']}
- Subject: {email_data['subject']}
- Date: {email_data['date']}
- Labels: {', '.join(email_data.get('labels', []))}
"""

            # Create the action item with YAML frontmatter
            post = frontmatter.Post(content=content)

            # Add required frontmatter fields
            post.metadata = {
                'type': 'email',
                'from': email_data['from'],
                'subject': email_data['subject'],
                'received': datetime.now().isoformat(),
                'priority': priority,
                'status': 'pending',
                'email_id': email_data['id'],
                'source_id': f"GMAIL_{email_data['id']}",
                'labels': email_data.get('labels', []),
                'snippet': email_data.get('snippet', '')
            }

            # Write the action item to the vault
            content_with_frontmatter = frontmatter.dumps(post)
            with open(action_item_path, 'w', encoding='utf-8') as f:
                f.write(content_with_frontmatter)

            self.logger.info(f"Created action item for email: {email_data['subject']} at {action_item_path}")

        except Exception as e:
            self.logger.error(f"Error creating action item for email {email_data.get('id', 'unknown')}: {str(e)}")

    def start(self):
        """
        Start the Gmail watcher.
        Continuously checks for new emails at the specified interval (every 2 minutes by default).
        """
        try:
            # Authenticate with Gmail API
            self.authenticate()
            self.is_running = True
            self.logger.info(f"Started Gmail watcher (checking every {self.check_interval}s, important only: {self.important_only})")

            while self.is_running:
                try:
                    # Check for new emails
                    new_emails = self._check_new_emails()

                    # Create action items for new emails
                    for email_data in new_emails:
                        self._create_action_item(email_data)

                        # Log the event
                        self.log_event("email_processed", {
                            "email_id": email_data['id'],
                            "subject": email_data['subject'],
                            "action_item_created": True
                        })

                    if new_emails:
                        self.logger.info(f"Processed {len(new_emails)} new emails")
                    else:
                        self.logger.debug("No new emails to process")

                except HttpError as e:
                    self.logger.error(f"HTTP error during email check cycle: {str(e)}")
                    if e.resp.status == 403:  # Quota exceeded
                        self.logger.warning("Gmail API quota limit reached. Pausing for 5 minutes.")
                        time.sleep(300)  # Wait 5 minutes before continuing
                    elif e.resp.status == 401:  # Unauthorized
                        self.logger.warning("Authentication expired. Re-authenticating...")
                        self.authenticate()
                except Exception as e:
                    self.logger.error(f"Error during email check cycle: {str(e)}")
                    # Add a brief pause before continuing to avoid rapid error loops
                    time.sleep(10)

                # Wait for the specified interval before next check
                time.sleep(self.check_interval)

        except KeyboardInterrupt:
            self.logger.info("Gmail watcher interrupted by user")
            self.stop()
        except Exception as e:
            self.logger.error(f"Critical error in Gmail watcher: {str(e)}")
            self.stop()

    def stop(self):
        """Stop the Gmail watcher."""
        self.is_running = False
        self.logger.info("Stopped Gmail watcher")