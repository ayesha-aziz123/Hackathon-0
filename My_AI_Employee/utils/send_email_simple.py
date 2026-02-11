"""
Simple Gmail Sender - MCP ke bina
"""

import os
import base64
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from pathlib import Path
from datetime import datetime

def send_email(to: str, subject: str, body: str, cc=None, bcc=None, attachments=None, dry_run=True):
    """
    Simple function to send email using existing token.json
    """
    try:
        token_path = "token.json"
        creds = Credentials.from_authorized_user_file(token_path, ['https://mail.google.com/'])
        
        service = build('gmail', 'v1', credentials=creds)

        if dry_run:
            print(f"🔹 [DRY RUN] Would send email to: {to}")
            print(f"Subject: {subject}")
            print(f"Body preview: {body[:100]}...")
            return {"success": True, "message": "Dry run successful", "dry_run": True}

        # Create message
        message = MIMEMultipart()
        message['to'] = to
        message['subject'] = subject
        if cc:
            message['cc'] = ', '.join(cc) if isinstance(cc, list) else cc
        if bcc:
            message['bcc'] = ', '.join(bcc) if isinstance(bcc, list) else bcc

        message.attach(MIMEText(body, 'plain'))

        # Attachments (agar chahiye to baad mein add kar sakte hain)

        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        
        sent = service.users().messages().send(
            userId="me", 
            body={'raw': raw_message}
        ).execute()

        print(f"✅ Email successfully sent! ID: {sent.get('id')}")
        return {"success": True, "message_id": sent.get('id'), "timestamp": datetime.now().isoformat()}

    except Exception as e:
        print(f"❌ Error sending email: {str(e)}")
        return {"success": False, "error": str(e)}


# ====================== Quick Test ======================
if __name__ == "__main__":
    result = send_email(
        to="yourtestemail@gmail.com", 
        subject="Test from AI Employee (No MCP)",
        body="Hello,\n\nYeh AI Employee se direct Python function se bheja gaya email hai.\n\nBest regards,\nAI Employee",
        dry_run=True   # ← Pehle True rakho, phir False kar ke real test karna
    )
    print(result)