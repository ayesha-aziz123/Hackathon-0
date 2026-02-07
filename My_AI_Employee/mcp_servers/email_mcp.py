"""
Email MCP Server - FastMCP server for sending emails via Gmail API with SMTP fallback
"""
import os
import sys
import json
import re
import mimetypes
import ssl
from datetime import datetime
from typing import Dict, Any, Optional, List
from pathlib import Path
from fastmcp import FastMCP
from pydantic import BaseModel, Field
from pydantic.functional_validators import field_validator
from .common.sanitizer import sanitize_api_request, sanitize_api_response
from .common.auth import get_gmail_oauth_manager
from .common.retry import retry_async, API_RETRY_HANDLER


class EmailRequest(BaseModel):
    """Request model for sending emails"""
    to: str = Field(..., description="Recipient email address")
    subject: str = Field(..., description="Email subject")
    body: str = Field(..., description="Email body content")
    cc: Optional[List[str]] = Field(default=[], description="CC recipients")
    bcc: Optional[List[str]] = Field(default=[], description="BCC recipients")
    attachments: Optional[List[str]] = Field(default=[], description="File paths for attachments")
    dry_run: bool = Field(default=False, description="Whether to simulate sending without actually sending")

    @field_validator('to', 'cc', 'bcc')
    @classmethod
    def validate_email_format(cls, v):
        """Validate email address format"""
        if v:
            if isinstance(v, str):
                # Single email address
                email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
                if not re.match(email_pattern, v):
                    raise ValueError(f'Invalid email address: {v}')
            elif isinstance(v, list):
                # List of email addresses
                email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
                for email in v:
                    if not re.match(email_pattern, email):
                        raise ValueError(f'Invalid email address: {email}')
        return v

    @field_validator('attachments', mode='before')
    @classmethod
    def validate_attachments(cls, v):
        """Validate attachment file paths exist"""
        if v:
            for attachment_path in v:
                path = Path(attachment_path)
                if not path.exists():
                    raise ValueError(f'Attachment file not found: {attachment_path}')
                if not path.is_file():
                    raise ValueError(f'Attachment path is not a file: {attachment_path}')
        return v


class EmailResponse(BaseModel):
    """Response model for email sending"""
    success: bool
    message_id: Optional[str] = None
    timestamp: str
    error_message: Optional[str] = None


class Error(BaseModel):
    """Error response model"""
    error: str
    message: str


app = FastMCP(
    name="Email MCP Server",
    instructions="FastMCP server for sending emails via Gmail API with SMTP fallback",
    version="1.0.0"
)


async def send_email_impl(request: EmailRequest) -> EmailResponse:
    """
    Send an email via Gmail API with SMTP fallback
    
    This endpoint sends an email using the Gmail API. If the Gmail API is unavailable
    or fails, it falls back to SMTP. The endpoint supports attachments, CC, BCC,
    and dry-run mode for testing.
    
    Args:
        request: EmailRequest containing recipient, subject, body, and optional fields
        
    Returns:
        EmailResponse with success status, message ID, timestamp, and optional error message
    """
    try:
        # Sanitize the request for logging
        sanitized_request = sanitize_api_request(request.model_dump())
        
        print(f"Processing email request: {sanitized_request['to']} - {sanitized_request['subject']}")

        if request.dry_run:
            print(f"[DRY RUN] Would send email to: {request.to}")
            return EmailResponse(
                success=True,
                message_id=f"dry_run_{int(datetime.now().timestamp())}",
                timestamp=datetime.now().isoformat()
            )

        # Attempt to send email via Gmail API first
        success, result = await send_email_via_gmail(request)

        if success:
            return EmailResponse(
                success=True,
                message_id=result.get('message_id'),
                timestamp=datetime.now().isoformat()
            )
        else:
            # Gmail API failed, try SMTP fallback
            print(f"Gmail API failed: {result}. Attempting SMTP fallback...")
            success, result = await send_email_via_smtp(request)
            
            if success:
                return EmailResponse(
                    success=True,
                    message_id=result.get('message_id'),
                    timestamp=datetime.now().isoformat()
                )
            else:
                return EmailResponse(
                    success=False,
                    timestamp=datetime.now().isoformat(),
                    error_message=f"Gmail API and SMTP both failed. Gmail error: {result}"
                )

    except ValueError as ve:
        # Handle validation errors (invalid email format, missing attachments, etc.)
        error_msg = f"Validation error in send_email: {str(ve)}"
        print(error_msg)
        return EmailResponse(
            success=False,
            timestamp=datetime.now().isoformat(),
            error_message=error_msg
        )
    except Exception as e:
        # Handle unexpected errors
        error_msg = f"Unexpected error in send_email: {str(e)}"
        print(error_msg)
        return EmailResponse(
            success=False,
            timestamp=datetime.now().isoformat(),
            error_message=error_msg
        )


@app.tool(
    name="send_email",
    description="Send an email via Gmail API with SMTP fallback"
)
async def send_email(request: EmailRequest) -> EmailResponse:
    """
    Wrapper function for the FastMCP tool registration
    """
    return await send_email_impl(request)


async def send_email_via_gmail(request: EmailRequest) -> tuple[bool, Any]:
    """
    Send email using Gmail API with proper credential handling and error management
    
    This function creates and sends an email using the Gmail API. It handles credential
    management, message construction with attachments, and proper error reporting.
    
    Args:
        request: EmailRequest object containing email details
        
    Returns:
        Tuple of (success: bool, result: Any) where result contains message_id on success
        or error message on failure
    """
    try:
        # Import here to avoid requiring Gmail dependencies if not needed
        import base64
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        from email.mime.base import MIMEBase
        from email import encoders
        import google.auth
        from google.auth.transport.requests import Request
        from googleapiclient.discovery import build
        from google.oauth2.credentials import Credentials
        
        # Check if credentials exist
        credentials_path = os.getenv('GMAIL_CREDENTIALS_PATH', 'credentials.json')
        token_path = os.getenv('GMAIL_TOKEN_PATH', 'token.json')
        
        creds = None
        
        # Load existing token if available
        if os.path.exists(token_path):
            try:
                creds = Credentials.from_authorized_user_file(token_path, ['https://www.googleapis.com/auth/gmail.send'])
            except Exception as e:
                print(f"Could not load existing token: {e}")
        
        # If there are no (valid) credentials available, let the user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                    # Save the refreshed credentials
                    with open(token_path, 'w') as token:
                        token.write(creds.to_json())
                except Exception as e:
                    print(f"Could not refresh credentials: {e}")
                    # If refresh fails, try to get new credentials
                    creds = None
            
            if not creds:
                # Try to get credentials from the file
                if os.path.exists(credentials_path):
                    try:
                        from google.auth.transport.requests import Request
                        from google.oauth2.service_account import Credentials as ServiceCredentials
                        
                        # Try to load service account credentials
                        service_creds = ServiceCredentials.from_service_account_file(
                            credentials_path,
                            scopes=['https://www.googleapis.com/auth/gmail.send']
                        )
                        
                        # Use service account credentials
                        service_creds.refresh(Request())
                        creds = service_creds
                    except Exception as e:
                        print(f"Service account credentials failed: {e}")
                        
                        # Try to use application default credentials
                        try:
                            creds, project = google.auth.default(scopes=['https://www.googleapis.com/auth/gmail.send'])
                        except Exception as e2:
                            print(f"Application default credentials failed: {e2}")
                            return False, f"No valid Gmail credentials available: {e}"
                else:
                    return False, f"Credential file not found: {credentials_path}"
        
        # Build the Gmail service
        service = build('gmail', 'v1', credentials=creds)
        
        # Create message
        message = MIMEMultipart()
        message['to'] = request.to
        message['subject'] = request.subject
        
        # Add CC and BCC if present
        if request.cc:
            message['cc'] = ', '.join(request.cc)
        if request.bcc:
            # Note: BCC is not added to headers to preserve privacy
            pass
        
        # Add body
        message.attach(MIMEText(request.body, 'plain'))
        
        # Add attachments if any
        for attachment_path in request.attachments or []:
            path = Path(attachment_path)
            if path.exists() and path.is_file():
                # Guess the content type based on the file's extension
                ctype, encoding = mimetypes.guess_type(str(path))
                if ctype is None or encoding is not None:
                    ctype = 'application/octet-stream'
                
                maintype, subtype = ctype.split('/', 1)
                
                with open(path, 'rb') as fp:
                    attachment = MIMEBase(maintype, subtype)
                    attachment.set_payload(fp.read())
                    encoders.encode_base64(attachment)
                
                attachment.add_header(
                    'Content-Disposition',
                    f'attachment; filename="{path.name}"'
                )
                message.attach(attachment)
        
        # Encode the message
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
        
        # Prepare the message for sending
        message_body = {
            'raw': raw_message
        }
        
        # Determine recipients
        recipients = [request.to]
        if request.cc:
            recipients.extend(request.cc)
        if request.bcc:
            recipients.extend(request.bcc)
        
        # Validate all email addresses
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        for recipient in recipients:
            if not re.match(email_pattern, recipient):
                return False, f"Invalid email address: {recipient}"
        
        # Send the email
        sent_message = service.users().messages().send(
            userId="me",
            body=message_body
        ).execute()
        
        message_id = sent_message.get('id')
        print(f"Email sent successfully via Gmail API with ID: {message_id}")
        
        return True, {"message_id": message_id}

    except ImportError as e:
        # Gmail API libraries not available, fall back to SMTP
        print(f"Gmail API libraries not available: {e}, attempting SMTP fallback...")
        return False, f"Gmail API libraries not available: {e}"
    
    except FileNotFoundError as e:
        error_msg = f"Credential file not found: {e}"
        print(error_msg)
        return False, error_msg
    
    except Exception as e:
        error_msg = f"Error sending email via Gmail API: {str(e)}"
        print(error_msg)
        return False, error_msg


async def send_email_via_smtp(request: EmailRequest) -> tuple[bool, Any]:
    """
    Send email using SMTP as fallback mechanism
    
    This function serves as a fallback when the Gmail API is unavailable. It sends
    emails using standard SMTP protocol with TLS encryption.
    
    Args:
        request: EmailRequest object containing email details
        
    Returns:
        Tuple of (success: bool, result: Any) where result contains message_id on success
        or error message on failure
    """
    try:
        import smtplib
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        import ssl
        
        # Get SMTP settings from environment
        smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        smtp_port = int(os.getenv('SMTP_PORT', '587'))
        smtp_username = os.getenv('SMTP_USERNAME')
        smtp_password = os.getenv('SMTP_PASSWORD')
        
        # Validate that required SMTP credentials are present
        if not smtp_username or not smtp_password:
            return False, "SMTP credentials not configured. Please set SMTP_USERNAME and SMTP_PASSWORD environment variables."
        
        # Validate email addresses
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, request.to):
            return False, f"Invalid recipient email address: {request.to}"
        
        for cc_addr in request.cc or []:
            if not re.match(email_pattern, cc_addr):
                return False, f"Invalid CC email address: {cc_addr}"
        
        for bcc_addr in request.bcc or []:
            if not re.match(email_pattern, bcc_addr):
                return False, f"Invalid BCC email address: {bcc_addr}"
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = smtp_username
        msg['To'] = request.to
        msg['Subject'] = request.subject
        
        if request.cc:
            msg['Cc'] = ', '.join(request.cc)
        
        # Add body
        msg.attach(MIMEText(request.body, 'plain'))
        
        # Add attachments if any
        for attachment_path in request.attachments or []:
            path = Path(attachment_path)
            if path.exists() and path.is_file():
                # Guess the content type based on the file's extension
                ctype, encoding = mimetypes.guess_type(str(path))
                if ctype is None or encoding is not None:
                    ctype = 'application/octet-stream'
                
                maintype, subtype = ctype.split('/', 1)
                
                with open(path, 'rb') as fp:
                    attachment = MIMEBase(maintype, subtype)
                    attachment.set_payload(fp.read())
                    encoders.encode_base64(attachment)
                
                attachment.add_header(
                    'Content-Disposition',
                    f'attachment; filename="{path.name}"'
                )
                msg.attach(attachment)
        
        # Prepare recipients list
        recipients = [request.to]
        if request.cc:
            recipients.extend(request.cc)
        if request.bcc:
            recipients.extend(request.bcc)
        
        # Create secure connection and send email
        context = ssl.create_default_context()
        
        # Use retry mechanism for network operations
        success, result, exception = await API_RETRY_HANDLER.execute_with_retry_async(
            execute_smtp_send,
            smtp_server, 
            smtp_port, 
            smtp_username, 
            smtp_password, 
            msg, 
            recipients,
            context
        )
        
        if success:
            message_id = result
            print(f"Email sent successfully via SMTP with ID: {message_id}")
            return True, {"message_id": message_id}
        else:
            return False, f"SMTP operation failed after retries: {exception}"

    except Exception as e:
        error_msg = f"Error sending email via SMTP: {str(e)}"
        print(error_msg)
        return False, error_msg


async def execute_smtp_send(smtp_server: str, smtp_port: int, smtp_username: str, 
                           smtp_password: str, msg: Any, recipients: List[str], context: ssl.SSLContext) -> str:
    """
    Execute the actual SMTP send operation
    
    This function performs the actual SMTP connection and email sending, separated
    from the main function to allow for proper retry handling.
    
    Args:
        smtp_server: SMTP server hostname
        smtp_port: SMTP server port
        smtp_username: SMTP username
        smtp_password: SMTP password
        msg: Email message object
        recipients: List of recipient email addresses
        context: SSL context for secure connection
        
    Returns:
        Message ID string on success
    """
    with smtplib.SMTP(smtp_server, smtp_port) as server:
        server.starttls(context=context)  # Enable encryption
        server.login(smtp_username, smtp_password)
        server.send_message(msg, to_addrs=recipients)
    
    # Generate a unique message ID for the sent email
    message_id = f"smtp_msg_{int(datetime.now().timestamp())}_{hash(str(recipients)) % 10000:04d}"
    return message_id


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv('EMAIL_MCP_PORT', '8000'))
    print(f"Starting Email MCP Server on port {port}")

    uvicorn.run(
        "mcp_servers.email_mcp:app",
        host="0.0.0.0",
        port=port,
        reload=False
    )