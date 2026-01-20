---
id: "001"
title: "bronze-ai-employee-spec"
stage: "spec"
date_iso: "2026-01-19"
surface: "agent"
model: "Claude Sonnet 4.5"
feature: "none"
branch: "001-bronze-ai-employee"
user: "HP"
command: "sp.specify"
labels:
  - "specification"
  - "bronze-ai-employee"
  - "hackathon-zero"
  - "bronze-tier"
links:
  spec: "specs/001-bronze-ai-employee/spec.md"
  ticket: null
  adr: null
  pr: null
files_yaml: |
  - specs/001-bronze-ai-employee/spec.md
  - specs/001-bronze-ai-employee/checklists/requirements.md
  - history/prompts/general/001-bronze-ai-employee.spec.prompt.md
tests_yaml: |
  - No tests added yet
prompt_text: |
  Build "My AI Employee" (Hackathon Zero) — Bronze Tier only.

    ## Goal (what/why)
    Build a local-first Personal AI Employee where an Obsidian vault is the single source of truth for tasks and status. A Python watcher creates actionable markdown items, and Claude Code processes those items into plans and dashboard updates.

    ## Bronze scope (non-negotiable)
    - MUST be Bronze tier only.
    - MUST NOT use MCP servers or perform external actions (no sending emails, no posting, no payments).
    - MUST implement all AI behavior as Claude Code Agent Skills stored under `.claude/skills/`.
   ## Vault source of truth
    Use this vault root convention:
    - Vault root: `My_AI_Employee/AI_Employee_Vault/`

    Vault must include:
    - Files: `Dashboard.md`, `Company_Handbook.md`
    - Folders: `Inbox/`, `Needs_Action/`, `Done/`
    - SHOULD allow `Plans/` folder (recommended)

    ## Watcher (one watcher only for Bronze)
    Implement one working watcher: filesystem watcher.
    - It monitors a user-provided "drop folder" path.
    - When a file is dropped, it creates ONE Markdown action item in `Needs_Action/`.
    - Default: action item references the original dropped file path (metadata-only; copying into vault is optional and must be explicit).
  ## Action item contract (Needs_Action)
    Action items MUST be markdown files in `Needs_Action/` and SHOULD include YAML frontmatter:
    - type: email|file_drop|manual
    - received: ISO timestamp
    - status: pending|processed
    - priority: high|medium|low|auto (optional)
    - optional: source_id, from, subject

  ## Claude reasoning loop (skills-driven)
    Claude Code must be able to:
    - Read `Needs_Action/` items (pending)
    - Read `Company_Handbook.md` as operating rules
    - Create a plan file per item (write to `Plans/` if it exists)
    - Update `Dashboard.md` with counts + recent activity
    - Move processed action items to `Done/` while preserving YAML frontmatter and adding processed metadata
    - Never delete user-authored vault content
    - MUST implement the action-item processing workflow via a Claude Code Agent Skill (e.g., `@needs-action-triage`) stored under `.claude/skills/`.

  ## Failure-path expectations
    - If an action item is malformed (e.g., invalid/missing required frontmatter), MUST NOT delete it and MUST NOT move it to `Done/`.
    - Malformed items MUST remain in `Needs_Action/`, a dashboard warning MUST be added, and processing MUST continue for other items.

  ## End-to-end demo acceptance criteria (Bronze)
    Provide acceptance criteria for a demonstrable loop:
    1) Drop a file into the watch folder
    2) A new `Needs_Action/*.md` is created (correct frontmatter)
    3) Claude triage produces a plan file and updates the dashboard
    4) The processed item is moved to `Done/` (not deleted)

    ## Quality gates
    - MUST include tests (pytest) for watcher core logic and action-item formatting.
    - Watcher must be resilient: log errors, continue running, and prevent duplicates (tracked IDs/hashes).
    - No secrets committed; config via `.env` (gitignored) if needed.
response_text: |
  Created comprehensive specification for the My AI Employee (Hackathon Zero) project, including:
  - User scenarios and testing requirements
  - Functional requirements (FR-001 through FR-015)
  - Key entities definitions
  - Success criteria with measurable outcomes (SC-001 through SC-008)
  - Edge cases handling
  - Quality assurance checklist
outcome: |
  Specification document created at specs/001-bronze-ai-employee/spec.md with all required sections.
  Checklist created at specs/001-bronze-ai-employee/checklists/requirements.md.
  PHR record created for tracking this work.
evaluation: |
  The specification meets all requirements with clearly defined user stories,
  testable functional requirements, and measurable success criteria.
  The document adheres to the bronze tier constraints and focuses on user value
  without implementation details.
---