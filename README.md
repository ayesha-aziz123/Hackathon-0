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
│   ├── run_watcher.py             # Main watcher execution script
│   ├── config.py                  # Configuration settings
│   ├── utils/                     # Utility modules
│   │   ├── __init__.py
│   │   ├── frontmatter_utils.py   # YAML frontmatter handling
│   │   ├── dedupe_state.py        # Duplicate tracking
│   │   └── logger.py              # Logging utilities
│   ├── watchers/                  # Watcher implementations
│   │   └── filesystem_watcher.py  # Filesystem monitoring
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
```

## How to Run

### Start Watcher
1. Ensure you're in the `My_AI_Employee` directory
2. Run the filesystem watcher:
   ```bash
   python run_watcher.py
   ```
3. The watcher will monitor the configured watch folder for new files

### Process Items with Claude
1. Drop files into the watch folder
2. The system will automatically create action items in `AI_Employee_Vault/Needs_Action/`
3. Use Claude Code skills to process items:
   ```bash
   # Process all pending action items
   claude-code --skill needs-action-triage
   ```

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
1. Place a test file in the `watch_folder/` directory
2. Verify an action item appears in `AI_Employee_Vault/Needs_Action/`
3. Run the triage processing to move it to `Done/` and create a plan
4. Check `Dashboard.md` for updated status
5. Verify the plan appears in `AI_Employee_Vault/Plans/`

## Current Status: Bronze Tier COMPLETE ✅

The Bronze Tier implementation is fully functional with:
- ✅ Filesystem watcher monitoring and processing
- ✅ Action item creation with proper metadata
- ✅ Claude integration for intelligent processing
- ✅ Dashboard status updates
- ✅ Plan generation and archival
- ✅ All tests passing (7/7)
- ✅ Complete Perception → Reasoning → Action cycle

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