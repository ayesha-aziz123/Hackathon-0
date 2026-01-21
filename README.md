# Bronze Tier AI Employee - Hackathon Zero

## Project Description

The Bronze Tier AI Employee is an intelligent automation system designed to monitor filesystem changes, process incoming files as action items, and coordinate with Claude Code for intelligent task processing. This system represents the foundational tier of an AI-powered employee that can perceive changes in its environment, reason about them, and take appropriate actions.

## What is Bronze Tier AI Employee

The Bronze Tier represents the foundational level of an AI Employee system that implements the core Perception → Reasoning → Action cycle:

- **Perception**: Filesystem watcher monitors designated folders for new files
- **Reasoning**: Action items are processed through Claude Code with company handbook rules
- **Action**: Plans are generated, items are archived, and dashboards are updated

This tier establishes the complete automation pipeline from file drop to processed action item with minimal human intervention.

## Features Implemented

### Filesystem Watcher
- Monitors designated watch folders for new file drops
- Creates action items with proper YAML frontmatter metadata
- Prevents duplicate processing of the same files
- Handles errors gracefully without stopping the service

### Gmail Integration (NEW!)
- Monitors Gmail account for new important emails every 2 minutes
- Creates action items from important emails with proper metadata
- Extracts email details (sender, subject, date, content)
- Assigns priority based on email importance markers
- Supports OAuth2 authentication with secure token storage

### Action Item Creation
- Generates markdown files with structured YAML frontmatter
- Captures file content, original path, and processing metadata
- Assigns priority levels based on content analysis
- Maintains audit trail with timestamps

### Claude Triage Processing
- Integrates with Claude Code for intelligent processing
- Applies company handbook rules to categorize and prioritize items
- Generates actionable plans with checkbox-style tasks
- Preserves metadata throughout the processing pipeline

### Dashboard Updates
- Real-time status updates showing pending items
- Recent activity logging
- System health monitoring
- Timestamp tracking for last processed items

### Plan Generation
- Creates detailed action plans for each processed item
- Generates checkbox-style next steps for follow-up
- Links back to original action items
- Maintains traceability between input and output

## Folder Structure Explanation

```
Hackathon-0/
├── My_AI_Employee/                 # Main project directory
│   ├── __init__.py                 # Package initialization
│   ├── pyproject.toml             # Project dependencies and metadata
│   ├── uv.lock                    # Dependency lock file
│   ├── run_watcher.py             # Main filesystem watcher execution script
│   ├── run_gmail_watcher.py       # Gmail watcher execution script
│   ├── run_all_watchers.py        # Master script for both watchers
│   ├── config.py                  # Configuration settings
│   ├── credentials.json           # Gmail API credentials (required for Gmail integration)
│   ├── token.json                 # Gmail API authentication token (generated automatically)
│   ├── utils/                     # Utility modules
│   │   ├── __init__.py
│   │   ├── frontmatter_utils.py   # YAML frontmatter handling
│   │   ├── dedupe_state.py        # Duplicate tracking
│   │   └── logger.py              # Logging utilities
│   ├── watchers/                  # Watcher implementations
│   │   ├── __init__.py            # Package exports
│   │   ├── base_watcher.py        # Base watcher class
│   │   ├── filesystem_watcher.py  # Filesystem monitoring
│   │   └── gmail_watcher.py       # Gmail monitoring
│   ├── triage/                    # Triage processing logic
│   ├── vault_ops/                 # Obsidian vault operations
│   ├── tests/                     # Unit and integration tests
│   │   ├── test_action_item_format.py
│   │   └── test_watcher_core.py
│   ├── AI_Employee_Vault/         # Obsidian vault directory
│   │   ├── Needs_Action/          # Pending action items
│   │   ├── Done/                  # Processed items
│   │   ├── Plans/                 # Generated action plans
│   │   ├── Company_Handbook.md    # Processing rules
│   │   └── Dashboard.md           # System status dashboard
│   └── watch_folder/              # Sample watch directory
└── README.md                      # This file
```

## Setup Instructions

### Prerequisites
- Python 3.12 or higher
- pip or uv package manager
- Claude Code installed and configured
- Windows, macOS, or Linux operating system

### Installation
1. Clone or download this repository
2. Navigate to the project directory:
   ```bash
   cd My_AI_Employee
   ```
3. Install dependencies using uv (recommended):
   ```bash
   uv sync
   ```
   Or using pip:
   ```bash
   pip install -r requirements.txt
   ```
4. Install the package in development mode:
   ```bash
   uv pip install -e . --system
   # Or alternatively with pip:
   # pip install -e .
   ```

### .env Configuration
Create a `.env` file in the project root with the following variables:
```env
CLAUDE_API_KEY=your_claude_api_key_here
VAULT_PATH=./AI_Employee_Vault
WATCH_FOLDER=./watch_folder
LOG_LEVEL=INFO
GMAIL_CREDENTIALS_PATH=credentials.json
GMAIL_TOKEN_PATH=token.json
GMAIL_CHECK_INTERVAL=120
GMAIL_IMPORTANT_ONLY=true
```

## How to Run

### Start Filesystem Watcher Only
1. Ensure you're in the `My_AI_Employee` directory
2. Run the filesystem watcher:
   ```bash
   python run_watcher.py
   ```
3. The watcher will monitor the configured watch folder for new files

### Start Gmail Watcher Only
1. Ensure you're in the `My_AI_Employee` directory
2. Run the Gmail watcher:
   ```bash
   python run_gmail_watcher.py
   ```
3. On first run, a browser window will open for Gmail OAuth authentication
4. The watcher will monitor your Gmail account for new important emails every 2 minutes

### Start Both Watchers Together
1. Ensure you're in the `My_AI_Employee` directory
2. Run both watchers simultaneously:
   ```bash
   python run_all_watchers.py
   ```
3. Both filesystem and Gmail watchers will run in parallel
4. Use Ctrl+C to stop both watchers cleanly

### Process Items with Claude
1. Files dropped in watch folder OR emails marked as important will appear in `AI_Employee_Vault/Needs_Action/`
2. Use Claude Code skills to process items:
   ```bash
   # Process all pending action items
   claude-code --skill needs-action-triage
   ```

## Gmail Setup Instructions

### How to Get Gmail API Credentials

1. Go to the [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select an existing one
3. Enable the Gmail API for your project
4. Go to "Credentials" in the left sidebar
5. Click "Create Credentials" → "OAuth client ID"
6. Choose "Desktop application" as the application type
7. Download the credentials JSON file
8. Rename the downloaded file to `credentials.json` and place it in the `My_AI_Employee` directory

### Initial Authentication Flow

1. On first run of `python run_gmail_watcher.py`, a browser window will open
2. Sign in to your Gmail account when prompted
3. Grant the necessary permissions (read-only access to Gmail)
4. The authentication token will be saved to `token.json` automatically
5. Subsequent runs will use the stored token until it expires

### Troubleshooting Gmail Issues

- **Browser doesn't open**: Ensure you have internet access and a default browser configured
- **Authentication fails**: Delete `token.json` and restart the watcher to re-authenticate
- **No emails detected**: Verify your Gmail account has important emails and the API has proper permissions
- **Rate limiting**: The system checks emails every 2 minutes to respect Gmail API limits

## Testing

### How to Run Pytest
From the `My_AI_Employee` directory, run:
```bash
python -m pytest tests/ -v
```

This will run all tests and show verbose output. All 7 tests should pass:
- 4 tests for action item format validation
- 3 tests for watcher core functionality

### Manual Testing Steps
1. Place a test file in the `watch_folder/` directory (for filesystem watcher)
2. For Gmail watcher, ensure you have important unread emails
3. Verify action items appear in `AI_Employee_Vault/Needs_Action/`
4. Run the triage processing to move items to `Done/` and create plans
5. Check `Dashboard.md` for updated status
6. Verify plans appear in `AI_Employee_Vault/Plans/`

## Current Status: Bronze Tier COMPLETE ✅

The Bronze Tier implementation is fully functional with:
- ✅ Filesystem watcher monitoring and processing
- ✅ Gmail integration monitoring important emails
- ✅ Action item creation with proper metadata
- ✅ Claude integration for intelligent processing
- ✅ Dashboard status updates
- ✅ Plan generation and archival
- ✅ All tests passing (7/7)
- ✅ Complete Perception → Reasoning → Action cycle
- ✅ Both watchers can run simultaneously

## Future Work: Silver Tier Features

Planned enhancements for the Silver Tier include:
- **Enhanced Processing**: Natural language understanding for complex document types
- **Email Integration**: Process emails and attachments as action items
- **Calendar Integration**: Schedule tasks and deadlines automatically
- **Advanced AI Reasoning**: More sophisticated decision-making capabilities
- **Multi-Modal Input**: Support for images, audio, and video processing
- **Workflow Automation**: Complex multi-step business processes
- **Real-time Notifications**: Slack, Teams, or email alerts for status updates
- **Performance Analytics**: Detailed reporting and optimization metrics
- **Security Enhancements**: Advanced authentication and encryption
- **Scalability Improvements**: Distributed processing for high-volume scenarios