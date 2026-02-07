# Silver Tier Personal AI Employee

Silver Tier Personal AI Employee that monitors multiple communication channels (Gmail, WhatsApp, LinkedIn), reasons about required actions using Claude Code with existing skills, routes external actions through Human-in-the-Loop (HITL) approval workflow, and executes approved actions via FastMCP servers. Architecture follows four layers: Perception (watchers), Reasoning (Claude Code + skills), Action (MCP servers), and Orchestration (orchestrator.py + PM2).

## Features

- **Multi-channel Monitoring**: Watches Gmail, WhatsApp, and LinkedIn for new communications
- **Human-in-the-Loop Approval**: All external actions require human approval
- **Secure Execution**: Actions executed via FastMCP servers after approval
- **Audit Logging**: Comprehensive logging of all actions with credential sanitization
- **Graceful Degradation**: System continues to function when individual components fail
- **Retry Logic**: Automatic retry with exponential backoff for failed actions

## Architecture

The system follows a four-layer architecture:

1. **Perception Layer**: Watchers monitor communication channels
2. **Reasoning Layer**: Claude Code processes items using existing skills
3. **Action Layer**: MCP servers execute approved actions
4. **Orchestration Layer**: Orchestrator coordinates the workflow

## Setup

### Prerequisites

- Python 3.13+
- Node.js and npm (for PM2)
- Playwright browser dependencies
- Access to Gmail, LinkedIn, and WhatsApp accounts

### Installation

1. Install Python dependencies:
   ```bash
   pip install uv
   uv pip install -r requirements.txt
   ```

2. Install PM2 globally:
   ```bash
   npm install -g pm2
   ```

3. Install Playwright browsers:
   ```bash
   playwright install chromium
   ```

### Configuration

1. Copy `.env.example` to `.env` and update with your credentials:
   ```bash
   cp .env.example .env
   # Edit .env with your actual credentials
   ```

2. Ensure your Obsidian vault has the required folder structure:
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

## Usage

### Starting All Services with PM2

```bash
# Start all services using PM2
pm2 start ecosystem.config.js

# Check status
pm2 status

# View logs
pm2 logs
```

### Manual Startup (Alternative)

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

## Approval Workflow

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

## Development Mode

For development, set `DRY_RUN=true` in your .env file to prevent actual execution of external actions while testing the workflow.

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