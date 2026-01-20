"""
Vault structure validator for My AI Employee.
"""
import os
from typing import Dict, List
from ..utils.logger import setup_logger


class VaultValidator:
    """
    Validates the structure and contents of the Obsidian vault.
    """

    def __init__(self, vault_path: str):
        """
        Initialize the validator with the vault path.

        Args:
            vault_path: Path to the Obsidian vault
        """
        self.vault_path = vault_path
        self.logger = setup_logger("vault_ops.vault_validator")

    def validate_structure(self) -> Dict[str, any]:
        """
        Validate the required vault structure exists.

        Returns:
            Dictionary with validation results
        """
        results = {
            "vault_exists": os.path.exists(self.vault_path),
            "required_folders": {},
            "required_files": {},
            "validation_passed": True
        }

        if not results["vault_exists"]:
            results["validation_passed"] = False
            self.logger.error(f"Vault does not exist: {self.vault_path}")
            return results

        # Check required folders
        required_folders = ["Inbox", "Needs_Action", "Done"]
        for folder in required_folders:
            folder_path = os.path.join(self.vault_path, folder)
            exists = os.path.exists(folder_path)
            results["required_folders"][folder] = exists
            if not exists:
                results["validation_passed"] = False
                self.logger.warning(f"Required folder missing: {folder_path}")

        # Check optional folders
        optional_folders = ["Plans"]
        for folder in optional_folders:
            folder_path = os.path.join(self.vault_path, folder)
            exists = os.path.exists(folder_path)
            results["required_folders"][folder] = exists
            if not exists:
                self.logger.info(f"Optional folder missing: {folder_path} (this is OK)")

        # Check required files
        required_files = ["Dashboard.md", "Company_Handbook.md"]
        for file in required_files:
            file_path = os.path.join(self.vault_path, file)
            exists = os.path.exists(file_path)
            results["required_files"][file] = exists
            if not exists:
                results["validation_passed"] = False
                self.logger.warning(f"Required file missing: {file_path}")

        if results["validation_passed"]:
            self.logger.info(f"Vault structure validation passed: {self.vault_path}")
        else:
            self.logger.warning(f"Vault structure validation failed: {self.vault_path}")

        return results

    def validate_plans_folder(self) -> Dict[str, any]:
        """
        Validate the Plans folder behavior and contents.

        Returns:
            Dictionary with validation results for Plans folder
        """
        results = {
            "plans_folder_exists": False,
            "plans_count": 0,
            "validation_passed": True
        }

        plans_path = os.path.join(self.vault_path, "Plans")
        results["plans_folder_exists"] = os.path.exists(plans_path)

        if results["plans_folder_exists"]:
            plans_files = [f for f in os.listdir(plans_path) if f.endswith('.md')]
            results["plans_count"] = len(plans_files)
            self.logger.info(f"Found {results['plans_count']} plan files in Plans folder")
        else:
            self.logger.info("Plans folder does not exist (this is OK)")

        return results

    def get_validation_summary(self) -> str:
        """
        Get a summary of the vault validation.

        Returns:
            Human-readable summary of validation results
        """
        structure_result = self.validate_structure()
        plans_result = self.validate_plans_folder()

        summary = f"Vault Validation Summary for: {self.vault_path}\n"
        summary += f"- Vault exists: {'✓' if structure_result['vault_exists'] else '✗'}\n"

        summary += "\nRequired Folders:\n"
        for folder, exists in structure_result['required_folders'].items():
            summary += f"  - {folder}: {'✓' if exists else '✗'}\n"

        summary += "\nRequired Files:\n"
        for file, exists in structure_result['required_files'].items():
            summary += f"  - {file}: {'✓' if exists else '✗'}\n"

        summary += f"\nPlans Folder: {'✓' if plans_result['plans_folder_exists'] else '? (optional)'} "
        summary += f"({plans_result['plans_count']} plans)\n"

        summary += f"\nOverall Status: {'PASS' if structure_result['validation_passed'] else 'FAIL'}\n"

        return summary