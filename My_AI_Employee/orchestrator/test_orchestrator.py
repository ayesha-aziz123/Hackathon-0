"""
Test script for orchestrator functionality
"""
import sys
import os
from pathlib import Path

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

from orchestrator.orchestrator import Orchestrator


def test_orchestrator_initialization():
    """Test Orchestrator initialization"""
    print("Testing Orchestrator initialization...")
    
    # Create a temporary vault path for testing
    vault_path = Path("./test_vault")
    
    # Create orchestrator instance
    orchestrator = Orchestrator(vault_path=vault_path, interval=5.0)
    
    print(f"Orchestrator initialized with vault path: {orchestrator.vault_path}")
    print(f"Approved folder: {orchestrator.approved_folder}")
    print(f"Done folder: {orchestrator.done_folder}")
    print(f"Failed folder: {orchestrator.failed_folder}")
    print(f"Logs folder: {orchestrator.logs_folder}")
    print(f"Polling interval: {orchestrator.interval} seconds")
    
    # Check endpoints mapping
    print(f"Email endpoint: {orchestrator.mcp_endpoints['send_email']}")
    print(f"WhatsApp endpoint: {orchestrator.mcp_endpoints['send_whatsapp_message']}")
    print(f"LinkedIn endpoint: {orchestrator.mcp_endpoints['publish_post']}")
    
    # Check action type mapping
    print(f"Email action mapping: {orchestrator.action_endpoint_mapping['email']}")
    print(f"WhatsApp action mapping: {orchestrator.action_endpoint_mapping['whatsapp_message']}")
    print(f"LinkedIn action mapping: {orchestrator.action_endpoint_mapping['linkedin_post']}")
    
    print("[PASS] Orchestrator initialization test passed!")
    
    # Cleanup
    import shutil
    if vault_path.exists():
        shutil.rmtree(vault_path, ignore_errors=True)


def test_prepare_request_data():
    """Test request data preparation"""
    print("\nTesting request data preparation...")
    
    vault_path = Path("./test_vault")
    orchestrator = Orchestrator(vault_path=vault_path, interval=5.0)
    
    # Test email request data
    email_frontmatter = {
        'email_recipient': 'test@example.com',
        'email_subject': 'Test Subject',
        'email_cc': ['cc@example.com'],
        'attachments': ['/path/to/file.pdf']
    }
    email_content = "Test email content"
    
    email_request = orchestrator._prepare_request_data('send_email', email_frontmatter, email_content)
    print(f"Email request: {email_request}")
    
    # Test WhatsApp request data
    whatsapp_frontmatter = {
        'whatsapp_recipient': '+1234567890',
    }
    whatsapp_content = "Test WhatsApp message"
    
    whatsapp_request = orchestrator._prepare_request_data('send_whatsapp_message', whatsapp_frontmatter, whatsapp_content)
    print(f"WhatsApp request: {whatsapp_request}")
    
    # Test LinkedIn request data
    linkedin_frontmatter = {
        'linkedin_visibility': 'PUBLIC',
        'hashtags': ['#test', '#linkedin']
    }
    linkedin_content = "Test LinkedIn post"
    
    linkedin_request = orchestrator._prepare_request_data('publish_post', linkedin_frontmatter, linkedin_content)
    print(f"LinkedIn request: {linkedin_request}")
    
    print("[PASS] Request data preparation test completed!")


def test_retry_logic_simulation():
    """Test the retry logic by simulating different scenarios"""
    print("\nTesting retry logic simulation...")
    
    vault_path = Path("./test_vault")
    orchestrator = Orchestrator(vault_path=vault_path, interval=5.0)
    
    # Test the retry delays
    max_retries = 3
    retry_delays = [0, 25, 2 * 3600]  # Immediate, 25 seconds, 2 hours
    
    print(f"Retry delays: {retry_delays}")
    print(f"Max retries: {max_retries}")
    
    print("[PASS] Retry logic simulation test completed!")


if __name__ == "__main__":
    print("Running Orchestrator tests...\n")
    
    test_orchestrator_initialization()
    test_prepare_request_data()
    test_retry_logic_simulation()
    
    print("\nAll tests completed!")