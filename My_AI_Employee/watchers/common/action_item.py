"""
Action item creation helpers for Silver Tier
"""
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
from .vault_writer import safe_write_to_vault


class ActionItem:
    """Represents an action item for the Silver Tier AI Employee"""

    def __init__(
        self,
        action_type: str,
        source_id: str,
        title: str,
        content: str,
        priority: str = "medium",
        requires_approval: bool = True,
        **kwargs
    ):
        """
        Initialize an action item

        Args:
            action_type: Type of action (email, whatsapp_message, linkedin_notification, etc.)
            source_id: Identifier from the source system
            title: Title of the action item
            content: Full content of the action
            priority: Priority level (high, medium, low, auto)
            requires_approval: Whether this action requires human approval
        """
        self.id = f"{action_type}_{source_id}_{int(datetime.now().timestamp())}"
        self.action_type = action_type
        self.source_id = source_id
        self.title = title
        self.content = content
        self.priority = priority
        self.requires_approval = requires_approval
        self.created_at = datetime.now().isoformat()
        self.additional_fields = kwargs

    def to_frontmatter(self) -> Dict[str, Any]:
        """Convert action item to frontmatter dictionary"""
        frontmatter = {
            "id": self.id,
            "type": self.action_type,
            "source_id": self.source_id,
            "title": self.title,
            "priority": self.priority,
            "requires_approval": self.requires_approval,
            "created_at": self.created_at,
            "status": "pending",
            "processed_by": "SilverTierAI",
        }

        # Add any additional fields
        frontmatter.update(self.additional_fields)

        return frontmatter

    def save_to_vault(self, vault_path: Path, folder: str = "Needs_Action") -> bool:
        """
        Save the action item to the vault in the specified folder

        Args:
            vault_path: Base path of the vault
            folder: Folder name in vault (default: Needs_Action)

        Returns:
            bool: True if successful
        """
        folder_path = vault_path / folder
        file_path = folder_path / f"{self.id}.md"

        frontmatter = self.to_frontmatter()
        content = f"# {self.title}\n\n{self.content}\n\n"

        # Add source information
        content += f"## Source Information\n\n"
        content += f"- **Type**: {self.action_type}\n"
        content += f"- **Source ID**: {self.source_id}\n"
        content += f"- **Created**: {self.created_at}\n"

        if self.additional_fields:
            content += "\n## Additional Information\n\n"
            for key, value in self.additional_fields.items():
                content += f"- **{key}**: {value}\n"

        return safe_write_to_vault(content, file_path, frontmatter)

    @classmethod
    def from_file(cls, file_path: Path) -> Optional['ActionItem']:
        """
        Load an action item from a vault file

        Args:
            file_path: Path to the vault file

        Returns:
            ActionItem or None if loading fails
        """
        try:
            import python_frontmatter

            post = python_frontmatter.read(file_path)
            metadata = post.metadata

            # Create a basic ActionItem from metadata
            action_item = cls(
                action_type=metadata.get("type", "unknown"),
                source_id=metadata.get("source_id", "unknown"),
                title=metadata.get("title", "Untitled"),
                content=post.content,
                priority=metadata.get("priority", "medium"),
                requires_approval=metadata.get("requires_approval", True)
            )

            # Set the ID from the metadata
            if "id" in metadata:
                action_item.id = metadata["id"]

            # Set created_at from metadata
            if "created_at" in metadata:
                action_item.created_at = metadata["created_at"]

            # Add any additional fields from metadata
            for key, value in metadata.items():
                if key not in ["id", "type", "source_id", "title", "priority",
                               "requires_approval", "created_at", "status", "processed_by"]:
                    action_item.additional_fields[key] = value

            return action_item
        except Exception as e:
            print(f"Error loading action item from file: {e}")
            return None


def create_action_item(
    vault_path: Path,
    action_type: str,
    source_id: str,
    title: str,
    content: str,
    priority: str = "medium",
    requires_approval: bool = True,
    folder: str = "Needs_Action",
    **kwargs
) -> Optional[ActionItem]:
    """
    Convenience function to create and save an action item

    Args:
        vault_path: Base path of the vault
        action_type: Type of action
        source_id: Identifier from source system
        title: Title of the action
        content: Content of the action
        priority: Priority level
        requires_approval: Whether approval is required
        folder: Folder to save the action item in
        **kwargs: Additional fields to include

    Returns:
        ActionItem if successful, None otherwise
    """
    action_item = ActionItem(
        action_type=action_type,
        source_id=source_id,
        title=title,
        content=content,
        priority=priority,
        requires_approval=requires_approval,
        **kwargs
    )

    if action_item.save_to_vault(vault_path, folder):
        return action_item

    return None