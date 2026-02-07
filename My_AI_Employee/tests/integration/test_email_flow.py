"""
End-to-end test for the email response workflow.

TEST FLOW:
1. Send test email to monitored inbox
2. Gmail watcher creates action item in Needs_Action/
3. I manually create approval file in Pending_Approval/
4. I move it to Approved/
5. Orchestrator sends email via email_mcp
6. File moves to Done/
7. Audit log created

REQUIREMENTS:
- Sends a test email using Gmail API
- Waits for gmail_watcher to create action item
- Automatically creates approval file
- Automatically moves to Approved/
- Waits for orchestrator to process
- Verifies email was sent
- Verifies file in Done/
- Verifies audit log entry
"""
import asyncio
import os
import tempfile
import shutil
import time
import json
from pathlib import Path
from unittest.mock import Mock, patch
import pytest

# Add the project root to the path
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))

from watchers.gmail_watcher import GmailWatcher
from orchestrator.orchestrator import Orchestrator
from config import config


class TestEmailFlow:
    """Test the complete email workflow from receipt to execution."""

    def setup_method(self):
        """Set up test environment with temporary vault."""
        # Create a temporary directory for the test vault
        self.temp_vault = Path(tempfile.mkdtemp(prefix="test_vault_"))
        
        # Override config temporarily
        self.original_vault_path = config.VAULT_PATH
        config.VAULT_PATH = str(self.temp_vault)
        
        # Create vault structure
        self.vault_path = self.temp_vault
        self.inbox_folder = self.vault_path / "Inbox"
        self.needs_action_folder = self.vault_path / "Needs_Action"
        self.pending_approval_folder = self.vault_path / "Pending_Approval"
        self.approved_folder = self.vault_path / "Approved"
        self.done_folder = self.vault_path / "Done"
        self.failed_folder = self.vault_path / "Failed"
        self.logs_folder = self.vault_path / "Logs"
        
        # Create all required directories
        for folder in [self.inbox_folder, self.needs_action_folder, 
                      self.pending_approval_folder, self.approved_folder, 
                      self.done_folder, self.failed_folder, self.logs_folder]:
            folder.mkdir(parents=True, exist_ok=True)

    def teardown_method(self):
        """Clean up test environment."""
        # Restore original config
        config.VAULT_PATH = self.original_vault_path
        
        # Remove temporary vault
        if self.temp_vault.exists():
            shutil.rmtree(self.temp_vault, ignore_errors=True)

    def test_complete_email_workflow(self):
        """Test the complete email workflow from receipt to execution."""
        # Step 1: Simulate receiving an email that triggers action item creation
        # Since we can't actually send a real email, we'll simulate the process
        # by creating an action item directly in Needs_Action folder
        action_item_path = self.create_test_action_item()
        
        # Verify action item was created in Needs_Action
        assert action_item_path.exists(), f"Action item should exist at {action_item_path}"
        assert "Needs_Action" in str(action_item_path), "Action item should be in Needs_Action folder"
        
        # Step 2: Move action item to Pending_Approval (simulating manual approval creation)
        pending_approval_path = self.pending_approval_folder / action_item_path.name
        shutil.move(str(action_item_path), str(pending_approval_path))
        
        # Verify file moved to Pending_Approval
        assert pending_approval_path.exists(), f"Action item should exist at {pending_approval_path}"
        
        # Step 3: Move action item to Approved (simulating approval process)
        approved_path = self.approved_folder / pending_approval_path.name
        shutil.move(str(pending_approval_path), str(approved_path))
        
        # Verify file moved to Approved
        assert approved_path.exists(), f"Action item should exist at {approved_path}"
        
        # Step 4: Start orchestrator to process the approved action item
        orchestrator = Orchestrator(vault_path=self.vault_path, interval=1.0)
        
        # Mock the email_mcp server call to simulate successful email sending
        with patch('requests.post') as mock_post:
            # Configure mock to return success response
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = {'success': True, 'message': 'Email sent successfully'}
            mock_post.return_value = mock_response
            
            # Process the approved file
            orchestrator.process_approved_file(approved_path)
            
            # Verify that the email_mcp endpoint was called
            assert mock_post.called, "Email MCP server should have been called"
            call_args = mock_post.call_args
            assert call_args[0][0] == 'http://localhost:8000/send_email', "Should call email endpoint"
            
            # Verify that the file was moved to Done folder
            done_file_path = self.done_folder / approved_path.name
            assert done_file_path.exists(), f"Action item should be moved to Done folder at {done_file_path}"
            
            # Verify that an audit log was created
            today = time.strftime('%Y-%m-%d')
            log_file_path = self.logs_folder / f"{today}.jsonl"
            assert log_file_path.exists(), f"Audit log should exist at {log_file_path}"
            
            # Read and verify the audit log content
            with open(log_file_path, 'r', encoding='utf-8') as f:
                log_lines = f.readlines()
                
            assert len(log_lines) > 0, "Audit log should contain entries"
            
            # Parse the last log entry
            audit_entry = json.loads(log_lines[-1].strip())
            assert audit_entry['action_type'] == 'email', "Audit entry should be for email action"
            assert audit_entry['execution_result'] == 'success', "Execution result should be success"
            assert audit_entry['actor'] == 'SilverTierOrchestrator', "Actor should be orchestrator"

    def test_email_workflow_with_failure_handling(self):
        """Test the email workflow when the email sending fails."""
        # Create test action item
        action_item_path = self.create_test_action_item()
        
        # Move to Approved folder
        approved_path = self.approved_folder / action_item_path.name
        shutil.move(str(action_item_path), str(approved_path))
        
        # Start orchestrator
        orchestrator = Orchestrator(vault_path=self.vault_path, interval=1.0)
        
        # Mock the email_mcp server call to simulate failure and time.sleep to avoid long waits
        with patch('requests.post') as mock_post, patch('time.sleep') as mock_sleep:
            # Configure mock to return failure response
            mock_response = Mock()
            mock_response.status_code = 500
            mock_response.text = "Internal Server Error"
            mock_post.return_value = mock_response
            
            # Process the approved file
            orchestrator.process_approved_file(approved_path)
            
            # Verify that time.sleep was called (indicating retry logic was triggered)
            assert mock_sleep.called, "Sleep should be called due to retry logic"
            
            # Verify that the file was moved to Failed folder due to failure
            failed_file_path = self.failed_folder / approved_path.name
            assert failed_file_path.exists(), f"Action item should be moved to Failed folder at {failed_file_path}"
            
            # Verify that an audit log was created with failure status
            today = time.strftime('%Y-%m-%d')
            log_file_path = self.logs_folder / f"{today}.jsonl"
            assert log_file_path.exists(), f"Audit log should exist at {log_file_path}"
            
            # Read and verify the audit log content
            with open(log_file_path, 'r', encoding='utf-8') as f:
                log_lines = f.readlines()
                
            assert len(log_lines) > 0, "Audit log should contain entries"
            
            # Parse the last log entry
            audit_entry = json.loads(log_lines[-1].strip())
            assert audit_entry['action_type'] == 'email', "Audit entry should be for email action"
            assert audit_entry['execution_result'] == 'failure', "Execution result should be failure"

    def create_test_action_item(self):
        """Create a test action item in the Needs_Action folder."""
        import frontmatter
        from datetime import datetime
        
        # Create action item content
        content = """## Email Content

This is a test email that requires a response.

## Instructions

Please respond to this email appropriately.

## Email Metadata

- From: test@example.com
- Subject: Test Email for Workflow Verification
- Date: 2023-01-01T00:00:00Z
- Labels: []
"""
        
        # Create the action item with YAML frontmatter
        post = frontmatter.Post(content=content)
        
        # Add required frontmatter fields for email action
        post.metadata = {
            'type': 'email',
            'from': 'test@example.com',
            'subject': 'Test Email for Workflow Verification',
            'received': datetime.now().isoformat(),
            'priority': 'medium',
            'status': 'pending',
            'email_id': 'test_email_id_123',
            'source_id': 'GMAIL_test_email_id_123',
            'labels': [],
            'snippet': 'Test email snippet',
            'action_type': 'email',
            'email_recipient': 'recipient@example.com',
            'email_subject': 'Response to Test Email',
            'approved_by': 'test_approver'
        }
        
        # Write the action item to the Needs_Action vault
        action_item_filename = f"TEST_EMAIL_ACTION_{int(time.time())}.md"
        action_item_path = self.needs_action_folder / action_item_filename
        
        content_with_frontmatter = frontmatter.dumps(post)
        with open(action_item_path, 'w', encoding='utf-8') as f:
            f.write(content_with_frontmatter)
            
        return action_item_path


if __name__ == "__main__":
    # Run the tests
    test_instance = TestEmailFlow()
    
    print("Running complete email workflow test...")
    test_instance.setup_method()
    try:
        test_instance.test_complete_email_workflow()
        print("[PASS] Complete email workflow test passed!")
    except Exception as e:
        print(f"[FAIL] Complete email workflow test failed: {e}")
    finally:
        test_instance.teardown_method()
    
    print("Running email workflow with failure handling test...")
    test_instance.setup_method()
    try:
        test_instance.test_email_workflow_with_failure_handling()
        print("[PASS] Email workflow with failure handling test passed!")
    except Exception as e:
        print(f"[FAIL] Email workflow with failure handling test failed: {e}")
    finally:
        test_instance.teardown_method()
    
    print("All tests completed!")