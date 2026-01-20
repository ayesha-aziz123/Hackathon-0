---
status: accepted
date: 2026-01-19
---

# ADR-001: Bronze Tier AI Employee Architecture

## Context

The team needs to build an AI employee system that monitors external sources for new items and processes them using AI capabilities. The requirements specify a Bronze tier implementation focusing on local file operations with an Obsidian vault as the source of truth, Claude Code integration, and a watcher pattern for detection.

We need to establish the core architectural approach that balances simplicity for the initial implementation while maintaining extensibility for future tiers.

## Decision

We will implement a Bronze tier AI employee with the following architectural components:

**Technology Stack:**
- Python 3.13+ as the primary language
- BaseWatcher pattern for extensible watcher implementations
- Claude Code Agent Skills framework for AI processing
- Obsidian vault (local Markdown files) as the data store
- Environment variables (.env) for configuration

**Data Architecture:**
- File-based storage using Obsidian vault structure:
  - `Inbox/`, `Needs_Action/`, `Done/`, `Plans/` folders
  - `Dashboard.md` for system status
  - `Company_Handbook.md` for processing rules
- YAML frontmatter in action items for metadata tracking
- Separate deduplication state file outside the vault

**Processing Flow:**
- Filesystem watcher detects new items in monitored folder
- Creates action item files in `Needs_Action/` with YAML frontmatter
- Claude Code skill processes action items into structured plans
- Updates `Dashboard.md` with system status
- Moves processed items to `Done/` folder

## Alternatives Considered

**Gold/Silver Tier Implementation:**
- Include MCP servers and external actions from the start
- More complex but would provide broader capabilities immediately
- Rejected due to scope creep and complexity for initial implementation

**Database-backed Storage:**
- Use SQLite or PostgreSQL instead of file-based storage
- More robust querying capabilities
- Rejected as it violates the local-first vault principle and adds unnecessary complexity

**Different AI Framework:**
- Custom AI integration vs Claude Code Agent Skills
- More control over AI interactions
- Rejected as it violates the constitution requirement for Claude Code Agent Skills

**Cloud-based Architecture:**
- Hosted solution with cloud storage
- Better collaboration and accessibility
- Rejected as it violates the local-first principle and Bronze tier constraints

## Consequences

**Positive:**
- Simple, understandable architecture focused on core requirements
- Extensible to future tiers while maintaining core patterns
- Leverages familiar technologies (Python, Markdown, Obsidian)
- Local-first approach ensures privacy and control
- Clear separation of concerns between watcher, AI processing, and data storage

**Negative:**
- Limited to single-user local operation initially
- File-based storage may have performance limitations at scale
- Dependency on Claude Code ecosystem
- May require significant refactoring for networked/multi-user features

## References

- Feature specification: `specs/001-bronze-ai-employee/spec.md`
- Implementation plan: `specs/001-bronze-ai-employee/plan.md`
- Data model: `specs/001-bronze-ai-employee/data-model.md`
- Research document: `specs/001-bronze-ai-employee/research.md`