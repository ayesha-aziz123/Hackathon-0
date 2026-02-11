#!/usr/bin/env python3
"""
Test script for email sending functionality in the AI Employee system.

This script allows you to test email sending using either:
1. Gmail API (requires OAuth2 credentials)
2. SMTP (requires SMTP server credentials)
"""

import asyncio
import os
import sys
from pathlib import Path

# Add the My_AI_Employee directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'My_AI_Employee'))

from My_AI_Employee.mcp_servers.email_mcp import send_email_impl, EmailRequest


def create_test_email_config():
    """Create a sample .env file with email configuration options."""
    
    env_content = """# Email Configuration for AI Employee
VAULT_PATH=AI_Employee_Vault
WATCH_FOLDER=./watch_folder
LOG_LEVEL=INFO

# Gmail API Configuration (for Gmail API method)
GMAIL_CREDENTIALS_PATH=credentials.json
GMAIL_TOKEN_PATH=token.json

# SMTP Configuration (for SMTP fallback method)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=moizaman3623@gmail.com
SMTP_PASSWORD=your_app_password

# Email MCP Server Configuration
EMAIL_MCP_PORT=8000
"""
    
    with open('.env', 'w') as f:
        f.write(env_content)
    
    print("Created sample .env file with email configuration options")
    print("\nTo use Gmail API:")
    print("- Follow Google's guide to create OAuth2 credentials")
    print("- Download credentials.json and place it in the project root")
    print("- The first run will open a browser for authorization")
    
    print("\nTo use SMTP:")
    print("- Set your SMTP server details in the .env file")
    print("- For Gmail, use app passwords (not regular password)")


async def test_email_sending(to_email: str, subject: str, body: str, dry_run: bool = True):
    """
    Test email sending functionality
    
    Args:
        to_email: Recipient email address
        subject: Email subject
        body: Email body content
        dry_run: If True, simulates sending without actually sending
    """
    print(f"Testing email sending...")
    print(f"To: {to_email}")
    print(f"Subject: {subject}")
    print(f"Dry run: {dry_run}")
    
    # Create email request
    email_request = EmailRequest(
        to=to_email,
        subject=subject,
        body=body,
        dry_run=dry_run
    )
    
    # Send the email
    response = await send_email_impl(email_request)
    
    print(f"\nResponse: {response.model_dump()}")
    
    return response


def main():
    print("AI Employee - Email Sending Test Script")
    print("=" * 50)
    
    # Create sample config if it doesn't exist
    if not Path('.env').exists():
        print("Creating sample .env configuration file...")
        create_test_email_config()
    
    print("\nOptions:")
    print("1. Perform dry run test (simulates sending without actually sending)")
    print("2. Send actual email (requires proper configuration)")
    print("3. Exit")
    
    choice = input("\nEnter your choice (1-3): ").strip()
    
    if choice == '1':
        # Dry run test
        print("\nPerforming dry run test...")
        
        test_recipient = "test@example.com"
        test_subject = "Test Email from AI Employee"
        test_body = """This is a test email from the AI Employee system.
        
This email is being sent as a dry run, meaning it will not actually be delivered.
        
Features tested:
- Email validation
- Request processing
- Response handling
        
To send an actual email, configure your credentials and run with option 2."""
        
        asyncio.run(test_email_sending(
            to_email=test_recipient,
            subject=test_subject,
            body=test_body,
            dry_run=True
        ))
        
    elif choice == '2':
        # Actual email sending
        recipient = input("\nEnter recipient email address: ").strip()
        subject = input("Enter email subject: ").strip()
        body = input("Enter email body: ").strip()
        
        print(f"\nAbout to send email to: {recipient}")
        print(f"Subject: {subject}")
        print(f"Body: {body[:100]}{'...' if len(body) > 100 else ''}")
        print("\nWARNING: This will send an actual email if credentials are configured correctly.")
        confirm = input("Are you sure you want to proceed? (yes/no): ").strip().lower()
        
        if confirm == 'yes':
            asyncio.run(test_email_sending(
                to_email=recipient,
                subject=subject,
                body=body,
                dry_run=False
            ))
        else:
            print("Email sending cancelled.")
            
    elif choice == '3':
        print("Exiting...")
        return
    else:
        print("Invalid choice. Exiting...")


if __name__ == "__main__":
    main()