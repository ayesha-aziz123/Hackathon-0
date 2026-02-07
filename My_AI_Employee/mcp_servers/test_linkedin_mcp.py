"""
Test script for linkedin_mcp server functionality
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

from mcp_servers.linkedin_mcp import LinkedInPostRequest, ConnectionRequest, publish_post_impl, send_connection_request_impl


async def test_publish_post_dry_run():
    """Test the publish_post dry_run functionality"""
    print("Testing publish_post dry_run functionality...")
    
    # Create a test request with dry_run=True
    request = LinkedInPostRequest(
        text="Test post for Silver tier",
        dry_run=True
    )
    
    # Call the publish_post function
    response = await publish_post_impl(request)
    
    print(f"Publish post dry run response: {response.model_dump()}")
    
    # Verify that the response indicates success and has a dry_run post_id
    assert response.success == True
    assert response.post_id.startswith("dry_run_")
    assert response.url == "https://linkedin.com/dry-run-post"
    assert response.timestamp is not None
    assert response.error_message is None
    
    print("[PASS] Publish post dry_run test passed!")


async def test_publish_post_mock():
    """Test the publish_post mock functionality"""
    print("\nTesting publish_post mock functionality...")
    
    # Create a test request with dry_run=False
    request = LinkedInPostRequest(
        text="Test post for Silver tier",
        dry_run=False
    )
    
    # Call the publish_post function
    response = await publish_post_impl(request)
    
    print(f"Publish post mock response: {response.model_dump()}")
    
    # Verify that the response indicates success and has a mock post_id
    assert response.success == True
    assert response.post_id.startswith("mock_post_")
    assert response.url.startswith("https://linkedin.com/posts/")
    assert response.timestamp is not None
    assert response.error_message is None
    
    print("[PASS] Publish post mock test passed!")


async def test_connection_request_dry_run():
    """Test the send_connection_request dry_run functionality"""
    print("\nTesting send_connection_request dry_run functionality...")
    
    # Create a test request with dry_run=True
    request = ConnectionRequest(
        profile_url="https://linkedin.com/in/test-profile",
        dry_run=True
    )
    
    # Call the send_connection_request function
    response = await send_connection_request_impl(request)
    
    print(f"Connection request dry run response: {response.model_dump()}")
    
    # Verify that the response indicates success
    assert response.success == True
    assert response.timestamp is not None
    assert response.error_message is None
    
    print("[PASS] Connection request dry_run test passed!")


async def test_connection_request_mock():
    """Test the send_connection_request mock functionality"""
    print("\nTesting send_connection_request mock functionality...")
    
    # Create a test request with dry_run=False
    request = ConnectionRequest(
        profile_url="https://linkedin.com/in/test-profile",
        dry_run=False
    )
    
    # Call the send_connection_request function
    response = await send_connection_request_impl(request)
    
    print(f"Connection request mock response: {response.model_dump()}")
    
    # Verify that the response indicates success
    assert response.success == True
    assert response.timestamp is not None
    assert response.error_message is None
    
    print("[PASS] Connection request mock test passed!")


async def test_visibility_validation():
    """Test visibility validation"""
    print("\nTesting visibility validation...")
    
    # Test invalid visibility
    try:
        request = LinkedInPostRequest(
            text="Test post",
            visibility="INVALID_VISIBILITY"
        )
        print(f"Invalid visibility validation failed - this shouldn't happen")
    except Exception as e:
        print(f"[PASS] Visibility validation correctly caught: {e}")

    # Test valid visibility
    try:
        request = LinkedInPostRequest(
            text="Test post",
            visibility="CONNECTIONS_ONLY"
        )
        print(f"[PASS] Valid visibility accepted: {request.visibility}")
    except Exception as e:
        print(f"Valid visibility incorrectly rejected: {e}")


async def main():
    """Run all tests"""
    print("Running LinkedIn MCP tests...\n")
    
    await test_publish_post_dry_run()
    await test_publish_post_mock()
    await test_connection_request_dry_run()
    await test_connection_request_mock()
    await test_visibility_validation()
    
    print("\nAll tests completed!")


if __name__ == "__main__":
    asyncio.run(main())