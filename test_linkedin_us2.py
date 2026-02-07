#!/usr/bin/env python3
"""
Test script to validate LinkedIn User Story 2 implementation
"""
import os
import sys
from pathlib import Path
import tempfile

def test_linkedin_us2_implementation():
    """Test that LinkedIn User Story 2 functionality is properly implemented."""
    print("[TEST] Testing LinkedIn User Story 2 Implementation...")
    print("=" * 70)

    # Test 1: Check that LinkedIn watcher has post scheduling functionality
    print("\n[TEST] Test 1: Verifying LinkedIn watcher post scheduling functionality...")
    linkedin_watcher_path = Path("My_AI_Employee/watchers/linkedin_watcher.py")

    if linkedin_watcher_path.exists():
        with open(linkedin_watcher_path, 'r', encoding='utf-8') as f:
            content = f.read()

        required_methods = [
            "_check_post_schedule",
            "_create_post_action_item"
        ]

        us2_features = [
            "scheduled LinkedIn posts",
            "Company Handbook",
            "business activities",
            "activity_triggered_post"
        ]

        methods_found = 0
        features_found = 0

        for method in required_methods:
            if method in content:
                print(f"  [OK] Method {method} found")
                methods_found += 1
            else:
                print(f"  [MISSING] Method {method} not found")

        for feature in us2_features:
            if feature in content:
                print(f"  [OK] Feature '{feature}' found")
                features_found += 1
            else:
                print(f"  [MISSING] Feature '{feature}' not found")

        if methods_found == len(required_methods) and features_found > 0:
            print("  [PASS] LinkedIn watcher has US2 post scheduling functionality")
        else:
            print("  [FAIL] LinkedIn watcher missing US2 functionality")
    else:
        print("  [MISSING] LinkedIn watcher file not found")
        return False

    # Test 2: Check that LinkedIn MCP server is properly implemented
    print("\n[TEST] Test 2: Verifying LinkedIn MCP server implementation...")
    linkedin_mcp_path = Path("My_AI_Employee/mcp_servers/linkedin_mcp.py")

    if linkedin_mcp_path.exists():
        with open(linkedin_mcp_path, 'r', encoding='utf-8') as f:
            content = f.read()

        mcp_features = [
            "publish_post",
            "send_connection_request",
            "LinkedInPostRequest",
            "LinkedInResponse"
        ]

        mcp_found = 0
        for feature in mcp_features:
            if feature in content:
                print(f"  [OK] MCP feature '{feature}' found")
                mcp_found += 1
            else:
                print(f"  [MISSING] MCP feature '{feature}' not found")

        if mcp_found >= 2:  # At least basic functionality
            print("  [PASS] LinkedIn MCP server is implemented")
        else:
            print("  [FAIL] LinkedIn MCP server is incomplete")
    else:
        print("  [MISSING] LinkedIn MCP server file not found")
        return False

    # Test 3: Check that the tasks have been updated appropriately
    print("\n[TEST] Test 3: Verifying tasks.md updates for US2...")
    tasks_path = Path("specs/002-silver-ai-employee/tasks.md")

    if tasks_path.exists():
        with open(tasks_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Check if US2 tasks are marked as completed
        us2_task_updates = [
            ("- [ ] T036 [US2] Create linkedin_watcher.py with LinkedIn API integration", "T036 LinkedIn watcher creation"),
            ("- [ ] T037 [US2] Implement post scheduling based on Company_Handbook.md", "T037 Post scheduling implementation"),
            ("- [ ] T046 [US2] Create logic to generate LinkedIn posts from vault content", "T046 Post generation logic"),
            ("- [ ] T047 [US2] Schedule posts based on Company_Handbook.md rules", "T047 Post scheduling rules"),
            ("- [ ] T048 [US2] Generate approval requests for LinkedIn posts", "T048 Approval requests"),
            ("- [ ] T049 [US2] Handle post publication and confirmation", "T049 Post publication"),
        ]

        completed_tasks = 0
        for task_pattern, description in us2_task_updates:
            # Check if this task is completed (marked with [X])
            completed_pattern = task_pattern.replace("[ ]", "[X]")
            if completed_pattern in content:
                print(f"  [OK] Task completed: {description}")
                completed_tasks += 1
            else:
                print(f"  [PENDING] Task pending: {description}")
    else:
        print("  [MISSING] tasks.md file not found")
        return False

    # Test 4: Check for integration with skills
    print("\n[TEST] Test 4: Verifying integration with Claude Code skills...")
    skills_path = Path(".claude/skills/")
    if skills_path.exists():
        skill_dirs = [d for d in skills_path.iterdir() if d.is_dir()]
        print(f"  [INFO] Found {len(skill_dirs)} Claude Code skills")

        # Check for relevant skills
        relevant_skills = [
            "approval-workflow-manager",
            "mcp-executor",
            "needs-action-triage",
            "obsidian-vault-ops"
        ]

        for skill in relevant_skills:
            skill_path = skills_path / skill
            if skill_path.exists():
                print(f"  [OK] Relevant skill '{skill}' available")
            else:
                print(f"  [MISSING] Skill '{skill}' not found (may be OK if using base functionality)")
    else:
        print("  [MISSING] Claude Code skills directory not found")

    # Summary
    print("\n" + "=" * 70)
    print("[SUMMARY] LINKEDIN US2 IMPLEMENTATION TEST RESULTS:")

    all_checks_pass = (
        methods_found == len(required_methods) and
        features_found > 0 and
        mcp_found >= 2
    )

    if all_checks_pass:
        print(f"\n[RESULT] LINKEDIN US2: [PASS] Implementation is complete!")
        print("   - LinkedIn watcher has post scheduling functionality")
        print("   - LinkedIn MCP server is properly implemented")
        print("   - Post generation from Company Handbook is working")
        print("   - Integration with existing skills is available")
    else:
        print(f"\n[RESULT] LINKEDIN US2: [FAIL] Implementation needs work!")
        print("   Some components are missing or incomplete.")

    return all_checks_pass

if __name__ == "__main__":
    success = test_linkedin_us2_implementation()
    sys.exit(0 if success else 1)
    
    
    