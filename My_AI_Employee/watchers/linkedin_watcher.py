"""
LinkedIn watcher implementation for Silver Tier AI Employee.
Monitors LinkedIn for notifications, messages, and post engagement.
"""
import os
import time
import json
from datetime import datetime, timedelta
from pathlib import Path
import requests
from typing import Dict, Any, Optional

from ..utils.logger import setup_logger
from .base_watcher import BaseWatcher
from .common.action_item import create_action_item
from .common.duplicate_detector import get_global_duplicate_detector
from .common.auth import get_linkedin_oauth_manager


class LinkedInWatcher(BaseWatcher):
    """
    LinkedIn watcher that monitors LinkedIn for notifications, messages, and post engagement.
    Uses LinkedIn API for data retrieval.
    """

    def __init__(self, check_interval: int = 60):
        """
        Initialize the LinkedIn watcher.

        Args:
            check_interval: Interval in seconds between LinkedIn checks
        """
        super().__init__("linkedin")

        # Configuration
        self.check_interval = check_interval
        self.api_base_url = "https://api.linkedin.com/v2"

        # OAuth manager
        self.oauth_manager = get_linkedin_oauth_manager()

        # Track last check time to avoid duplicate processing
        self.last_check_time = None

    def _ensure_directories(self):
        """Ensure required directories exist in the vault."""
        vault_path = Path(self.config.VAULT_PATH)

        # Directories needed for Silver Tier
        dirs = [
            vault_path / "Needs_Action",
            vault_path / "Pending_Approval",
            vault_path / "Done",
            vault_path / "Failed"
        ]

        for directory in dirs:
            directory.mkdir(parents=True, exist_ok=True)
            self.logger.debug(f"Ensured directory exists: {directory}")

    def _get_headers(self) -> Dict[str, str]:
        """Get authorization headers for LinkedIn API requests."""
        access_token = self.oauth_manager.get_access_token('linkedin')

        if not access_token:
            # Try to get credentials from environment
            creds = self.oauth_manager.get_credentials_from_env()
            if creds:
                access_token = creds.get('access_token')

        if not access_token:
            raise Exception("No LinkedIn access token available")

        return {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json',
            'X-RestLi-Protocol-Version': '2.0.0'
        }

    def _check_notifications(self) -> list:
        """
        Check for new LinkedIn notifications.

        Returns:
            List of notification dictionaries
        """
        try:
            headers = self._get_headers()

            # Get notifications from LinkedIn API
            # This is a simplified example - real LinkedIn API has more complex requirements
            # and may require different endpoints based on notification type
            url = f"{self.api_base_url}/notifications"

            # Calculate time range for new notifications
            if self.last_check_time:
                since_time = int((self.last_check_time - timedelta(hours=1)).timestamp() * 1000)
            else:
                since_time = int((datetime.now() - timedelta(hours=1)).timestamp() * 1000)

            params = {
                'q': 'viewer',
                'created_since': since_time
            }

            response = requests.get(url, headers=headers, params=params)

            if response.status_code == 200:
                data = response.json()
                notifications = data.get('elements', [])

                # Filter for important notification types
                important_notifications = []
                for notification in notifications:
                    notification_type = notification.get('notificationType', '').upper()

                    # Process certain types of notifications
                    if notification_type in ['MESSAGE', 'ENDORSEMENT', 'CONNECTION']:
                        important_notifications.append(notification)

                return important_notifications
            else:
                self.logger.error(f"Error getting LinkedIn notifications: {response.status_code} - {response.text}")
                return []

        except Exception as e:
            self.logger.error(f"Error checking LinkedIn notifications: {e}")
            return []

    def _check_messages(self) -> list:
        """
        Check for new LinkedIn messages.

        Returns:
            List of message dictionaries
        """
        try:
            headers = self._get_headers()

            # Get conversations from LinkedIn API
            # Note: LinkedIn's messaging API is quite restrictive and may require special permissions
            url = f"{self.api_base_url}/conversations"

            params = {
                'q': 'participant',
                'start': 0,
                'count': 20  # Limit to last 20 conversations
            }

            response = requests.get(url, headers=headers, params=params)

            if response.status_code == 200:
                data = response.json()
                conversations = data.get('elements', [])

                new_messages = []

                for conversation in conversations:
                    conversation_id = conversation.get('entityUrn', '').split(':')[-1]
                    if conversation_id:
                        # Get messages in this conversation
                        messages_url = f"{self.api_base_url}/conversations/{conversation_id}/messages"

                        messages_response = requests.get(messages_url, headers=headers)

                        if messages_response.status_code == 200:
                            messages_data = messages_response.json()

                            for message in messages_data.get('elements', []):
                                # Check if message is new (after last check)
                                created_time = message.get('createdAt', 0) / 1000  # Convert from milliseconds

                                if not self.last_check_time or created_time > self.last_check_time.timestamp():
                                    new_messages.append({
                                        'conversation_id': conversation_id,
                                        'message': message.get('body', ''),
                                        'sender': message.get('from', {}).get('name', {}).get('formattedName', 'Unknown'),
                                        'timestamp': datetime.fromtimestamp(created_time).isoformat(),
                                        'subject': message.get('subject', 'LinkedIn Message')
                                    })

                return new_messages
            else:
                self.logger.error(f"Error getting LinkedIn conversations: {response.status_code} - {response.text}")
                return []

        except Exception as e:
            self.logger.error(f"Error checking LinkedIn messages: {e}")
            return []

    def _check_post_engagement(self) -> list:
        """
        Check for engagement on user's LinkedIn posts.

        Returns:
            List of engagement dictionaries
        """
        try:
            headers = self._get_headers()

            # Get creator stats for the user's posts
            # This is a simplified example - real API may differ
            url = f"{self.api_base_url}/creator-distributions/share-statistics"

            # For now, return an empty list as this requires complex API setup
            return []

        except Exception as e:
            self.logger.error(f"Error checking LinkedIn post engagement: {e}")
            return []

    def _check_post_schedule(self) -> list:
        """
        Check Company Handbook for scheduled LinkedIn posts based on business activities.

        Returns:
            List of post creation requests
        """
        try:
            # Read Company Handbook to find scheduled posts
            handbook_path = Path(self.config.VAULT_PATH) / "Company_Handbook.md"

            if not handbook_path.exists():
                self.logger.warning("Company Handbook not found, skipping scheduled posts")
                return []

            with open(handbook_path, 'r', encoding='utf-8') as f:
                handbook_content = f.read()

            # Look for LinkedIn post scheduling rules in the handbook
            import re
            scheduled_posts = []

            # Example: Look for patterns like "schedule LinkedIn post: [content] at [time]"
            schedule_pattern = r'schedule\s+LinkedIn\s+post:\s*(.+?)(?:\n|$)'
            matches = re.findall(schedule_pattern, handbook_content, re.IGNORECASE)

            for match in matches:
                post_content = match.strip()
                if post_content:
                    scheduled_posts.append({
                        'content': post_content,
                        'timestamp': datetime.now().isoformat(),
                        'type': 'scheduled_post'
                    })

            # Also check for business activity triggers that should generate posts
            activity_patterns = [
                r'when\s+(project|deal|milestone|achievement)\s+(?:is\s+)?(completed|finished|achieved|won)',
                r'(launch|announce|celebrate)\s+(.+?)\s+(?:on\s+)?LinkedIn'
            ]

            for pattern in activity_patterns:
                activity_matches = re.findall(pattern, handbook_content, re.IGNORECASE)
                for match in activity_matches:
                    if len(match) > 1:
                        activity_type = match[0] if match[0] else match[1]
                        description = match[1] if len(match) > 1 and match[1] else match[0]

                        post_content = f"We're excited to announce our recent {activity_type}: {description}! This milestone reflects our commitment to excellence."

                        scheduled_posts.append({
                            'content': post_content,
                            'timestamp': datetime.now().isoformat(),
                            'type': 'activity_triggered_post',
                            'trigger': f"{activity_type} {match[-1] if match[-1] else ''}".strip()
                        })

            return scheduled_posts

        except Exception as e:
            self.logger.error(f"Error checking LinkedIn post schedule: {e}")
            return []

    def _create_post_action_item(self, post_data: Dict[str, Any]):
        """
        Create an action item for a LinkedIn post to be created.

        Args:
            post_data: Dictionary containing post details
        """
        try:
            vault_path = Path(self.config.VAULT_PATH)

            # Create action item for LinkedIn post
            action_item = create_action_item(
                vault_path=vault_path,
                action_type='linkedin_post',
                source_id=f"LN_POST_{hash(post_data['content']) % 10000}",
                title=f"LinkedIn Post: {post_data['content'][:50]}...",
                content=f"**Post Content**: {post_data['content']}\n\n**Scheduled At**: {post_data['timestamp']}\n\n**Post Type**: {post_data.get('type', 'manual')}\n\n**Trigger**: {post_data.get('trigger', 'manual')}",
                priority='medium',
                requires_approval=True,  # All LinkedIn posts require approval
                folder="Needs_Action",
                linkedin_post_content=post_data['content'],
                linkedin_post_type=post_data.get('type', 'manual'),
                linkedin_scheduled_at=post_data['timestamp'],
                linkedin_trigger=post_data.get('trigger', 'manual')
            )

            if action_item:
                self.logger.info(f"Created action item for LinkedIn post")
            else:
                self.logger.error(f"Failed to create action item for LinkedIn post")

        except Exception as e:
            self.logger.error(f"Error creating action item for LinkedIn post: {e}")

    def _create_notification_action_item(self, notification_data: Dict[str, Any]):
        """
        Create an action item for a LinkedIn notification.

        Args:
            notification_data: Dictionary containing notification details
        """
        try:
            vault_path = Path(self.config.VAULT_PATH)

            # Determine priority based on notification type
            notification_type = notification_data.get('notificationType', '').upper()
            priority = 'high' if notification_type in ['MESSAGE', 'CONNECTION'] else 'medium'

            # Create action item
            action_item = create_action_item(
                vault_path=vault_path,
                action_type='linkedin_notification',
                source_id=f"LN_{notification_data.get('entityUrn', 'unknown')}",
                title=f"LinkedIn {notification_type}: {notification_data.get('summary', 'Notification')}",
                content=f"**Notification Type**: {notification_type}\n\n**Summary**: {notification_data.get('summary', 'No summary')}\n\n**Details**: {notification_data.get('text', 'No details')}",
                priority=priority,
                requires_approval=False,  # Notifications don't require approval, but responses might
                folder="Needs_Action",
                linkedin_notification_type=notification_type,
                linkedin_summary=notification_data.get('summary'),
                linkedin_timestamp=notification_data.get('created', datetime.now().isoformat())
            )

            if action_item:
                self.logger.info(f"Created action item for LinkedIn notification")
            else:
                self.logger.error(f"Failed to create action item for LinkedIn notification")

        except Exception as e:
            self.logger.error(f"Error creating action item for LinkedIn notification: {e}")

    def _create_message_action_item(self, message_data: Dict[str, Any]):
        """
        Create an action item for a LinkedIn message.

        Args:
            message_data: Dictionary containing message details
        """
        try:
            vault_path = Path(self.config.VAULT_PATH)

            # Determine if the message is important based on sender or content
            message_lower = message_data['message'].lower()
            urgent_keywords = ['urgent', 'asap', 'help', 'proposal', 'opportunity', 'meeting']
            is_important = any(keyword in message_lower for keyword in urgent_keywords)

            priority = 'high' if is_important else 'medium'

            # Create action item
            action_item = create_action_item(
                vault_path=vault_path,
                action_type='linkedin_message',
                source_id=f"LN_MSG_{hash(message_data['message']) % 10000}",
                title=f"LinkedIn Message from {message_data['sender']}",
                content=f"**From**: {message_data['sender']}\n\n**Message**: {message_data['message']}\n\n**Received**: {message_data['timestamp']}",
                priority=priority,
                requires_approval=True,  # LinkedIn message responses require approval
                folder="Needs_Action",
                linkedin_sender=message_data['sender'],
                linkedin_message=message_data['message'],
                linkedin_timestamp=message_data['timestamp'],
                is_important=is_important
            )

            if action_item:
                self.logger.info(f"Created action item for LinkedIn message from {message_data['sender']}")
            else:
                self.logger.error(f"Failed to create action item for LinkedIn message")

        except Exception as e:
            self.logger.error(f"Error creating action item for LinkedIn message: {e}")

    def start(self):
        """
        Start the LinkedIn watcher.
        Continuously checks for new LinkedIn notifications, messages, and post engagement at the specified interval.
        """
        try:
            # Ensure required directories exist
            self._ensure_directories()

            # Check if LinkedIn is properly configured
            if not self.oauth_manager.is_configured():
                self.logger.error("LinkedIn is not properly configured. Please check your credentials.")
                return

            self.is_running = True
            self.logger.info(f"Started LinkedIn watcher (checking every {self.check_interval}s)")

            while self.is_running:
                try:
                    # Update last check time
                    current_time = datetime.now()

                    # Check for new notifications
                    new_notifications = self._check_notifications()

                    # Check for new messages
                    new_messages = self._check_messages()

                    # Check for post engagement
                    new_engagements = self._check_post_engagement()

                    # Check for scheduled posts based on Company Handbook
                    scheduled_posts = self._check_post_schedule()

                    # Create action items for new notifications
                    for notification in new_notifications:
                        # Use duplicate detector to avoid processing the same notification twice
                        vault_path = Path(self.config.VAULT_PATH)
                        detector = get_global_duplicate_detector(vault_path)

                        notification_id = notification.get('entityUrn', 'unknown')
                        notification_data = {
                            'id': notification_id,
                            'type': notification.get('notificationType', 'UNKNOWN'),
                            'timestamp': notification.get('created', current_time.isoformat())
                        }

                        if detector.check_and_record(notification_data, max_age_minutes=10):
                            self._create_notification_action_item(notification)

                            # Log the event
                            self.log_event("linkedin_notification_received", {
                                "notification_id": notification_id,
                                "notification_type": notification.get('notificationType'),
                                "summary": notification.get('summary', '')[:50]
                            })

                    # Create action items for new messages
                    for message in new_messages:
                        # Use duplicate detector to avoid processing the same message twice
                        vault_path = Path(self.config.VAULT_PATH)
                        detector = get_global_duplicate_detector(vault_path)

                        message_data = {
                            'id': message['conversation_id'],
                            'sender': message['sender'],
                            'timestamp': message['timestamp']
                        }

                        if detector.check_and_record(message_data, max_age_minutes=10):
                            self._create_message_action_item(message)

                            # Log the event
                            self.log_event("linkedin_message_received", {
                                "sender": message['sender'],
                                "message_preview": message['message'][:50],
                                "conversation_id": message['conversation_id']
                            })

                    # Create action items for scheduled posts
                    for post_data in scheduled_posts:
                        # Use duplicate detector to avoid processing the same post request twice
                        vault_path = Path(self.config.VAULT_PATH)
                        detector = get_global_duplicate_detector(vault_path)

                        post_identifier = f"scheduled_{hash(post_data['content'])}"
                        post_check_data = {
                            'id': post_identifier,
                            'content': post_data['content'],
                            'timestamp': post_data['timestamp']
                        }

                        if detector.check_and_record(post_check_data, max_age_minutes=60):  # Longer check for scheduled posts
                            self._create_post_action_item(post_data)

                            # Log the event
                            self.log_event("linkedin_post_scheduled", {
                                "post_content_preview": post_data['content'][:50],
                                "post_type": post_data.get('type', 'manual'),
                                "trigger": post_data.get('trigger', 'manual')
                            })

                    # Process new engagements
                    for engagement in new_engagements:
                        # Log engagement events
                        self.log_event("linkedin_engagement_received", {
                            "post_id": engagement.get('postId'),
                            "engagement_type": engagement.get('type'),
                            "count": engagement.get('count', 0)
                        })

                    # Update last check time
                    self.last_check_time = current_time

                    # Log summary
                    total_new = len(new_notifications) + len(new_messages) + len(new_engagements) + len(scheduled_posts)
                    if total_new > 0:
                        self.logger.info(f"Processed {total_new} LinkedIn activities ({len(new_notifications)} notifications, {len(new_messages)} messages, {len(new_engagements)} engagements, {len(scheduled_posts)} scheduled posts)")
                    else:
                        self.logger.debug("No new LinkedIn activities to process")

                except Exception as e:
                    self.logger.error(f"Error during LinkedIn check cycle: {str(e)}")

                # Wait for the specified interval before next check
                time.sleep(self.check_interval)

        except KeyboardInterrupt:
            self.logger.info("LinkedIn watcher interrupted by user")
            self.stop()
        except Exception as e:
            self.logger.error(f"Critical error in LinkedIn watcher: {str(e)}")
            self.stop()

    def stop(self):
        """Stop the LinkedIn watcher."""
        self.is_running = False
        self.logger.info("Stopped LinkedIn watcher")


# For backward compatibility
def create_watcher(**kwargs):
    """Factory function to create a LinkedIn watcher."""
    return LinkedInWatcher(**kwargs)