"""
Triage processing module for My AI Employee.
Handles the processing of action items using handbook rules.
"""
import os
from typing import List, Tuple
from ..utils.logger import setup_logger
from ..vault_ops.action_item_reader import read_pending_items
from ..vault_ops.plan_writer import create_plan
from ..vault_ops.item_archiver import archive_to_done
from ..vault_ops.dashboard_updater import DashboardUpdater
from .handbook_reader import read_handbook_rules
from .plan_generator import generate_plan_content


def process_pending_items(vault_path: str) -> dict:
    """
    Process all pending action items in the vault.

    Args:
        vault_path: Path to the Obsidian vault

    Returns:
        Dictionary with processing results
    """
    logger = setup_logger("triage.processor")
    dashboard_updater = DashboardUpdater(vault_path)

    # Read handbook rules
    handbook_rules = read_handbook_rules(vault_path)
    logger.info("Loaded company handbook rules")

    # Read pending items
    pending_items = read_pending_items(vault_path)
    logger.info(f"Found {len(pending_items)} pending items to process")

    results = {
        "processed_count": 0,
        "failed_count": 0,
        "skipped_count": 0,
        "processed_items": [],
        "failed_items": [],
        "warnings": []
    }

    for item_path, post in pending_items:
        try:
            # Check if the post is valid (not malformed)
            if post is None:
                logger.warning(f"Malformed item detected: {item_path}")
                results["warnings"].append(f"Malformed item: {os.path.basename(item_path)}")

                # Add warning to dashboard
                dashboard_updater.add_warning(f"Malformed item: {os.path.basename(item_path)} - requires manual review")

                # Skip processing this item but don't fail the entire process
                results["skipped_count"] += 1
                continue

            # Generate plan content
            plan_content = generate_plan_content(item_path, post, handbook_rules)

            # Create plan in Plans folder
            plan_path = create_plan(
                vault_path=vault_path,
                source_file_path=item_path,
                plan_content=plan_content,
                plan_title=f"Plan_{os.path.basename(item_path).replace('.md', '')}"
            )

            # Archive the original item to Done folder
            archived_path = archive_to_done(
                source_file_path=item_path,
                vault_path=vault_path,
                additional_metadata={'processed_by': 'triage_processor'}
            )

            # Update dashboard with activity
            dashboard_updater.add_recent_activity(f"Processed action item: {os.path.basename(item_path)} -> Plan: {os.path.basename(plan_path)}")

            results["processed_count"] += 1
            results["processed_items"].append({
                "item_path": item_path,
                "plan_path": plan_path,
                "archived_path": archived_path
            })

            logger.info(f"Successfully processed: {item_path}")

        except Exception as e:
            logger.error(f"Failed to process item {item_path}: {str(e)}")
            results["failed_count"] += 1
            results["failed_items"].append({"item_path": item_path, "error": str(e)})

    # Update the pending count on the dashboard
    dashboard_updater.update_pending_count()

    # Log summary
    logger.info(f"Processing complete: {results['processed_count']} processed, {results['failed_count']} failed, {results['skipped_count']} skipped")

    return results