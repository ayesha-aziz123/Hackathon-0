# Quickstart Guide: My AI Employee (Bronze Tier)

## Overview
This guide provides the essential steps to set up and run the Bronze tier AI Employee with Obsidian vault integration.

## Prerequisites
- Python 3.13+ installed
- Claude Code environment set up
- Access to an Obsidian vault or ability to create one

## Setup Steps

### 1. Clone and Initialize the Repository
```bash
git clone [your-repo-url]
cd [repo-directory]
```

### 2. Install Dependencies
```bash
# Using uv as specified in constitution
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -r requirements.txt
```

### 3. Configure Environment Variables
Create a `.env` file in the root directory:
```env
WATCHER_INTERVAL=60
VAULT_PATH=./My_AI_Employee/AI_Employee_Vault
MONITORED_FOLDER=./watch_folder
```

### 4. Set Up the Obsidian Vault Structure
Create the required vault structure:
```bash
mkdir -p ./My_AI_Employee/AI_Employee_Vault/{Inbox,Needs_Action,Done,Plans}
```

### 5. Create Configuration Files
Create the required configuration files:

**Company_Handbook.md**:
```markdown
# Company Handbook

## Watcher Settings
- Check interval: 60 seconds
- Monitored folder: [configured path]

## Processing Rules
- High priority: Items from boss@example.com
- Medium priority: Project-related items
- Low priority: General notifications

## Priority Definitions
- High: Requires response within 24 hours
- Medium: Should be addressed within a week
- Low: Can be deferred indefinitely
```

**Dashboard.md** (initial):
```markdown
# AI Employee Dashboard

## Status
- Last watcher run: Never
- Pending items: 0
- Processed today: 0

## Recent Activity
- No activity recorded

## Warnings
- No warnings
```

### 6. Start the Watcher
```bash
python -m watchers.filesystem_watcher
```

### 7. Run the Process Action Items Skill
```bash
# This can be triggered manually or via Claude Code
claude code . --message "Run process-action-items skill"
```

## Folder Structure Reference
```
My_AI_Employee/
└── AI_Employee_Vault/
    ├── Inbox/
    ├── Needs_Action/
    ├── Done/
    ├── Plans/
    ├── Dashboard.md
    └── Company_Handbook.md
```

## Testing the Setup
1. Place a test file in the monitored folder
2. Wait for the watcher to detect it (within 60 seconds)
3. Verify an action item appears in `Needs_Action/`
4. Run the process-action-items skill
5. Verify a plan appears in `Plans/` and the action item moves to `Done/`
6. Check that `Dashboard.md` updates with the new status

## Troubleshooting
- If watcher doesn't detect files, check the `MONITORED_FOLDER` path in `.env`
- If process-action-items doesn't run, verify the Claude Code skill is properly configured
- If files aren't moving between folders, check file permissions

## Next Steps
- Customize `Company_Handbook.md` with your specific rules
- Adjust the watcher interval based on your needs
- Set up automated triggering for the process-action-items skill