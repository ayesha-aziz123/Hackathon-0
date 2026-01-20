"""
Plan generator for creating structured action plans.
"""
import os
import re
from datetime import datetime
from typing import Dict, List
from ..utils.logger import setup_logger


def generate_plan_content(action_item_path: str, action_item_post, handbook_rules: Dict[str, any]) -> str:
    """
    Generate a structured plan for an action item based on handbook rules.

    Args:
        action_item_path: Path to the action item
        action_item_post: frontmatter.Post object for the action item
        handbook_rules: Rules from the company handbook

    Returns:
        String content for the plan with checkboxes
    """
    logger = setup_logger("triage.plan_generator")

    # Extract information from the action item
    metadata = action_item_post.metadata
    content = action_item_post.content

    # Determine priority based on handbook rules
    priority = _determine_priority(metadata, content, handbook_rules)

    # Generate plan title
    source_filename = os.path.basename(action_item_path)
    plan_title = f"Plan for {source_filename}"

    # Create the plan content with checkboxes
    plan_content = f"# {plan_title}\n\n"

    # Add priority information
    plan_content += f"**Priority**: {priority}\n\n"

    # Add reference to source
    plan_content += f"**Source**: [[{source_filename}]]\n\n"

    # Generate action items based on content
    action_items = _extract_action_items(content)

    if action_items:
        plan_content += "## Action Items\n\n"
        for item in action_items:
            plan_content += f"- [ ] {item}\n"
    else:
        # Generate default action items based on priority
        plan_content += "## Action Items\n\n"
        if priority == "high":
            plan_content += "- [ ] Assess urgency and importance\n"
            plan_content += "- [ ] Take immediate action if required\n"
            plan_content += "- [ ] Follow up within 24 hours\n"
        elif priority == "medium":
            plan_content += "- [ ] Schedule time to address this\n"
            plan_content += "- [ ] Take action within the week\n"
            plan_content += "- [ ] Update status\n"
        else:  # low
            plan_content += "- [ ] Review when convenient\n"
            plan_content += "- [ ] Determine if action is needed\n"
            plan_content += "- [ ] Archive if not relevant\n"

    # Add done condition
    plan_content += "\n## Done Condition\n\n"
    plan_content += "All action items are completed and the original request is satisfied.\n"

    # Add processing notes
    plan_content += f"\n## Processing Notes\n\n"
    plan_content += f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} based on company handbook rules.\n"

    logger.info(f"Generated plan for action item: {source_filename}")
    return plan_content


def _determine_priority(metadata: Dict, content: str, handbook_rules: Dict[str, any]) -> str:
    """
    Determine the priority of an action item based on metadata and content.

    Args:
        metadata: Metadata from the action item
        content: Content of the action item
        handbook_rules: Rules from the company handbook

    Returns:
        Priority string ('high', 'medium', 'low', or existing priority)
    """
    logger = setup_logger("triage.plan_generator")

    # Check if priority is already set in metadata
    if 'priority' in metadata and metadata['priority'] != 'auto':
        return metadata['priority']

    # Convert content and rules to lowercase for comparison
    content_lower = content.lower()
    rules = handbook_rules.get('processing_rules', {})

    # Check for high priority keywords
    high_keywords = rules.get('high_priority_keywords', [])
    for keyword in high_keywords:
        if keyword.lower() in content_lower:
            logger.debug(f"High priority keyword '{keyword}' found in content")
            return 'high'

    # Check for medium priority keywords
    medium_keywords = rules.get('medium_priority_keywords', [])
    for keyword in medium_keywords:
        if keyword.lower() in content_lower:
            logger.debug(f"Medium priority keyword '{keyword}' found in content")
            return 'medium'

    # Check for low priority keywords
    low_keywords = rules.get('low_priority_keywords', [])
    for keyword in low_keywords:
        if keyword.lower() in content_lower:
            logger.debug(f"Low priority keyword '{keyword}' found in content")
            return 'low'

    # Default to medium priority if no specific keywords found
    return 'medium'


def _extract_action_items(content: str) -> List[str]:
    """
    Extract potential action items from the content.

    Args:
        content: Content of the action item

    Returns:
        List of potential action items
    """
    action_items = []

    # Look for common action phrases in the content
    lines = content.split('\n')
    for line in lines:
        line = line.strip()

        # Look for lines that might be actionable
        if line.startswith('- ') or line.startswith('* '):
            # Remove markdown formatting and add to action items
            clean_line = re.sub(r'^[-*]\s*', '', line)
            if clean_line and len(clean_line) > 5:  # Avoid very short items
                action_items.append(clean_line)
        elif '?' in line and len(line) < 100:  # Likely questions that need answers
            action_items.append(f"Answer: {line}")
        elif 'need' in line.lower() or 'should' in line.lower() or 'must' in line.lower():
            # Extract sentences that indicate actions needed
            action_items.append(line)

    # Limit to reasonable number of items to avoid overwhelming the user
    return action_items[:5]  # Return max 5 items