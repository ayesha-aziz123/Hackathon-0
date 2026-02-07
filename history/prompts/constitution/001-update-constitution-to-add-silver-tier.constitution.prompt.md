---
id: "001"
title: "Update constitution to add Silver tier"
stage: "constitution"
date_iso: "2026-01-24"
surface: "agent"
model: "Claude Sonnet 4.5"
feature: "none"
branch: "002-silver-ai-employee"
user: "HP"
command: "sp.constitution"
labels: ["constitution", "silver-tier", "hackathon-zero"]
link_spec: null
link_ticket: null
link_adr: null
link_pr: null
files_yaml:
  - ".specify/memory/constitution.md"
tests_yaml: []
---

# Prompt Text

```
ab new branhc create karna 002-silver-ai-employee Feature branch bana kar constitution update karna
Update constitution to add Silver tier principles while preserving Bronze tier.

## Silver Tier Additions:

### Core Principles (NEW):
- Human-in-the-Loop (HITL): All external actions require human approval before execution
- Security First: Never store credentials in vault or repo, always sanitize in logs
- Audit Everything: Log all external actions with who/what/when/why/result
- Graceful Degradation: System continues operating when components fail

### Technology Stack (ADDITIONS):
- FastMCP library for MCP servers with Pydantic v2 validation
- Playwright for browser automation (WhatsApp, payments)
- PM2 for process management (or custom watchdog.py)
- Multiple watchers: Gmail (OAuth 2.0), WhatsApp Web, LinkedIn, filesystem

### Vault Structure
- Add folders: /Pending_Approval/, /Approved/, /Rejected/, /Failed/, /Logs/
- Approval workflow: Needs_Action → Pending_Approval → Approved → execution → Done
- Orchestrator.py watches /Approved/ and executes via MCP servers
### Security Requirements (NEW):
- Credentials in .env only (gitignored)
- Audit logs: /Logs/YYYY-MM-DD.json with credential sanitization
- Permission boundaries: define auto-approve vs require-approval thresholds
- Dry-run mode for development (DRY_RUN=true)
- 90-day audit log retention minimum

### Testing & Quality Gates (ADDITIONS):
- MUST test all MCP servers independently (email, LinkedIn, browser automation)
- MUST test approval workflow end-to-end (Needs_Action → Pending_Approval → Approved → execution → Done)
- MUST test error handling and retry logic (exponential backoff, max 3 retries)
- MUST test credential sanitization in audit logs
- MUST test graceful degradation (component failures)
- Silver tier end-to-end demo required for acceptance
- All Bronze tier tests must continue passing
### Governance (UPDATE):
- Silver tier is ADDITIVE to Bronze (Bronze remains valid)
- Version update: 1.0.0 (Bronze) → 2.0.0 (Silver)
- All external actions MUST go through HITL approval workflow
- Security and audit logging are NON-NEGOTIABLE~
```

# Response Text

Updated the constitution to add Silver tier principles while preserving all Bronze tier principles. The constitution was updated from version 1.0.0 to 2.0.0, adding four new core principles (Human-in-the-Loop Approval, Security First, Audit Everything, and Graceful Degradation) and updating existing principles to incorporate Silver tier requirements. The vault structure was extended to include new approval workflow folders, and technology stack and testing requirements were updated to reflect Silver tier additions.

# Outcome

Successfully updated the constitution at `.specify/memory/constitution.md` to version 2.0.0, incorporating all Silver tier requirements while maintaining Bronze tier foundations. The updated document reflects the additive nature of Silver tier to Bronze tier, with all new requirements for approval workflows, security, audit logging, and graceful degradation properly integrated.

# Evaluation

The updated constitution meets all requirements specified by the user, with proper versioning, comprehensive principle coverage, and clear delineation of both Bronze and Silver tier requirements.