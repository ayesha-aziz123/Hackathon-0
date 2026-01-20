"""
Dashboard updater for maintaining the AI Employee Dashboard.
"""
import os
import re
from datetime import datetime
from pathlib import Path
import frontmatter
from ..utils.logger import setup_logger


class DashboardUpdater:
    """
    Updates the Dashboard.md file with system status information.
    """

    def __init__(self, vault_path: str):
        """
        Initialize the dashboard updater.

        Args:
            vault_path: Path to the Obsidian vault
        """
        self.vault_path = vault_path
        self.dashboard_path = os.path.join(vault_path, "Dashboard.md")
        self.logger = setup_logger("vault_ops.dashboard_updater")

    def update_pending_count(self):
        """
        Update the pending items count in the dashboard.
        """
        needs_action_path = os.path.join(self.vault_path, "Needs_Action")
        pending_count = 0

        if os.path.exists(needs_action_path):
            for filename in os.listdir(needs_action_path):
                if filename.endswith('.md'):
                    file_path = os.path.join(needs_action_path, filename)
                    try:
                        post = frontmatter.load(file_path)
                        status = post.metadata.get('status', 'pending')
                        if status.lower() == 'pending':
                            pending_count += 1
                    except Exception:
                        # Count files that can't be parsed as pending
                        pending_count += 1

        self._update_section("Status", f"- Pending items: {pending_count}")
        self.logger.info(f"Updated pending count to: {pending_count}")

    def add_recent_activity(self, activity: str):
        """
        Add a recent activity entry to the dashboard.

        Args:
            activity: Description of the activity to add
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        activity_entry = f"- {timestamp}: {activity}"

        self._update_section("Recent Activity", activity_entry)
        self.logger.info(f"Added recent activity: {activity}")

    def add_warning(self, warning: str):
        """
        Add a warning to the dashboard.

        Args:
            warning: Warning message to add
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        warning_entry = f"- {timestamp}: {warning}"

        self._update_section("Warnings", warning_entry)
        self.logger.warning(f"Added warning: {warning}")

    def _update_section(self, section_header: str, new_content: str):
        """
        Update a specific section in the dashboard file non-destructively.

        Args:
            section_header: Header of the section to update (without #)
            new_content: New content to add/update in the section
        """
        # Read the current dashboard content
        if os.path.exists(self.dashboard_path):
            with open(self.dashboard_path, 'r', encoding='utf-8') as f:
                content = f.read()
        else:
            # Create a basic dashboard if it doesn't exist
            content = "# AI Employee Dashboard\n\n## Status\n- Last watcher run: Never\n- Pending items: 0\n- Processed today: 0\n\n## Recent Activity\n- No activity recorded\n\n## Warnings\n- No warnings\n"

        # Define the pattern to match the section
        # This looks for "## Section Header" followed by list items until the next header
        pattern = rf'(## {section_header}\n)(.*?)(?=\n## |\Z)'
        match = re.search(pattern, content, re.DOTALL)

        if match:
            section_start = match.group(1)
            current_items_text = match.group(2)

            # Parse current items to avoid duplicates
            current_items = [item.strip() for item in current_items_text.strip().split('\n') if item.strip()]

            # Add new content if it's not already present
            if new_content not in current_items:
                # Insert the new content at the beginning of the list to show most recent first
                current_items.insert(0, new_content.strip())

                # Limit recent activity to last 10 items to prevent the dashboard from growing too large
                if section_header == "Recent Activity" and len(current_items) > 10:
                    current_items = current_items[:10]

                # Join the items back together
                updated_items = '\n'.join(current_items)

                # Replace the section with updated content
                updated_section = section_start + updated_items + '\n'
                content = content.replace(match.group(0), updated_section)
        else:
            # If the section doesn't exist, add it after the main header
            main_header_pattern = r'(#[^#].*\n)'
            main_match = re.search(main_header_pattern, content)

            if main_match:
                # Insert the new section after the main header
                new_section = f"## {section_header}\n{new_content}\n\n"
                insert_pos = main_match.end()
                content = content[:insert_pos] + new_section + content[insert_pos:]
            else:
                # If no main header found, just append the section
                content += f"\n## {section_header}\n{new_content}\n"

        # Write the updated content back to the file
        with open(self.dashboard_path, 'w', encoding='utf-8') as f:
            f.write(content)

        self.logger.debug(f"Updated {section_header} section in dashboard")