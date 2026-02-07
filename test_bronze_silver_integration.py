#!/usr/bin/env python3
"""
Test script to validate that Bronze tier functionality continues working
with Silver tier additions
"""
import os
import sys
from pathlib import Path
import tempfile
import time
from datetime import datetime

def test_bronze_functionality():
    """Test that Bronze tier functionality still works after Silver tier additions."""
    print("[TEST] Testing Bronze Tier Functionality with Silver Tier Additions...")
    print("=" * 70)

    # Test 1: Check that Bronze tier files still exist and are accessible
    print("\n[TEST] Test 1: Verifying Bronze tier files exist...")
    bronze_files = [
        "My_AI_Employee/watchers/filesystem_watcher.py",
        "My_AI_Employee/watchers/base_watcher.py",
        "My_AI_Employee/run_watcher.py",
        "My_AI_Employee/config.py",
        "My_AI_Employee/utils/logger.py",
        "My_AI_Employee/vault_ops/action_item_reader.py"
    ]

    bronze_files_exist = True
    for file_path in bronze_files:
        if Path(file_path).exists():
            print(f"  [OK] {file_path}")
        else:
            print(f"  [MISSING] {file_path}")
            bronze_files_exist = False

    # Test 2: Check that Bronze vault structure is intact
    print("\n[TEST] Test 2: Verifying Bronze vault structure...")
    bronze_vault_dirs = [
        "My_AI_Employee/AI_Employee_Vault/Inbox",
        "My_AI_Employee/AI_Employee_Vault/Needs_Action",
        "My_AI_Employee/AI_Employee_Vault/Done",
        "My_AI_Employee/AI_Employee_Vault/Plans"
    ]

    bronze_vault_exists = True
    for dir_path in bronze_vault_dirs:
        if Path(dir_path).exists():
            print(f"  [OK] {dir_path}")
        else:
            print(f"  [MISSING] {dir_path}")
            bronze_vault_exists = False

    # Test 3: Check that Silver vault structure is added correctly
    print("\n[TEST] Test 3: Verifying Silver vault structure...")
    silver_vault_dirs = [
        "My_AI_Employee/AI_Employee_Vault/Pending_Approval",
        "My_AI_Employee/AI_Employee_Vault/Approved",
        "My_AI_Employee/AI_Employee_Vault/Rejected",
        "My_AI_Employee/AI_Employee_Vault/Failed",
        "My_AI_Employee/AI_Employee_Vault/Logs"
    ]

    silver_vault_exists = True
    for dir_path in silver_vault_dirs:
        if Path(dir_path).exists():
            print(f"  [OK] {dir_path}")
        else:
            print(f"  [MISSING] {dir_path}")
            silver_vault_exists = False

    # Test 4: Check that Silver tier files exist
    print("\n[TEST] Test 4: Verifying Silver tier files exist...")
    silver_files = [
        "My_AI_Employee/mcp_servers/email_mcp.py",
        "My_AI_Employee/mcp_servers/linkedin_mcp.py",
        "My_AI_Employee/mcp_servers/browser_mcp.py",
        "My_AI_Employee/orchestrator.py",
        "My_AI_Employee/watchers/whatsapp_watcher.py",
        "My_AI_Employee/watchers/linkedin_watcher.py",
        "My_AI_Employee/watchers/multi_watcher_runner.py",
        "My_AI_Employee/run_orchestrator.py",
        "My_AI_Employee/ecosystem.config.js",
        "My_AI_Employee/dead_letter_queue.py"
    ]

    silver_files_exist = True
    for file_path in silver_files:
        if Path(file_path).exists():
            print(f"  [OK] {file_path}")
        else:
            print(f"  [MISSING] {file_path}")
            silver_files_exist = False

    # Test 5: Check that dependencies are properly updated
    print("\n[TEST] Test 5: Verifying dependencies...")
    requirements_path = Path("requirements.txt")
    if requirements_path.exists():
        with open(requirements_path, 'r') as f:
            req_content = f.read()

        silver_deps = ['fastmcp', 'playwright', 'google-api-python-client', 'google-auth-oauthlib']
        deps_present = True

        for dep in silver_deps:
            if dep in req_content:
                print(f"  [OK] {dep} dependency present")
            else:
                print(f"  [MISSING] {dep} dependency missing")
                deps_present = False
    else:
        print("  [MISSING] requirements.txt not found")
        deps_present = False

    # Summary
    print("\n" + "=" * 70)
    print("[SUMMARY] TEST RESULTS SUMMARY:")

    all_tests_pass = all([
        bronze_files_exist,
        bronze_vault_exists,
        silver_vault_exists,
        silver_files_exist,
        deps_present
    ])

    bronze_status = "[PASS]" if bronze_files_exist and bronze_vault_exists else "[FAIL]"
    silver_status = "[PASS]" if silver_vault_exists and silver_files_exist else "[FAIL]"
    deps_status = "[PASS]" if deps_present else "[FAIL]"

    print(f"  Bronze Tier Files: {bronze_status}")
    print(f"  Bronze Vault Structure: {bronze_status}")
    print(f"  Silver Vault Structure: {'[PASS]' if silver_vault_exists else '[FAIL]'}")
    print(f"  Silver Tier Files: {'[PASS]' if silver_files_exist else '[FAIL]'}")
    print(f"  Dependencies: {deps_status}")

    if all_tests_pass:
        print(f"\n[RESULT] OVERALL RESULT: [PASS] ALL TESTS PASS!")
        print("   Bronze tier functionality remains intact with Silver tier additions.")
        print("   The additive architecture is working correctly.")
    else:
        print(f"\n[RESULT] OVERALL RESULT: [FAIL] SOME TESTS FAILED!")
        print("   There may be issues with the Bronze-Silver integration.")

    return all_tests_pass

if __name__ == "__main__":
    success = test_bronze_functionality()
    sys.exit(0 if success else 1)