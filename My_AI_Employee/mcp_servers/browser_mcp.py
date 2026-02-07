"""
Browser MCP Server - FastMCP server for WhatsApp messaging via Twilio API
"""
import os
import re
from datetime import datetime
from typing import Dict, Any, Optional
from fastmcp import FastMCP
from pydantic import BaseModel, Field, field_validator
from .common.sanitizer import sanitize_api_request, sanitize_api_response
from .common.retry import retry_async, API_RETRY_HANDLER


class WhatsAppMessageRequest(BaseModel):
    """Request model for sending WhatsApp messages"""
    recipient: str = Field(..., description="Phone number to send message to (in E.164 format)")
    message: str = Field(..., description="Message content to send")
    dry_run: bool = Field(default=False, description="Whether to simulate sending without actually sending")

    @field_validator('recipient')
    @classmethod
    def validate_phone_number(cls, v):
        """Validate phone number format (E.164 format)"""
        # E.164 format: + followed by 1-15 digits
        phone_pattern = r'^\+\d{1,15}$'
        if not re.match(phone_pattern, v):
            raise ValueError(f'Invalid phone number format: {v}. Must be in E.164 format (+ followed by 1-15 digits)')
        return v


class PaymentAutomationRequest(BaseModel):
    """Request model for automating payment forms (stub for future implementation)"""
    url: str = Field(..., description="URL of the payment page")
    payment_data: dict = Field(..., description="Payment information including card details")
    credentials: Optional[dict] = Field(default={}, description="Login credentials if required")
    session_timeout: Optional[int] = Field(default=60, description="Maximum time to wait for page operations (seconds)")
    dry_run: bool = Field(default=False, description="Whether to simulate payment without actually processing")


class FormAutomationRequest(BaseModel):
    """Request model for filling and submitting web forms (stub for future implementation)"""
    url: str = Field(..., description="URL of the form page")
    form_data: dict = Field(..., description="Key-value pairs for form fields")
    credentials: Optional[dict] = Field(default={}, description="Login credentials if required")
    session_timeout: Optional[int] = Field(default=60, description="Maximum time to wait for page operations (seconds)")
    dry_run: bool = Field(default=False, description="Whether to simulate form submission without actually submitting")


class BrowserActionResponse(BaseModel):
    """Response model for browser actions"""
    success: bool
    action_id: Optional[str] = None
    timestamp: str
    result_details: Optional[dict] = None
    error_message: Optional[str] = None


class PaymentAutomationResponse(BaseModel):
    """Response model for payment automation"""
    success: bool
    transaction_id: Optional[str] = None
    timestamp: str
    confirmation_url: Optional[str] = None
    receipt_details: Optional[dict] = None
    error_message: Optional[str] = None


class Error(BaseModel):
    """Error response model"""
    error: str
    message: str


app = FastMCP(
    name="Browser MCP Server",
    instructions="FastMCP server for WhatsApp messaging via Twilio API",
    version="1.0.0"
)


async def send_whatsapp_message_impl(request: WhatsAppMessageRequest) -> BrowserActionResponse:
    """
    Send a WhatsApp message via Twilio API
    
    This endpoint sends a WhatsApp message using the Twilio API. It validates the phone number
    format, loads Twilio credentials from environment variables, and sends the message.
    It includes proper error handling and credential sanitization for security.
    
    Args:
        request: WhatsAppMessageRequest containing recipient phone number and message
        
    Returns:
        BrowserActionResponse with success status, action ID, timestamp, and optional error message
    """
    try:
        # Sanitize the request for logging
        sanitized_request = sanitize_api_request(request.model_dump())

        print(f"Processing WhatsApp message request: {sanitized_request['recipient']}")

        if request.dry_run:
            print(f"[DRY RUN] Would send WhatsApp message to: {request.recipient}")
            return BrowserActionResponse(
                success=True,
                action_id=f"dry_run_{int(datetime.now().timestamp())}",
                timestamp=datetime.now().isoformat(),
                result_details={"message": "DRY RUN - Message not sent"}
            )

        # Load Twilio credentials from environment
        account_sid = os.getenv('TWILIO_ACCOUNT_SID')
        auth_token = os.getenv('TWILIO_AUTH_TOKEN')
        whatsapp_from = os.getenv('TWILIO_WHATSAPP_FROM')

        # Validate credentials
        if not account_sid or not auth_token or not whatsapp_from:
            missing_vars = []
            if not account_sid:
                missing_vars.append('TWILIO_ACCOUNT_SID')
            if not auth_token:
                missing_vars.append('TWILIO_AUTH_TOKEN')
            if not whatsapp_from:
                missing_vars.append('TWILIO_WHATSAPP_FROM')
            
            error_msg = f"Missing required Twilio environment variables: {', '.join(missing_vars)}"
            print(error_msg)
            return BrowserActionResponse(
                success=False,
                timestamp=datetime.now().isoformat(),
                error_message=error_msg
            )

        # Send WhatsApp message via Twilio API
        success, result = await send_whatsapp_message_via_twilio(
            account_sid, auth_token, whatsapp_from, request.recipient, request.message
        )

        if success:
            return BrowserActionResponse(
                success=True,
                action_id=result.get('action_id'),
                timestamp=datetime.now().isoformat(),
                result_details=result.get('details')
            )
        else:
            return BrowserActionResponse(
                success=False,
                timestamp=datetime.now().isoformat(),
                error_message=str(result)
            )

    except ValueError as ve:
        # Handle validation errors (invalid phone number format)
        error_msg = f"Validation error in send_whatsapp_message: {str(ve)}"
        print(error_msg)
        return BrowserActionResponse(
            success=False,
            timestamp=datetime.now().isoformat(),
            error_message=error_msg
        )
    except Exception as e:
        # Handle unexpected errors
        error_msg = f"Unexpected error in send_whatsapp_message: {str(e)}"
        print(error_msg)
        return BrowserActionResponse(
            success=False,
            timestamp=datetime.now().isoformat(),
            error_message=error_msg
        )


@app.tool(
    name="send_whatsapp_message",
    description="Send a WhatsApp message via Twilio API"
)
async def send_whatsapp_message(request: WhatsAppMessageRequest) -> BrowserActionResponse:
    """
    Wrapper function for the FastMCP tool registration
    """
    return await send_whatsapp_message_impl(request)


async def automate_payment_impl(request: PaymentAutomationRequest) -> PaymentAutomationResponse:
    """
    Stub implementation for payment automation (to be implemented in Gold tier)
    
    This function currently returns a 'not implemented' response. It will be fully
    implemented in the Gold tier with proper payment processing capabilities.
    
    Args:
        request: PaymentAutomationRequest containing payment details
        
    Returns:
        PaymentAutomationResponse indicating that the feature is not implemented
    """
    print(f"[STUB] Payment automation requested for: {request.url}")
    
    return PaymentAutomationResponse(
        success=False,
        transaction_id=None,
        timestamp=datetime.now().isoformat(),
        confirmation_url=None,
        receipt_details=None,
        error_message="Payment automation not implemented yet. This feature will be available in the Gold tier."
    )


@app.tool(
    name="automate_payment",
    description="Automate a payment form submission (stub for future implementation)"
)
async def automate_payment(request: PaymentAutomationRequest) -> PaymentAutomationResponse:
    """
    Wrapper function for the FastMCP tool registration
    """
    return await automate_payment_impl(request)


async def fill_form_impl(request: FormAutomationRequest) -> BrowserActionResponse:
    """
    Stub implementation for form filling (to be implemented in Gold tier)
    
    This function currently returns a 'not implemented' response. It will be fully
    implemented in the Gold tier with proper form filling capabilities.
    
    Args:
        request: FormAutomationRequest containing form details
        
    Returns:
        BrowserActionResponse indicating that the feature is not implemented
    """
    print(f"[STUB] Form filling requested for: {request.url}")
    
    return BrowserActionResponse(
        success=False,
        action_id=None,
        timestamp=datetime.now().isoformat(),
        result_details=None,
        error_message="Form filling not implemented yet. This feature will be available in the Gold tier."
    )


@app.tool(
    name="fill_form",
    description="Fill and submit a web form (stub for future implementation)"
)
async def fill_form(request: FormAutomationRequest) -> BrowserActionResponse:
    """
    Wrapper function for the FastMCP tool registration
    """
    return await fill_form_impl(request)


async def send_whatsapp_message_via_twilio(
    account_sid: str, 
    auth_token: str, 
    whatsapp_from: str, 
    recipient: str, 
    message: str
) -> tuple[bool, Any]:
    """
    Send WhatsApp message using Twilio API with proper error handling and credential sanitization
    
    This function handles the actual communication with the Twilio API to send WhatsApp messages.
    It includes retry logic for network operations and proper error handling for various failure modes.
    
    Args:
        account_sid: Twilio Account SID
        auth_token: Twilio Auth Token
        whatsapp_from: WhatsApp sender number in format 'whatsapp:+1234567890'
        recipient: Recipient phone number in E.164 format
        message: Message content to send
        
    Returns:
        Tuple of (success: bool, result: Any) where result contains action_id and details on success
        or error message on failure
    """
    try:
        # Import Twilio client
        from twilio.rest import Client
        from twilio.base.exceptions import TwilioRestException
        
        # Create Twilio client
        client = Client(account_sid, auth_token)
        
        # Format recipient number for WhatsApp
        whatsapp_recipient = f"whatsapp:{recipient}"
        whatsapp_sender = whatsapp_from if whatsapp_from.startswith('whatsapp:') else f"whatsapp:{whatsapp_from}"
        
        # Use retry mechanism for network operations
        success, result, exception = await API_RETRY_HANDLER.execute_with_retry_async(
            execute_twilio_send,
            client,
            whatsapp_sender,
            whatsapp_recipient,
            message
        )
        
        if success:
            message_sid = result.sid
            action_id = f"twilio_{message_sid}"
            
            print(f"WhatsApp message sent successfully via Twilio with ID: {action_id}")
            return True, {
                "action_id": action_id,
                "details": {
                    "recipient": recipient,
                    "message_sent": True,
                    "message_sid": message_sid
                }
            }
        else:
            error_msg = f"Twilio operation failed after retries: {exception}"
            print(error_msg)
            return False, error_msg

    except ImportError:
        error_msg = "Twilio library not available. Install with 'pip install twilio'"
        print(error_msg)
        return False, error_msg

    except Exception as e:
        error_msg = f"Error sending WhatsApp message via Twilio: {str(e)}"
        print(error_msg)
        return False, error_msg


async def execute_twilio_send(client, whatsapp_sender: str, whatsapp_recipient: str, message: str):
    """
    Execute the actual Twilio send operation
    
    This function performs the actual API call to Twilio, separated from the main function
    to allow for proper retry handling.
    
    Args:
        client: Twilio client instance
        whatsapp_sender: WhatsApp sender number
        whatsapp_recipient: WhatsApp recipient number
        message: Message content to send
        
    Returns:
        Twilio message object on success
    """
    # Send the WhatsApp message
    twilio_message = client.messages.create(
        from_=whatsapp_sender,
        body=message,
        to=whatsapp_recipient
    )
    
    return twilio_message


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv('BROWSER_MCP_PORT', '8002'))
    print(f"Starting Browser MCP Server on port {port}")

    uvicorn.run(
        "mcp_servers.browser_mcp:app",
        host="0.0.0.0",
        port=port,
        reload=False
    )