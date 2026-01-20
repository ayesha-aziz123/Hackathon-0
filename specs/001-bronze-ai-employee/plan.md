# Implementation Plan: My AI Employee (Bronze Tier)

**Branch**: `001-bronze-ai-employee` | **Date**: 2026-01-19 | **Spec**: [C:/Users/HP/Desktop/Hackathon-0/specs/001-bronze-ai-employee/spec.md](file:///C:/Users/HP/Desktop/Hackathon-0/specs/001-bronze-ai-employee/spec.md)
**Input**: Feature specification from `/specs/001-bronze-ai-employee/spec.md`

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Implementation of a Bronze tier AI employee that monitors external sources (filesystem folder) for new items, creates action items in an Obsidian vault, and processes them using Claude Code agent skills. The system includes a filesystem watcher based on the BaseWatcher pattern, Claude Code integration for processing action items into structured plans, and maintains the required vault structure with proper state management to prevent duplicates.

## Technical Context

<!--
  ACTION REQUIRED: Replace the content in this section with the technical details
  for the project. The structure here is presented in advisory capacity to guide
  the iteration process.
-->

**Language/Version**: Python 3.13+ (as specified in user requirements)
**Primary Dependencies**: BaseWatcher pattern for watcher implementation, Claude Code Agent Skills framework, Obsidian markdown file handling
**Storage**: Local filesystem (Obsidian vault structure with markdown files in designated folders)
**Testing**: pytest (as specified in constitution)
**Target Platform**: Cross-platform (Windows, macOS, Linux) - local file system operations
**Project Type**: Single project with watcher service and agent skills
**Performance Goals**: Watcher should detect new items within 60 seconds (default check interval), process-action-items skill should respond within reasonable time for user interaction
**Constraints**: Bronze tier scope (read-only vault operations, no external actions), must follow vault safety principles to prevent data loss, secure configuration handling
**Scale/Scope**: Single-user local vault system, designed for personal productivity assistance

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Bronze-First Scope Compliance
- ✅ Building strictly to Bronze tier first: Implementing Obsidian vault, one watcher, Claude vault I/O, and skills
- ✅ NOT introducing MCP servers or external actions in Bronze: Focusing on read-only operations
- ✅ Allowing Plans/ folder as recommended

### Local-First Vault as Source of Truth
- ✅ Storing operational state and artifacts in local markdown inside the vault
- ✅ Implementing required vault structure: Inbox/, Needs_Action/, Done/, Dashboard.md, Company_Handbook.md
- ✅ Using repo vault path convention: My_AI_Employee/AI_Employee_Vault/

### Agent Skills for All AI Behavior
- ✅ Implementing AI workflows via skills under .claude/skills/
- ✅ Ensuring ability to run all automation via Claude Code prompts invoking skills
- ✅ Avoiding hidden manual steps other than starting the watcher process

### Vault Safety and Non-Destructive Operations
- ✅ NOT deleting user-authored vault content
- ✅ Preserving YAML frontmatter when moving/processing markdown action items
- ✅ Preferring append/section updates over full-file rewrites (especially for Dashboard.md)
- ✅ Will ask for clarification when the vault root is ambiguous or when an edit risks overwriting user notes

### Secure Configuration and Secrets Hygiene
- ✅ NOT committing secrets
- ✅ Storing credentials/configuration in .env (gitignored) or OS secret stores
- ✅ Will redact sensitive values from logs and example files

### Testable, Minimal, Reliable Implementation
- ✅ Preferring minimal diffs and avoiding unrelated refactors
- ✅ Making the watcher resilient: logging errors, continuing to run, and preventing duplicates (tracked IDs/hashes)
- ✅ Providing deterministic end-to-end validation steps for Bronze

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
My_AI_Employee/
└── AI_Employee_Vault/       # Obsidian vault structure
    ├── Inbox/
    ├── Needs_Action/
    ├── Done/
    ├── Plans/
    ├── Dashboard.md
    └── Company_Handbook.md

.claude/
└── skills/
    └── process-action-items/    # Claude Code Agent Skill

watchers/
├── __init__.py
├── base_watcher.py              # BaseWatcher pattern implementation
├── filesystem_watcher.py        # Filesystem watcher implementation
└── state_manager.py             # Deduplication state management

.env                           # Configuration (gitignored)
```

**Structure Decision**: Single project with dedicated watcher module and Claude Code agent skill. The core data model consists of markdown files in the Obsidian vault structure, with a separate deduplication state file maintained outside the vault to prevent duplicate processing.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| [e.g., 4th project] | [current need] | [why 3 projects insufficient] |
| [e.g., Repository pattern] | [specific problem] | [why direct DB access insufficient] |
