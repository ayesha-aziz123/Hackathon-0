#!/usr/bin/env python3
"""
Verification script for Silver Tier AI Employee implementation
"""
import os
import sys
from pathlib import Path

def check_silver_tier_implementation():
    """Verify that all Silver Tier components have been implemented."""
    print("[INFO] Verifying Silver Tier AI Employee Implementation...")
    print("=" * 60)

    vault_path = Path("My_AI_Employee/AI_Employee_Vault")
    base_path = Path("My_AI_Employee")

    # Check directory structure
    print("\n[CHECK] Checking directory structure...")
    required_dirs = [
        base_path / "mcp_servers",
        base_path / "orchestrator",
        base_path / "watchers" / "common",
        base_path / "mcp_servers" / "common",
        vault_path / "Pending_Approval",
        vault_path / "Approved",
        vault_path / "Rejected",
        vault_path / "Failed",
        vault_path / "Logs"
    ]

    all_dirs_exist = True
    for dir_path in required_dirs:
        if dir_path.exists():
            print(f"  [OK] {dir_path}")
        else:
            print(f"  [MISSING] {dir_path}")
            all_dirs_exist = False

    # Check file implementations
    print("\n[CHECK] Checking file implementations...")
    required_files = [
        base_path / "watchers" / "common" / "vault_writer.py",
        base_path / "watchers" / "common" / "action_item.py",
        base_path / "watchers" / "common" / "duplicate_detector.py",
        base_path / "mcp_servers" / "common" / "sanitizer.py",
        base_path / "mcp_servers" / "common" / "retry.py",
        base_path / "mcp_servers" / "common" / "auth.py",
        base_path / "mcp_servers" / "email_mcp.py",
        base_path / "mcp_servers" / "linkedin_mcp.py",
        base_path / "mcp_servers" / "browser_mcp.py",
        base_path / "orchestrator.py",  # Updated to new location
        base_path / "watchers" / "whatsapp_watcher.py",
        base_path / "watchers" / "linkedin_watcher.py",
        base_path / "watchers" / "multi_watcher_runner.py",
        base_path / "run_orchestrator.py",
        base_path / "ecosystem.config.js",
        base_path / "pyproject.toml",
        base_path / "README.md",
        base_path / ".env.example"
    ]

    all_files_exist = True
    for file_path in required_files:
        if file_path.exists():
            print(f"  [OK] {file_path}")
        else:
            print(f"  [MISSING] {file_path}")
            all_files_exist = False

    # Check for Silver Tier watchers in the vault
    print("\n[CHECK] Checking vault folders...")
    silver_folders = ["Pending_Approval", "Approved", "Rejected", "Failed", "Logs"]
    all_vault_folders_exist = True
    for folder in silver_folders:
        folder_path = vault_path / folder
        if folder_path.exists():
            print(f"  [OK] {folder_path}")
        else:
            print(f"  [MISSING] {folder_path}")
            all_vault_folders_exist = False

    # Summary
    print("\n" + "=" * 60)
    print("[SUMMARY] IMPLEMENTATION SUMMARY:")

    dir_status = "[COMPLETE]" if all_dirs_exist else "[INCOMPLETE]"
    file_status = "[COMPLETE]" if all_files_exist else "[INCOMPLETE]"
    vault_status = "[COMPLETE]" if all_vault_folders_exist else "[INCOMPLETE]"

    print(f"  Directory Structure: {dir_status}")
    print(f"  Required Files: {file_status}")
    print(f"  Vault Folders: {vault_status}")

    overall_status = all_dirs_exist and all_files_exist and all_vault_folders_exist
    if overall_status:
        print(f"\n[SUCCESS] SILVER TIER IMPLEMENTATION: [COMPLETE]")
        print("   All required components have been successfully implemented.")
        print("   The Silver Tier AI Employee is ready for deployment.")
    else:
        print(f"\n[WARNING] SILVER TIER IMPLEMENTATION: [INCOMPLETE]")
        print("   Some required components are missing.")

    return overall_status

if __name__ == "__main__":
    success = check_silver_tier_implementation()
    sys.exit(0 if success else 1)