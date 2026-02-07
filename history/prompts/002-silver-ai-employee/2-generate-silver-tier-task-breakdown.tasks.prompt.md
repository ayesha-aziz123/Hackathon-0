---
id: 2-generate-silver-tier-task-breakdown
title: "Generate Silver Tier Task Breakdown"
stage: "tasks"
date_iso: "2026-01-26"
surface: "agent"
model: "Sonnet 4.5"
feature: "002-silver-ai-employee"
branch: "002-silver-ai-employee"
user: "user"
command: "sp.tasks"
labels: ["silver-tier", "task-breakdown", "implementation"]
links:
  spec: "specs/002-silver-ai-employee/spec.md"
  ticket: null
  adr: null
  pr: null
files_yaml:
  - "specs/002-silver-ai-employee/tasks.md"
tests_yaml:
  - "tests/unit/test_watchers.py"
  - "tests/unit/test_mcp_servers.py"
  - "tests/integration/test_approval_workflow.py"
  - "tests/e2e/test_client_email_response.py"
outcome: "Generated comprehensive task breakdown for Silver Tier implementation with 100 tasks across 8 phases"
evaluation: "Tasks organized by user story with clear dependencies, parallel execution opportunities, and success criteria mapping"
---

# Tasks: Silver Tier Personal AI Employee

## Feature Overview

Build Silver Tier Personal AI Employee that monitors multiple communication channels (Gmail, WhatsApp, LinkedIn), reasons about required actions using Claude Code with existing skills, routes external actions through Human-in-the-Loop (HITL) approval workflow, and executes approved actions via FastMCP servers. Architecture follows four layers: Perception (watchers), Reasoning (Claude Code + skills), Action (MCP servers), and Orchestration (orchestrator.py + PM2).

## Dependencies

- Bronze tier AI Employee must be operational
- Python 3.13+ installed
- Node.js/npm for PM2
- Playwright browser dependencies
- FastMCP framework

## Implementation Strategy

**MVP Approach**: Implement US1 (Client Email Response) first as a complete end-to-end flow, then extend to US2 and US3. This ensures core architecture is validated early.

**Incremental Delivery**:
- Phase 1: Project setup and foundational components
- Phase 2: US1 complete end-to-end flow (Gmail → approval → email sending)
- Phase 3: US2 (LinkedIn posting functionality)
- Phase 4: US3 (WhatsApp message handling)
- Phase 5: Orchestration and polish

---

## Phase 1: Setup

**Goal**: Initialize project structure and configure development environment.

- [ ] T001 Create project directory structure per implementation plan
- [ ] T002 [P] Install Python dependencies (FastMCP, Playwright, Gmail API, LinkedIn API, watchdog, python-frontmatter)
- [ ] T003 [P] Create .env.example with all required environment variables
- [ ] T004 Create ecosystem.config.js for PM2 process management
- [ ] T005 [P] Create pyproject.toml with all dependencies and dev tools
- [ ] T006 Set up vault directory structure with Silver tier folders
- [ ] T007 Create README.md with Silver tier setup instructions

---

## Phase 2: Foundational Components

**Goal**: Implement shared utilities and foundational services that all user stories depend on.

- [ ] T008 Create common watcher utilities (duplicate_detector.py, action_item.py, vault_writer.py)
- [ ] T009 [P] Implement credential sanitization utility (sanitizer.py)
- [ ] T010 [P] Implement retry logic with exponential backoff (retry.py)
- [ ] T011 [P] Create OAuth management utility (auth.py)
- [ ] T012 [P] Create vault helper functions for safe operations
- [ ] T013 Implement JSONL audit logging to /Logs/YYYY-MM-DD.json
- [ ] T014 Create orchestrator base class with /Approved/ folder monitoring
- [ ] T015 [P] Implement dead-letter queue for failed actions

---

## Phase 3: US1 - Client Email Response [P1]

**Goal**: Enable AI Employee to detect client emails, create approval requests, and send responses after human approval.

**Independent Test**: Send test email to monitored inbox, verify action item creation, plan generation, approval request appearance, and email sending after approval.

### 3.1 Gmail Watcher Implementation

- [ ] T016 [US1] Create gmail_watcher.py with OAuth 2.0 authentication
- [ ] T017 [US1] Implement email polling with 30-60 second intervals
- [ ] T018 [US1] Detect emails from known contacts or with important keywords
- [ ] T019 [US1] Create action items in Needs_Action folder with email content
- [ ] T020 [US1] Add duplicate detection for email messages

### 3.2 Email MCP Server Implementation

- [ ] T021 [US1] Create email_mcp.py with FastMCP framework
- [ ] T022 [US1] Implement send_email endpoint with Gmail API
- [ ] T023 [US1] Add SMTP fallback for email sending
- [ ] T024 [US1] Implement credential sanitization for email logs
- [ ] T025 [US1] Add retry logic for email sending failures

### 3.3 Approval Workflow Integration

- [ ] T026 [US1] Update Company_Handbook.md with email approval rules
- [ ] T027 [US1] Create email response planning logic in existing skills
- [ ] T028 [US1] Generate approval requests for email responses
- [ ] T029 [US1] Route approved emails to email_mcp.py for execution
- [ ] T030 [US1] Move completed emails to Done folder with confirmation

### 3.4 US1 Acceptance Scenario Implementation

- [ ] T031 [US1] Implement action item creation within 2 minutes (FR-001)
- [ ] T032 [US1] Create Plan.md for email responses (FR-005)
- [ ] T033 [US1] Create approval requests for email actions (FR-006)
- [ ] T034 [US1] Execute approved emails within 10 seconds (FR-008)
- [ ] T035 [US1] Handle email rejection workflow (FR-012)

---

## Phase 4: US2 - LinkedIn Business Post [P2]

**Goal**: Enable AI Employee to create and publish LinkedIn posts based on business activities after human approval.

**Independent Test**: Trigger scheduled post time, verify draft creation, approve post, confirm publication to LinkedIn.

### 4.1 LinkedIn Watcher Implementation

- [ ] T036 [US2] Create linkedin_watcher.py with LinkedIn API integration
- [ ] T037 [US2] Implement post scheduling based on Company_Handbook.md
- [ ] T038 [US2] Monitor LinkedIn for notifications and messages
- [ ] T039 [US2] Create action items for LinkedIn-related activities
- [ ] T040 [US2] Add LinkedIn-specific duplicate detection

### 4.2 LinkedIn MCP Server Implementation

- [ ] T041 [US2] Create linkedin_mcp.py with FastMCP framework
- [ ] T042 [US2] Implement publish_post endpoint with LinkedIn API
- [ ] T043 [US2] Add connection request functionality
- [ ] T044 [US2] Implement rate limiting and queue management
- [ ] T045 [US2] Add credential sanitization for LinkedIn logs

### 4.3 LinkedIn Post Creation Workflow

- [ ] T046 [US2] Create logic to generate LinkedIn posts from vault content
- [ ] T047 [US2] Schedule posts based on Company_Handbook.md rules
- [ ] T048 [US2] Generate approval requests for LinkedIn posts
- [ ] T049 [US2] Handle post publication and confirmation
- [ ] T050 [US2] Capture engagement metrics in execution records

---

## Phase 5: US3 - WhatsApp Client Message [P3]

**Goal**: Enable AI Employee to detect urgent WhatsApp messages, create approval requests, and send responses after human approval.

**Independent Test**: Send test WhatsApp message with urgent keywords, verify detection, plan creation, approval request, and message sending after approval.

### 5.1 WhatsApp Watcher Implementation

- [ ] T051 [US3] Create whatsapp_watcher.py with Playwright automation
- [ ] T052 [US3] Implement WhatsApp Web session persistence
- [ ] T053 [US3] Detect messages with urgent keywords ("urgent", "help", "asap", etc.)
- [ ] T054 [US3] Create action items for WhatsApp messages in Needs_Action
- [ ] T055 [US3] Handle session expiration and re-authentication

### 5.2 Browser MCP Server Implementation

- [ ] T056 [US3] Create browser_mcp.py with FastMCP framework
- [ ] T057 [US3] Implement send_whatsapp_message endpoint with Playwright
- [ ] T058 [US3] Add payment automation functionality
- [ ] T059 [US3] Add generic form filling capability
- [ ] T060 [US3] Implement credential sanitization for browser logs

### 5.3 WhatsApp Message Handling

- [ ] T061 [US3] Create response planning for WhatsApp messages
- [ ] T062 [US3] Generate approval requests for WhatsApp responses
- [ ] T063 [US3] Execute approved WhatsApp messages via browser_mcp.py
- [ ] T064 [US3] Handle WhatsApp-specific edge cases (session timeouts)
- [ ] T065 [US3] Update Dashboard.md with WhatsApp message status

---

## Phase 6: Orchestration & Integration

**Goal**: Implement orchestrator to coordinate all components and ensure seamless workflow.

- [ ] T066 Create orchestrator.py to watch /Approved/ folder continuously
- [ ] T067 Implement routing logic to appropriate MCP servers based on action_type
- [ ] T068 Add retry mechanism with exponential backoff to orchestrator
- [ ] T069 [P] Implement process monitoring with PM2 integration
- [ ] T070 [P] Create run_watcher.py with --watcher all option for multi-watcher orchestration
- [ ] T071 [P] Integrate with audit-logger skill for comprehensive logging
- [ ] T072 Implement graceful degradation when individual components fail
- [ ] T073 Add monitoring and health checks for all services

---

## Phase 7: Testing & Validation

**Goal**: Implement comprehensive testing to validate all functionality and edge cases.

### 7.1 Unit Tests

- [ ] T074 [P] Create unit tests for gmail_watcher.py
- [ ] T075 [P] Create unit tests for linkedin_watcher.py
- [ ] T076 [P] Create unit tests for whatsapp_watcher.py
- [ ] T077 [P] Create unit tests for email_mcp.py
- [ ] T078 [P] Create unit tests for linkedin_mcp.py
- [ ] T079 [P] Create unit tests for browser_mcp.py
- [ ] T080 [P] Create unit tests for orchestrator.py
- [ ] T081 [P] Create unit tests for common utilities

### 7.2 Integration Tests

- [ ] T082 [P] Create test for complete approval workflow
- [ ] T083 [P] Create test for credential sanitization in audit logs
- [ ] T084 [P] Create test for graceful degradation scenarios
- [ ] T085 [P] Create test for retry logic with exponential backoff
- [ ] T086 [P] Create test for duplicate detection and merging
- [ ] T087 [P] Create test for vault safety and YAML preservation

### 7.3 End-to-End Tests

- [ ] T088 [US1] Create e2e test for client email response (US1)
- [ ] T089 [US2] Create e2e test for LinkedIn business post (US2)
- [ ] T090 [US3] Create e2e test for WhatsApp client message (US3)

---

## Phase 8: Polish & Cross-Cutting Concerns

**Goal**: Final touches, edge case handling, and system hardening.

- [ ] T091 Implement 24-hour approval request expiration (FR-018)
- [ ] T092 Add local queuing when external services unavailable (FR-019)
- [ ] T093 Implement notification system for critical errors (FR-020)
- [ ] T094 [P] Add 90-day audit log retention minimum
- [ ] T095 [P] Optimize performance targets (polling intervals, execution times)
- [ ] T096 Update Dashboard.md with comprehensive system status
- [ ] T097 [P] Add comprehensive error handling and logging
- [ ] T098 [P] Create backup and recovery procedures
- [ ] T099 [P] Document troubleshooting procedures
- [ ] T100 Validate all Bronze tier tests continue passing

---

## Parallel Execution Opportunities

Several tasks can be executed in parallel:

**[P] Marker Tasks**: Tasks marked with [P] can be executed in parallel as they work on different files/modules:
- T002, T003, T005: Dependency installation and configuration
- T009, T010, T011, T012: Common utility creation
- T021, T041, T056: MCP server creation
- T036, T051: Watcher creation (after T008)
- T074-T081: Unit test creation
- T082-T087: Integration test creation

**User Story Parallelism**: Once foundational components are complete, user stories can be developed in parallel by different developers:
- US1 team: Gmail watcher and email MCP server
- US2 team: LinkedIn watcher and LinkedIn MCP server
- US3 team: WhatsApp watcher and browser MCP server

---

## Success Criteria Validation

Each user story must satisfy its success criteria:

**US1 Success Criteria** (T001-T035):
- SC-001: Gmail monitoring 24/7
- SC-002: 100% of email actions through approval workflow
- SC-005: Email responses within 10 seconds of approval
- SC-008: Action items within 2 minutes of email receipt

**US2 Success Criteria** (T036-T050):
- SC-001: LinkedIn monitoring 24/7
- SC-002: 100% of LinkedIn actions through approval workflow
- SC-006: Posts published on time with engagement metrics

**US3 Success Criteria** (T051-T065):
- SC-001: WhatsApp monitoring 24/7
- SC-002: 100% of WhatsApp actions through approval workflow
- SC-008: Action items within 2 minutes of message receipt

**Cross-Cutting Success Criteria** (T066-T100):
- SC-003: Approval in under 30 seconds
- SC-004: Complete audit trail
- SC-007: Graceful degradation when components fail
- SC-009: Automatic retry up to 3 times
- SC-010: Duplicate detection and merging

## Response Text

Successfully generated a comprehensive task breakdown for the Silver Tier Personal AI Employee implementation with 100 tasks organized across 8 phases. The tasks follow the four-layer architecture (Perception, Reasoning, Action, Orchestration) and align with the three user stories:

1. US1 - Client Email Response (P1 priority) - Tasks T016-T035
2. US2 - LinkedIn Business Post (P2 priority) - Tasks T036-T050
3. US3 - WhatsApp Client Message (P3 priority) - Tasks T051-T065

The breakdown includes:
- Setup and foundational components (Phases 1-2)
- User story implementations with clear goals and independent tests
- Orchestration and integration layer
- Comprehensive testing strategy (unit, integration, end-to-end)
- Polish and cross-cutting concerns

Parallel execution opportunities are marked with [P] tags, allowing for efficient development. The task breakdown ensures all functional requirements from the specification are addressed and maps to the success criteria. All Bronze tier tests will continue to pass as required by the constitution.