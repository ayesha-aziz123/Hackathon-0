"""
Test script for browser_mcp server functionality
"""
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))

from mcp_servers.browser_mcp import WhatsAppMessageRequest, send_whatsapp_message_impl


async def test_dry_run():
    """Test the dry_run functionality"""
    print("Testing dry_run functionality...")
    
    # Create a test request with dry_run=True
    request = WhatsAppMessageRequest(
        recipient="+1234567890",
        message="Test message",
        dry_run=True
    )
    
    # Call the send_whatsapp_message function
    response = await send_whatsapp_message_impl(request)
    
    print(f"Dry run response: {response.model_dump()}")
    
    # Verify that the response indicates success and has a dry_run action_id
    assert response.success == True
    assert response.action_id.startswith("dry_run_")
    assert response.timestamp is not None
    assert response.error_message is None
    
    print("[PASS] Dry run test passed!")


async def test_phone_number_validation():
    """Test phone number validation"""
    print("\nTesting phone number validation...")
    
    # Test invalid phone number format
    try:
        request = WhatsAppMessageRequest(
            recipient="invalid-phone-number",
            message="Test message"
        )
        print(f"Invalid phone number validation failed - this shouldn't happen")
    except Exception as e:
        print(f"[PASS] Phone number validation correctly caught: {e}")

    # Test valid phone number format
    try:
        request = WhatsAppMessageRequest(
            recipient="+12345678901",
            message="Test message"
        )
        print(f"[PASS] Valid phone number accepted: {request.recipient}")
    except Exception as e:
        print(f"Valid phone number incorrectly rejected: {e}")


async def test_missing_credentials():
    """Test missing Twilio credentials"""
    print("\nTesting missing credentials handling...")
    
    # Temporarily unset Twilio environment variables to test error handling
    original_sid = os.environ.get('TWILIO_ACCOUNT_SID')
    original_token = os.environ.get('TWILIO_AUTH_TOKEN')
    original_from = os.environ.get('TWILIO_WHATSAPP_FROM')
    
    # Remove Twilio env vars temporarily
    if 'TWILIO_ACCOUNT_SID' in os.environ:
        del os.environ['TWILIO_ACCOUNT_SID']
    if 'TWILIO_AUTH_TOKEN' in os.environ:
        del os.environ['TWILIO_AUTH_TOKEN']
    if 'TWILIO_WHATSAPP_FROM' in os.environ:
        del os.environ['TWILIO_WHATSAPP_FROM']
    
    try:
        request = WhatsAppMessageRequest(
            recipient="+1234567890",
            message="Test message",
            dry_run=False  # Actually try to send
        )
        
        response = await send_whatsapp_message_impl(request)
        print(f"Missing credentials response: {response.model_dump()}")
        
        assert response.success == False
        assert "Missing required Twilio environment variables" in response.error_message
        print("[PASS] Missing credentials correctly handled!")
    finally:
        # Restore original environment variables
        if original_sid:
            os.environ['TWILIO_ACCOUNT_SID'] = original_sid
        if original_token:
            os.environ['TWILIO_AUTH_TOKEN'] = original_token
        if original_from:
            os.environ['TWILIO_WHATSAPP_FROM'] = original_from


async def main():
    """Run all tests"""
    print("Running browser_mcp tests...\n")
    
    await test_dry_run()
    await test_phone_number_validation()
    await test_missing_credentials()
    
    print("\nAll tests completed!")


if __name__ == "__main__":
    asyncio.run(main())