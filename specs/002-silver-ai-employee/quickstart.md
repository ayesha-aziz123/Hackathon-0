# Quickstart Guide: Silver Tier Personal AI Employee

## Overview
This guide provides step-by-step instructions to set up and run the Silver Tier Personal AI Employee with multi-channel monitoring and approval workflow.

## Prerequisites

### System Requirements
- Python 3.13+ installed
- Node.js and npm (for PM2)
- Access to Gmail account with API access
- LinkedIn account with appropriate permissions
- WhatsApp account for WhatsApp Web access
- Obsidian vault configured with required folder structure

### Installation Dependencies
```bash
# Install Python dependencies
pip install uv
uv pip install -r requirements.txt

# Install PM2 globally
npm install -g pm2

# Install Playwright browsers
playwright install chromium
```

## Configuration

### Environment Variables (.env file)
Create a `.env` file in the root directory with the following:

```env
# Gmail API Configuration
GMAIL_CLIENT_ID=your_gmail_client_id
GMAIL_CLIENT_SECRET=your_gmail_client_secret
GMAIL_REFRESH_TOKEN=your_gmail_refresh_token

# LinkedIn API Configuration
LINKEDIN_CLIENT_ID=your_linkedin_client_id
LINKEDIN_CLIENT_SECRET=your_linkedin_client_secret
LINKEDIN_ACCESS_TOKEN=your_linkedin_access_token

# Vault Configuration
VAULT_PATH=/path/to/your/obsidian/vault

# Security Settings
DRY_RUN=false  # Set to true for development/testing
LOG_LEVEL=INFO

# Retry Configuration
MAX_RETRY_ATTEMPTS=3
RETRY_INTERVAL_1=0      # Immediate
RETRY_INTERVAL_2=25     # 25 seconds
RETRY_INTERVAL_3=7200   # 2 hours
```

### Vault Folder Structure
Ensure your Obsidian vault has the following structure:

```
AI_Employee_Vault/
├── Inbox/
├── Needs_Action/
├── Pending_Approval/
├── Approved/
├── Rejected/
├── Done/
├── Failed/
├── Logs/
├── Plans/ (optional)
├── Dashboard.md
└── Company_Handbook.md
```

## Running the System

### 1. Start All Services with PM2
```bash
# Start all services using PM2
pm2 start ecosystem.config.js

# Check status
pm2 status

# View logs
pm2 logs
```

### 2. Manual Startup (Alternative)
If not using PM2, start components individually:

```bash
# Terminal 1: Start the orchestrator
python orchestrator/orchestrator.py

# Terminal 2: Start all watchers
python watchers/multi_watcher_runner.py

# Terminal 3: Start MCP servers
python mcp_servers/email_mcp.py &
python mcp_servers/linkedin_mcp.py &
python mcp_servers/browser_mcp.py &
```

### 3. Verify Components
Check that all components are running:
- Watchers should be monitoring their respective channels
- MCP servers should be listening for requests
- Orchestrator should be watching the /Approved/ folder

## Using the Approval Workflow

### 1. Action Detection
- Watchers detect new emails, WhatsApp messages, or LinkedIn notifications
- Action items appear in the `/Needs_Action/` folder within 2 minutes

### 2. Processing and Planning
- Claude Code processes action items using skills
- Plans may be created in the `/Plans/` folder
- Approval requests appear in `/Pending_Approval/` folder

### 3. Human Approval
To approve an action:
1. Move the file from `/Pending_Approval/` to `/Approved/`
2. The action will execute within 10 seconds

To reject an action:
1. Move the file from `/Pending_Approval/` to `/Rejected/`
2. The action will not be executed

### 4. Completion
- Successful actions move to `/Done/` folder
- Failed actions move to `/Failed/` folder with error details
- Audit logs are written to `/Logs/YYYY-MM-DD.json`

## MCP Server Endpoints

### Email MCP Server
- Endpoint: `POST /send_email`
- Input: JSON with `to`, `subject`, `body`
- Validates and sends emails through Gmail API

### LinkedIn MCP Server
- Endpoint: `POST /publish_post`
- Input: JSON with `title`, `content`, `hashtags`
- Publishes posts to LinkedIn profile

### Browser MCP Server
- Endpoint: `POST /automate_payment` or `POST /fill_form`
- Input: JSON with form data and target URL
- Automates web interactions using Playwright

## Troubleshooting

### Common Issues
1. **Watchers not detecting messages**: Check API credentials and permissions
2. **Actions not executing**: Verify orchestrator is running and watching /Approved/ folder
3. **Credential errors**: Ensure .env file is properly configured and credentials are valid
4. **WhatsApp session expired**: Restart WhatsApp watcher to re-authenticate

### Logs
- Application logs: Check PM2 logs with `pm2 logs`
- Audit logs: Located in `/Logs/YYYY-MM-DD.json` in the vault
- Error details: Included in failed action files in `/Failed/` folder

### Health Checks
- Monitor PM2 status: `pm2 status`
- Check vault folder permissions
- Verify API connectivity for each service

## Stopping the System

### With PM2
```bash
# Stop all services
pm2 stop ecosystem.config.js

# Or stop individual services
pm2 stop orchestrator
pm2 stop watchers
pm2 stop mcp_servers
```

### Manual Stop
Ctrl+C in each terminal where components are running, or use `pkill -f` for specific processes.

## Development Mode

For development, set `DRY_RUN=true` in your .env file to prevent actual execution of external actions while testing the workflow.