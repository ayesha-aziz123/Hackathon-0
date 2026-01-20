"""
Handbook reader for processing company handbook rules.
"""
import os
import frontmatter
from typing import Dict, List
from ..utils.logger import setup_logger


def read_handbook_rules(vault_path: str) -> Dict[str, any]:
    """
    Read and parse the Company_Handbook.md file for processing rules.

    Args:
        vault_path: Path to the Obsidian vault

    Returns:
        Dictionary containing the handbook rules and configurations
    """
    logger = setup_logger("triage.handbook_reader")

    handbook_path = os.path.join(vault_path, "Company_Handbook.md")

    if not os.path.exists(handbook_path):
        logger.warning(f"Company handbook not found: {handbook_path}")
        # Return default rules
        return {
            "watcher_settings": {
                "interval": 60,
                "monitored_folder": "./watch_folder"
            },
            "processing_rules": {
                "high_priority_keywords": [],
                "medium_priority_keywords": [],
                "low_priority_keywords": []
            },
            "priority_definitions": {
                "high": "Requires response within 24 hours",
                "medium": "Should be addressed within a week",
                "low": "Can be deferred indefinitely"
            }
        }

    try:
        with open(handbook_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Parse the handbook content to extract rules
        rules = {
            "raw_content": content,
            "processing_rules": _extract_processing_rules(content),
            "priority_definitions": _extract_priority_definitions(content),
            "watcher_settings": _extract_watcher_settings(content)
        }

        logger.info("Successfully parsed company handbook")
        return rules

    except Exception as e:
        logger.error(f"Error reading handbook: {str(e)}")
        return {}


def _extract_processing_rules(content: str) -> Dict[str, List[str]]:
    """
    Extract processing rules from handbook content.

    Args:
        content: Raw handbook content

    Returns:
        Dictionary of processing rules
    """
    # Look for processing rules section
    high_keywords = []
    medium_keywords = []
    low_keywords = []

    # Simple keyword extraction based on common patterns
    content_lower = content.lower()

    if "boss" in content_lower or "manager" in content_lower:
        high_keywords.extend(["boss", "manager", "urgent", "asap"])

    if "project" in content_lower or "meeting" in content_lower:
        medium_keywords.extend(["project", "meeting", "report", "deadline"])

    if "notification" in content_lower or "update" in content_lower:
        low_keywords.extend(["notification", "update", "newsletter"])

    return {
        "high_priority_keywords": high_keywords,
        "medium_priority_keywords": medium_keywords,
        "low_priority_keywords": low_keywords
    }


def _extract_priority_definitions(content: str) -> Dict[str, str]:
    """
    Extract priority definitions from handbook content.

    Args:
        content: Raw handbook content

    Returns:
        Dictionary of priority definitions
    """
    # Look for priority definitions section
    definitions = {}

    if "high:" in content:
        # Find the line with "High:" and extract the definition
        lines = content.split('\n')
        for line in lines:
            if "high:" in line.lower():
                definitions["high"] = line.split(":", 1)[1].strip()
                break

    if "medium:" in content:
        lines = content.split('\n')
        for line in lines:
            if "medium:" in line.lower():
                definitions["medium"] = line.split(":", 1)[1].strip()
                break

    if "low:" in content:
        lines = content.split('\n')
        for line in lines:
            if "low:" in line.lower():
                definitions["low"] = line.split(":", 1)[1].strip()
                break

    # Set defaults if not found
    if "high" not in definitions:
        definitions["high"] = "Requires response within 24 hours"
    if "medium" not in definitions:
        definitions["medium"] = "Should be addressed within a week"
    if "low" not in definitions:
        definitions["low"] = "Can be deferred indefinitely"

    return definitions


def _extract_watcher_settings(content: str) -> Dict[str, any]:
    """
    Extract watcher settings from handbook content.

    Args:
        content: Raw handbook content

    Returns:
        Dictionary of watcher settings
    """
    settings = {
        "interval": 60,  # Default to 60 seconds
        "monitored_folder": "./watch_folder"  # Default monitored folder
    }

    # Look for interval settings
    lines = content.split('\n')
    for line in lines:
        if "interval" in line.lower() or "check" in line.lower():
            # Look for numbers in the line
            import re
            numbers = re.findall(r'\d+', line)
            if numbers:
                settings["interval"] = int(numbers[0])

    return settings