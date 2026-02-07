---
id: 1-implement-silver-tier-personal-ai-employee
title: "Implement Silver Tier Personal AI Employee"
stage: "plan"
date_iso: "2026-01-25"
surface: "agent"
model: "Sonnet 4.5"
feature: "002-silver-ai-employee"
branch: "002-silver-ai-employee"
user: "user"
command: "sp.plan"
labels: ["silver-tier", "ai-employee", "architecture", "planning"]
links:
  spec: "specs/002-silver-ai-employee/spec.md"
  ticket: null
  adr: null
  pr: null
files_yaml:
  - "specs/002-silver-ai-employee/plan.md"
  - "specs/002-silver-ai-employee/research.md"
  - "specs/002-silver-ai-employee/data-model.md"
  - "specs/002-silver-ai-employee/quickstart.md"
  - "specs/002-silver-ai-employee/contracts/email-mcp-contract.yaml"
  - "specs/002-silver-ai-employee/contracts/linkedin-mcp-contract.yaml"
  - "specs/002-silver-ai-employee/contracts/browser-mcp-contract.yaml"
tests_yaml:
  - "Unit tests for MCP servers"
  - "Integration tests for approval workflow"
  - "End-to-end tests for multi-channel monitoring"
outcome: "Successfully planned Silver Tier architecture with four-layer design (Perception, Reasoning, Action, Orchestration)"
evaluation: "Plan addresses all requirements from feature spec with proper security, audit, and graceful degradation considerations"
---

# Implementation Plan: Silver Tier Personal AI Employee

## Summary

Implement Silver Tier Personal AI Employee that extends Bronze tier with multi-channel monitoring (Gmail, WhatsApp, LinkedIn) and Human-in-the-Loop (HITL) approval workflow. The architecture consists of four layers: Perception (multiple specialized watchers), Reasoning (Claude Code with existing skills), Action (FastMCP servers), and Orchestration (orchestrator.py). All external actions require explicit approval via the vault-based workflow: Needs_Action → Pending_Approval → Approved → execution → Done. The system implements comprehensive security measures including credential sanitization, dry-run mode, and graceful degradation when components fail.

## Technical Context

**Language/Version**: Python 3.13+ (as specified in user requirements)
**Primary Dependencies**: FastMCP, Playwright, PM2, Gmail API, LinkedIn API, watchdog library, Claude Code Agent Skills framework
**Storage**: Local filesystem (Obsidian vault structure with markdown files in designated folders)
**Testing**: pytest for unit/integration tests, end-to-end approval workflow tests, credential sanitization tests, graceful degradation tests
**Target Platform**: Cross-platform (Windows, macOS, Linux)
**Project Type**: Multi-component system with perception (watchers), reasoning (Claude Code skills), action (MCP servers), orchestration layers
**Performance Goals**: Action items appear within 2 minutes of triggering event, approved actions execute within 10 seconds, retry logic with exponential backoff (immediate, 25s, 2h)
**Constraints**: All external actions require HITL approval, credential sanitization in logs, graceful degradation when components fail, all Bronze tier tests must continue passing

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Bronze-First Foundation with Silver Addition (NON-NEGOTIABLE)
✓ Silver tier is ADDITIVE to Bronze (Bronze remains valid)
✓ MUST preserve Bronze deliverables: Obsidian vault, Claude vault I/O, and skills
✓ MUST NOT introduce MCP servers or external actions without Human-in-the-Loop approval

### Local-First Vault as Source of Truth (NON-NEGOTIABLE)
✓ Silver tier additional vault structure: /Pending_Approval/, /Approved/, /Rejected/, /Failed/, /Logs/
✓ Approval workflow: Needs_Action → Pending_Approval → Approved → execution → Done

### Agent Skills for All AI Behavior (NON-NEGOTIABLE)
✓ Silver tier additions: Skills for approval workflow, audit logging, and MCP server execution
✓ Existing skills: needs-action-triage, approval-workflow-manager, mcp-executor, multi-watcher-runner, audit-logger, obsidian-vault-ops

### Vault Safety and Non-Destructive Operations (NON-NEGOTIABLE)
✓ MUST preserve YAML frontmatter when moving/processing markdown action items

### Secure Configuration and Secrets Hygiene (NON-NEGOTIABLE)
✓ Credentials in .env only (gitignored), never store credentials in vault or repo
✓ MUST NOT commit secrets

### Testable, Minimal, Reliable Implementation
✓ Silver tier addition: MUST test all MCP servers independently (email, LinkedIn, browser automation)

### Human-in-the-Loop (HITL) Approval (NON-NEGOTIABLE)
✓ MUST route all external actions through approval workflow: Needs_Action → Pending_Approval → Approved → execution
✓ MUST NOT execute external actions (email sending, social media posting, payments) without explicit approval
✓ MUST implement orchestrator.py to watch /Approved/ and execute via MCP servers

### Security First (NON-NEGOTIABLE)
✓ MUST store credentials only in .env (gitignored) or OS secret stores
✓ MUST sanitize credentials in all logs and audit trails
✓ MUST implement credential sanitization in audit logs
✓ MUST implement dry-run mode for development (DRY_RUN=true)

### Audit Everything (NON-NEGOTIABLE)
✓ MUST log all external actions with complete audit trail: who (user/AI), what (action details), when (timestamps), why (approval reason), result (success/failure)
✓ MUST store audit logs in /Logs/YYYY-MM-DD.json with credential sanitization
✓ MUST implement 90-day audit log retention minimum

### Graceful Degradation (NON-NEGOTIABLE)
✓ MUST implement error handling and retry logic (exponential backoff, max 3 retries)
✓ MUST continue operating when individual components fail
✓ MUST implement monitoring and health checks for all watchers and services

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (/sp.plan command)
├── data-model.md        # Phase 1 output (/sp.plan command)
├── quickstart.md        # Phase 1 output (/sp.plan command)
├── contracts/           # Phase 1 output (/sp.plan command)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created by /sp.plan)
```

### Source Code (repository root)

```text
# Silver Tier Multi-Component Architecture
watchers/
├── gmail_watcher.py          # Gmail OAuth 2.0 monitoring
├── whatsapp_watcher.py       # WhatsApp Web monitoring (Playwright)
├── linkedin_watcher.py       # LinkedIn monitoring (API/Playwright)
├── filesystem_watcher.py     # Filesystem monitoring (existing Bronze)
└── base_watcher.py           # Base watcher class

mcp_servers/
├── email_mcp.py              # Gmail API + SMTP for email actions
├── linkedin_mcp.py           # LinkedIn API for social media actions
├── browser_mcp.py            # Playwright for forms/payments
└── __init__.py

orchestrator/
├── orchestrator.py           # Watches /Approved/, routes to MCP servers
├── retry_handler.py          # Exponential backoff logic (immediate, 25s, 2h)
└── process_manager.py        # PM2 integration for process management

skills/
├── approval-workflow-manager/  # Handles approval workflow
├── mcp-executor/               # Executes approved actions via MCP servers
├── multi-watcher-runner/       # Manages multiple watchers
├── audit-logger/               # Logs all actions with sanitization
└── obsidian-vault-ops/         # Vault operations (existing)

utils/
├── credential_sanitizer.py     # Sanitizes credentials in logs
├── vault_helper.py             # Helper functions for vault operations
├── logger.py                   # Structured logging
└── config_loader.py            # Loads configuration from .env

tests/
├── unit/
│   ├── test_email_mcp.py
│   ├── test_linkedin_mcp.py
│   ├── test_browser_mcp.py
│   ├── test_orchestrator.py
│   └── test_watchers.py
├── integration/
│   ├── test_approval_workflow.py
│   ├── test_end_to_end.py
│   └── test_retry_logic.py
└── contract/
    └── test_credential_sanitization.py

.env                           # Git-ignored credentials
ecosystem.config.js            # PM2 configuration
requirements.txt               # Python dependencies
README.md                      # Installation and usage
```

**Structure Decision**: Silver tier requires a multi-component architecture with four distinct layers: Perception (watchers), Reasoning (Claude Code with skills), Action (MCP servers), and Orchestration (orchestrator.py). The structure separates concerns while maintaining compatibility with existing Bronze tier components.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |

## Response Text

Successfully completed the planning phase for the Silver Tier Personal AI Employee. The implementation plan includes:

1. **Research**: Completed comprehensive research on technologies (FastMCP, Playwright, PM2, APIs) and architectural patterns
2. **Data Model**: Defined all core entities (Action Item, Plan, Approval Request, Execution Record, Audit Log Entry) with their fields, relationships, and validation rules
3. **API Contracts**: Created detailed OpenAPI specifications for all three MCP servers (Email, LinkedIn, Browser)
4. **Quickstart Guide**: Provided step-by-step instructions for setup, configuration, and operation
5. **Architecture**: Designed a four-layer architecture (Perception, Reasoning, Action, Orchestration) that maintains backward compatibility with Bronze tier

The plan ensures all constitutional requirements are met, including HITL approval for all external actions, credential sanitization, audit logging, and graceful degradation. All external actions will follow the strict approval workflow: Needs_Action → Pending_Approval → Approved → execution → Done/Failed.