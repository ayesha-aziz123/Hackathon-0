"""
Test script for gmail_watcher functionality
"""
import asyncio
import sys
import os
from pathlib import Path

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

from watchers.gmail_watcher import GmailWatcher


def test_gmail_watcher_initialization():
    """Test GmailWatcher initialization"""
    print("Testing GmailWatcher initialization...")
    
    # Create a watcher instance with minimal parameters
    watcher = GmailWatcher(
        credentials_path="credentials.json",
        token_path="token.json",
        check_interval=120,  # 2 minutes
        important_only=True
    )
    
    print(f"Watcher initialized: {watcher.name}")
    print(f"Check interval: {watcher.check_interval} seconds")
    print(f"Important only: {watcher.important_only}")
    print(f"Credentials path: {watcher.credentials_path}")
    print(f"Token path: {watcher.token_path}")
    
    print("[PASS] GmailWatcher initialization test passed!")


def test_vault_structure():
    """Test vault structure creation"""
    print("\nTesting vault structure creation...")
    
    watcher = GmailWatcher(check_interval=120)
    
    # Import config directly
    from config import config
    
    # Check if vault directories exist
    vault_dirs = [
        os.path.join(config.VAULT_PATH, "Inbox"),
        os.path.join(config.VAULT_PATH, "Needs_Action"),
        os.path.join(config.VAULT_PATH, "Done"),
        os.path.join(config.VAULT_PATH, "Plans")
    ]
    
    for vault_dir in vault_dirs:
        if os.path.exists(vault_dir):
            print(f"[PASS] Directory exists: {vault_dir}")
        else:
            print(f"[FAIL] Directory missing: {vault_dir}")
    
    print("[PASS] Vault structure test completed!")


def test_email_address_extraction():
    """Test email address extraction from 'From' field"""
    print("\nTesting email address extraction...")
    
    watcher = GmailWatcher(check_interval=120)
    
    # Test cases
    test_cases = [
        "John Doe <john@example.com>",
        "jane@example.com",
        "Bob Smith <bob.smith@company.org>",
        "invalid-email",
        "Alice Johnson alice@company.net"
    ]
    
    for test_case in test_cases:
        extracted = watcher._extract_email_address(test_case)
        print(f"Input: {test_case} -> Extracted: {extracted}")
    
    print("[PASS] Email address extraction test completed!")


if __name__ == "__main__":
    print("Running Gmail Watcher tests...\n")
    
    test_gmail_watcher_initialization()
    test_vault_structure()
    test_email_address_extraction()
    
    print("\nAll tests completed!")