<!-- SYNC IMPACT REPORT:
Version change: 1.0.0 -> 2.0.0
Modified principles: Bronze-First Scope (NON-NEGOTIABLE) -> Bronze-First Foundation with Silver Addition
Added sections: VII. Human-in-the-Loop (HITL) Approval, VIII. Security First, IX. Audit Everything, X. Graceful Degradation
Removed sections: N/A
Templates requiring updates: ⚠ pending review - .specify/templates/plan-template.md, .specify/templates/spec-template.md, .specify/templates/tasks-template.md
Follow-up TODOs: RATIFICATION_DATE needs to be specified
-->
# My AI Employee (Hackathon Zero) Constitution

## Core Principles

### I. Bronze-First Foundation with Silver Addition (NON-NEGOTIABLE)
Build and maintain Bronze tier as foundation, extend with Silver tier capabilities.

- MUST implement and preserve Bronze deliverables: Obsidian vault, one watcher, Claude vault I/O, and skills.
- MUST NOT introduce MCP servers or external actions without Human-in-the-Loop approval in Silver (no email sending, posting, payments without approval).
- SHOULD allow a `Plans/` folder even though only `Inbox/`, `Needs_Action/`, and `Done/` are required.
- Silver tier is ADDITIVE to Bronze (Bronze remains valid).

### II. Local-First Vault as Source of Truth (NON-NEGOTIABLE)
Treat the Obsidian vault as the single source of truth.

- MUST store operational state and artifacts in local markdown inside the vault.
- MUST keep the required vault structure:
  - `Inbox/`
  - `Needs_Action/`
  - `Done/`
  - `Dashboard.md`
  - `Company_Handbook.md`
- Silver tier additional vault structure:
  - `/Pending_Approval/`
  - `/Approved/`
  - `/Rejected/`
  - `/Failed/`
  - `/Logs/`
- Approval workflow: Needs_Action → Pending_Approval → Approved → execution → Done
- MUST use the repo vault path convention: `My_AI_Employee/AI_Employee_Vault/`.

### III. Agent Skills for All AI Behavior (NON-NEGOTIABLE)
Express all AI behavior as Claude Code Agent Skills.

- MUST implement AI workflows via skills under `.claude/skills/`.
- MUST be able to run all automation via Claude Code prompts invoking skills.
- MUST avoid hidden manual steps other than starting the watcher process.
- Silver tier additions: Skills for approval workflow, audit logging, and MCP server execution.

### IV. Vault Safety and Non-Destructive Operations (NON-NEGOTIABLE)
Prevent accidental data loss in a local-first vault.

- MUST NOT delete user-authored vault content.
- MUST preserve YAML frontmatter when moving/processing markdown action items.
- SHOULD prefer append/section updates over full-file rewrites (especially for `Dashboard.md`).
- MUST ask for clarification when the vault root is ambiguous or when an edit risks overwriting user notes.

### V. Secure Configuration and Secrets Hygiene (NON-NEGOTIABLE)
Keep credentials out of git and out of the vault.

- MUST NOT commit secrets.
- MUST store credentials/configuration in `.env` (gitignored) or OS secret stores.
- SHOULD redact sensitive values from logs and example files.
- Silver tier addition: Credentials in .env only (gitignored), never store credentials in vault or repo.

### VI. Testable, Minimal, Reliable Implementation
Keep changes small, verifiable, and resilient.

- MUST prefer minimal diffs and avoid unrelated refactors.
- MUST make the watcher resilient: log errors, continue running, and prevent duplicates (tracked IDs/hashes).
- SHOULD provide deterministic end-to-end validation steps for Bronze.
- Silver tier addition: MUST test all MCP servers independently (email, LinkedIn, browser automation).

### VII. Human-in-the-Loop (HITL) Approval (NON-NEGOTIABLE)
All external actions require human approval before execution.

- MUST route all external actions through approval workflow: Needs_Action → Pending_Approval → Approved → execution.
- MUST NOT execute external actions (email sending, social media posting, payments) without explicit approval.
- MUST implement orchestrator.py to watch /Approved/ and execute via MCP servers.
- All external actions MUST go through HITL approval workflow.

### VIII. Security First (NON-NEGOTIABLE)
Never store credentials in vault or repo, always sanitize in logs.

- MUST store credentials only in .env (gitignored) or OS secret stores.
- MUST sanitize credentials in all logs and audit trails.
- MUST implement credential sanitization in audit logs.
- MUST implement dry-run mode for development (DRY_RUN=true).

### IX. Audit Everything (NON-NEGOTIABLE)
Log all external actions with who/what/when/why/result.

- MUST log all external actions with complete audit trail: who (user/AI), what (action details), when (timestamps), why (approval reason), result (success/failure).
- MUST store audit logs in /Logs/YYYY-MM-DD.json with credential sanitization.
- MUST implement 90-day audit log retention minimum.
- MUST record approval decisions and execution results.

### X. Graceful Degradation (NON-NEGOTIABLE)
System continues operating when components fail.

- MUST implement error handling and retry logic (exponential backoff, max 3 retries).
- MUST continue operating when individual components fail.
- MUST implement monitoring and health checks for all watchers and services.

## Project Guardrails

### Technology & Tooling

- Python: 3.13+ (or latest available)
- Package manager: uv
- Tests: pytest
- Obsidian: vault of markdown files
- Claude Code: used as the terminal-based reasoning and write-back engine
- FastMCP library: for MCP servers with Pydantic v2 validation
- Playwright: for browser automation (WhatsApp, payments)
- PM2: for process management (or custom watchdog.py)
- Multiple watchers: Gmail (OAuth 2.0), WhatsApp Web, LinkedIn, filesystem

### Constraints

- Bronze tier: no MCP servers and no external actions without approval.
- Silver tier: all external actions must go through HITL approval workflow.
- Path convention: `My_AI_Employee/AI_Employee_Vault/` is the default vault root.
- Security and audit logging are NON-NEGOTIABLE.

## Workflow & Quality Gates

- MUST keep the workflow demonstrable end-to-end:
  - Bronze: drop file → `Needs_Action` item → Claude processes → plan + dashboard update → item moved to `Done/`
  - Silver: Needs_Action → Pending_Approval → Approved → execution → Done
- MUST add tests for watcher core logic and action-item formatting.
- MUST test approval workflow end-to-end (Needs_Action → Pending_Approval → Approved → execution → Done).
- MUST test error handling and retry logic (exponential backoff, max 3 retries).
- MUST test credential sanitization in audit logs.
- MUST test graceful degradation (component failures).
- Silver tier end-to-end demo required for acceptance.
- All Bronze tier tests must continue passing.
- SHOULD keep formatting consistent; avoid heavy tooling unless already present in the repo.

### Artifact Conventions (Bronze + Silver)

#### Action Item Contract (Needs_Action)

- Action items MUST be Markdown files stored under `Needs_Action/`.
- Action items SHOULD include YAML frontmatter with (at minimum):
  - `type`: `email|file_drop|manual|external_action`
  - `received`: ISO timestamp
  - `status`: `pending|processed|approved|rejected|failed`
  - `priority`: `high|medium|low|auto` (optional)
  - optional: `source_id`, `from`, `subject`, `approver`, `execution_result`

#### Plan Output Location

- Plans MUST be written to `Plans/` when that folder exists (recommended).
- If `Plans/` is not used, the chosen plan output location MUST be consistent and documented in the feature spec.

#### Watcher File Handling Default

- Default behavior: the watcher writes a Markdown action item that references the original dropped file path (metadata-only).
- Copying dropped files into the vault is OPTIONAL and must be an explicit design choice documented in the plan (and ADR if it has long-term impact).

#### Approval Workflow

- All external actions follow: Needs_Action → Pending_Approval → Approved → execution → Done
- Permission boundaries: define auto-approve vs require-approval thresholds
- Orchestrator.py watches /Approved/ and executes via MCP servers


## Governance

- This constitution supersedes feature specs, plans, and tasks when there is conflict.
- Amendments MUST update the version and record the rationale.
- Significant architecture choices with multiple viable options and long-term impact SHOULD be documented with an ADR.
  - Example: whether the watcher copies dropped files into the vault vs storing metadata-only links.
- Version update: 1.0.0 (Bronze) → 2.0.0 (Silver)

**Version**: 2.0.0 | **Ratified**: TODO(RATIFICATION_DATE): Original adoption date needs to be specified | **Last Amended**: 2026-01-24



















