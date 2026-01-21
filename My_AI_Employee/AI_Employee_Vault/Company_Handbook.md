# Company Handbook

## Watcher Settings
- Gmail check interval: 2 minutes (BRONZE_MODE: Mock only)
- Monitor important emails only: Yes
- Filesystem check interval: 30 seconds
- Watch folder path: ./watch_folder

## Processing Rules
- High priority: Urgent tasks, invoices, payment reminders
- Medium priority: Project-related tasks, client requests
- Low priority: General notifications, non-urgent items

## Priority Definitions
- High: Requires response within 24 hours
- Medium: Should be addressed within a week
- Low: Can be deferred indefinitely

## Action Item Processing
- All files dropped in watch_folder will be processed
- Email items will be created when Gmail integration is enabled (SILVER+ tier)
- Each action item must have proper metadata
- Status tracking: pending → in_progress → completed

## Approval Workflow
- Items > $100 require approval
- Email sending requires review
- Payment processing requires human approval
- File deletion requires confirmation

## System Behavior
- BRONZE_MODE: No external API calls
- All data stored locally in vault
- Multiprocessing for concurrent watchers
- Error handling with graceful degradation
