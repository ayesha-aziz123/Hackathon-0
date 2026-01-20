"""
Plan writer for creating structured plans in the vault.
"""
import os
from datetime import datetime
from pathlib import Path
import frontmatter
from ..utils.logger import setup_logger


def create_plan(vault_path: str, source_file_path: str, plan_content: str, plan_title: str = None) -> str:
    """
    Create a plan in the Plans folder based on an action item.

    Args:
        vault_path: Path to the Obsidian vault
        source_file_path: Path to the source action item
        plan_content: Content for the plan (should include checkboxes)
        plan_title: Optional title for the plan (derived from source if not provided)

    Returns:
        Path to the created plan file
    """
    logger = setup_logger("vault_ops.plan_writer")

    # Create Plans folder if it doesn't exist
    plans_path = os.path.join(vault_path, "Plans")
    os.makedirs(plans_path, exist_ok=True)

    # Generate plan filename
    if not plan_title:
        source_filename = Path(source_file_path).stem
        plan_title = f"Plan_{source_filename}"

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    plan_filename = f"{plan_title}_{timestamp}.md"
    plan_file_path = os.path.join(plans_path, plan_filename)

    # Create the plan with frontmatter
    post = frontmatter.Post(content=plan_content)

    # Add metadata linking to the source
    post.metadata = {
        'created': datetime.now().isoformat(),
        'source_action_item': os.path.basename(source_file_path),
        'status': 'created',
        'type': 'plan'
    }

    # Write the plan to the vault
    content = frontmatter.dumps(post)
    with open(plan_file_path, 'w', encoding='utf-8') as f:
        f.write(content)

    logger.info(f"Created plan: {plan_file_path}")
    return plan_file_path