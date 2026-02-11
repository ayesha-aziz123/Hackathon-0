# Email Configuration Guide for AI Employee

This guide explains how to configure email functionality in the AI Employee system using either Gmail API or SMTP.

## Overview

The AI Employee system supports two methods for sending emails:
1. **Gmail API** (primary method) - Uses Google's official API with OAuth2 authentication
2. **SMTP** (fallback method) - Uses standard SMTP protocol with username/password

Both methods are implemented in the `email_mcp.py` server and automatically fall back from Gmail API to SMTP if the primary method fails.

## Method 1: Gmail API Configuration

### Step 1: Set up Google Cloud Project and Credentials

1. Go to the [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Gmail API for your project:
   - Navigate to "APIs & Services" → "Library"
   - Search for "Gmail API" and click on it
   - Click "Enable"
4. Create OAuth2 credentials:
   - Go to "APIs & Services" → "Credentials"
   - Click "Create Credentials" → "OAuth 2.0 Client IDs"
   - Select "Desktop application" as the application type
   - Name your credential (e.g., "AI Employee Gmail Access")
   - Download the credentials JSON file
5. Rename the downloaded file to `credentials.json` and place it in your project root directory

### Step 2: Configure Environment Variables

Create or update your `.env` file with the following:

```env
# Gmail API Configuration
GMAIL_CREDENTIALS_PATH=credentials.json
GMAIL_TOKEN_PATH=token.json
```

### Step 3: First-Time Authorization

When you first run the email MCP server, it will open a browser window asking you to:
1. Sign in to your Google account
2. Grant permission for the application to send emails on your behalf
3. The access token will be saved to `token.json` for future use

## Method 2: SMTP Configuration

### Step 1: Configure SMTP Settings

Add the following to your `.env` file:

```env
# SMTP Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
```

### Step 2: Set Up App Password (for Gmail)

If using Gmail SMTP:
1. Enable 2-factor authentication on your Google account
2. Go to Google Account settings → Security → 2-Step Verification → App passwords
3. Generate a new app password for "Mail"
4. Use this app password in the `SMTP_PASSWORD` field (not your regular Google password)

### Alternative SMTP Providers

For other email providers, adjust the settings accordingly:

**Outlook/Hotmail:**
```
SMTP_SERVER=smtp-mail.outlook.com
SMTP_PORT=587
```

**Yahoo:**
```
SMTP_SERVER=smtp.mail.yahoo.com
SMTP_PORT=587
```

## Complete .env Configuration

Here's a complete example of your `.env` file with email configuration:

```env
# Basic AI Employee Configuration
VAULT_PATH=AI_Employee_Vault
WATCH_FOLDER=./watch_folder
LOG_LEVEL=INFO

# Gmail API Configuration (Primary method)
GMAIL_CREDENTIALS_PATH=credentials.json
GMAIL_TOKEN_PATH=token.json

# SMTP Configuration (Fallback method)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password

# Email MCP Server Configuration
EMAIL_MCP_PORT=8000
```

## Starting the Email MCP Server

Once configured, start the email MCP server:

```bash
cd My_AI_Employee
python -m mcp_servers.email_mcp
```

The server will start on `http://localhost:8000` and listen for email requests.

## Testing Email Functionality

Use the test script to verify your configuration:

```bash
python test_email_sending.py
```

The script offers two options:
1. **Dry run test** - Simulates sending without actually sending (safe for testing)
2. **Actual email** - Sends a real email if properly configured

## Troubleshooting

### Common Gmail API Issues:
- **"Access not configured"**: Make sure you've enabled the Gmail API in Google Cloud Console
- **"Invalid grant"**: Delete `token.json` and re-authorize
- **"Scope not granted"**: Ensure your OAuth2 credentials have the `gmail.send` scope

### Common SMTP Issues:
- **Authentication failed**: Verify your username/password or app password
- **Connection refused**: Check your SMTP server and port settings
- **Relay access denied**: Some providers restrict sending to non-account addresses

### Debugging Tips:
- Check that all required environment variables are set
- Verify that `credentials.json` exists and is valid JSON
- Ensure your firewall isn't blocking the SMTP port
- For Gmail, make sure less secure app access is enabled (if not using app passwords)

## Security Best Practices

1. **Never commit credentials** - Ensure `credentials.json`, `token.json`, and `.env` are in your `.gitignore`
2. **Use app passwords** - For Gmail, use app-specific passwords instead of your main account password
3. **Restrict permissions** - Grant only the minimum required permissions (send emails only)
4. **Monitor usage** - Keep track of emails sent to detect unauthorized usage

## Environment Variables Reference

| Variable | Purpose | Default | Required |
|----------|---------|---------|----------|
| `GMAIL_CREDENTIALS_PATH` | Path to Gmail API credentials file | `credentials.json` | For Gmail API |
| `GMAIL_TOKEN_PATH` | Path to Gmail API token file | `token.json` | For Gmail API |
| `SMTP_SERVER` | SMTP server hostname | `smtp.gmail.com` | For SMTP |
| `SMTP_PORT` | SMTP server port | `587` | For SMTP |
| `SMTP_USERNAME` | SMTP username | None | For SMTP |
| `SMTP_PASSWORD` | SMTP password | None | For SMTP |
| `EMAIL_MCP_PORT` | Port for email MCP server | `8000` | Optional |