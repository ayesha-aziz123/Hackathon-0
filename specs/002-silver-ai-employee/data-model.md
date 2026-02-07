# Data Model: Silver Tier Personal AI Employee

## Overview
This document defines the data structures and relationships for the Silver Tier Personal AI Employee system.

## Core Entities

### Action Item
**Description**: Represents an item that requires processing by the AI Employee
**Location**: Stored in various vault folders based on status
**Fields**:
- `id`: Unique identifier for the action item
- `type`: Type of action (email, whatsapp_message, linkedin_notification, file_drop, external_action)
- `received`: ISO timestamp when the action was detected
- `status`: Current status (pending, processed, approved, rejected, failed, expired)
- `priority`: Priority level (high, medium, low, auto)
- `source_id`: Identifier from the source system (email ID, message ID, etc.)
- `from`: Sender information (email address, contact name)
- `subject`: Subject or title of the action
- `content`: Full content of the message/action
- `approver`: Who approved the action (when approved)
- `execution_result`: Result of execution (when completed)
- `retry_count`: Number of retry attempts (for failed actions)
- `last_retry`: Timestamp of last retry attempt
- `error_details`: Details of any errors (for failed actions)

### Plan
**Description**: Detailed explanation of what should be done for an action item and why
**Location**: Stored in Plans/ folder (optional)
**Fields**:
- `action_item_id`: Reference to the associated action item
- `created`: Timestamp when the plan was created
- `recommended_actions`: List of recommended actions to take
- `reasoning`: Explanation of why these actions are recommended
- `next_steps`: Specific steps to execute the plan
- `company_handbook_reference`: Which rules from Company_Handbook.md influenced this plan

### Approval Request
**Description**: Request for human approval before executing an external action
**Location**: Stored in Pending_Approval/ folder
**Fields**:
- `action_item_id`: Reference to the associated action item
- `requested_at`: Timestamp when approval was requested
- `proposed_action`: Complete description of the action to be approved
- `justification`: Why this action should be taken
- `approval_status`: Current status (pending, approved, rejected, expired)
- `approved_by`: Who approved the action
- `approved_at`: When the action was approved
- `rejection_reason`: Reason for rejection (if rejected)

### Execution Record
**Description**: Record of a completed action
**Location**: Stored in Done/ or Failed/ folder
**Fields**:
- `action_item_id`: Reference to the associated action item
- `executed_at`: Timestamp when the action was executed
- `executor`: Which component executed the action (MCP server name)
- `result`: Execution result (success, partial_success, failure)
- `confirmation_details`: Confirmation information (email sent confirmation, post URL, etc.)
- `error_message`: Error message if the action failed
- `retry_history`: List of retry attempts with timestamps and results

### Audit Log Entry
**Description**: Comprehensive log entry for every external action
**Location**: Stored in /Logs/YYYY-MM-DD.json files
**Fields**:
- `timestamp`: When the action occurred
- `action_type`: Type of action (email_sent, post_published, message_sent, payment_processed)
- `actor`: Who initiated the action (AI Employee, user)
- `target`: Target of the action (email recipient, LinkedIn post audience, etc.)
- `approval_status`: Whether the action was approved
- `approver_name`: Name of the person who approved
- `execution_result`: Result of the execution
- `sanitized_credentials`: Any credentials involved (sanitized)

### Company Handbook Rule
**Description**: Rule, preference, or decision-making criterion
**Location**: Extracted from Company_Handbook.md
**Fields**:
- `rule_id`: Unique identifier for the rule
- `category`: Category of the rule (communication, scheduling, business_policy)
- `condition`: Condition that triggers the rule
- `action`: Recommended action when condition is met
- `priority`: Priority of this rule (high, medium, low)
- `effective_date`: When the rule became effective

## State Transitions

### Action Item States
```
Inbox → Needs_Action → Processed → Pending_Approval → Approved/Rejected → Done/Failed
                                    ↓
                              Auto-Processed → Done
```

### Approval Request States
```
Pending → Approved/Rejected/Expired
```

### Execution Record States
```
Not Started → In Progress → Success/Partial_Success/Failure → Retry → Success/Permanent_Failure
```

## Relationships

### Action Item → Plan
- One-to-zero-or-one relationship
- An action item may have a plan, but it's optional

### Action Item → Approval Request
- One-to-one-or-zero relationship
- An action item may require approval, generating an approval request

### Action Item → Execution Record
- One-to-one-or-zero relationship
- When an action is executed, an execution record is created

### Approval Request → Execution Record
- One-to-one relationship
- When an approval is granted, execution occurs and a record is created

## Data Validation Rules

### Action Item Validation
- `id` must be unique across all action items
- `type` must be one of the defined types
- `status` must be one of the defined statuses
- `received` must be a valid ISO timestamp
- `retry_count` must not exceed maximum allowed retries

### Approval Request Validation
- `approval_status` must be one of: pending, approved, rejected, expired
- `requested_at` must be a valid timestamp
- Must reference a valid action item

### Audit Log Validation
- `timestamp` must be a valid timestamp
- All credential information must be properly sanitized
- All fields must be present and correctly typed

## Indexing Strategy

### Primary Indices
- Action Item: id (unique)
- Action Item: received (for chronological queries)
- Action Item: status (for filtering by status)

### Secondary Indices
- Action Item: type (for filtering by action type)
- Action Item: source_id (for deduplication)
- Approval Request: approval_status (for approval workflow)
- Audit Log: timestamp (for chronological queries)
- Audit Log: action_type (for categorization)