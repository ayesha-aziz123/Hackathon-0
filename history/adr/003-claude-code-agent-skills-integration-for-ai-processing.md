---
status: accepted
date: 2026-01-19
---

# ADR-003: Claude Code Agent Skills Integration for AI Processing

## Context

The AI employee system needs to process action items using AI capabilities to generate structured plans with actionable steps. The constitution mandates that all AI behavior must be expressed as Claude Code Agent Skills. We need to decide how to structure this integration and implement the processing workflow.

## Decision

We will implement AI processing through Claude Code Agent Skills with the following approach:

- Create a `process-action-items` skill in `.claude/skills/process-action-items/`
- The skill will read action items from the `Needs_Action/` folder
- Process items according to rules defined in `Company_Handbook.md`
- Generate structured plan files with actionable checkboxes in the `Plans/` folder
- Move processed items from `Needs_Action/` to `Done/` folder
- Update `Dashboard.md` with system status after processing

The skill will follow the contract defined in `specs/001-bronze-ai-employee/contracts/process-action-items-contract.md`

## Alternatives Considered

**Inline Prompting:**
- Embed AI prompts directly in the application code
- Simpler initial implementation
- Rejected as it violates the constitution requirement for Agent Skills

**Standalone AI Service:**
- Create a separate AI service or API endpoint
- More scalable and reusable
- Rejected as it exceeds Bronze tier scope and violates local-first principles

**Different AI Framework:**
- Use a different AI integration approach
- More control over AI interactions
- Rejected as it conflicts with the Claude Code Agent Skills requirement

**Rule-based Processing:**
- Implement static rule processing without AI
- Predictable and controllable
- Rejected as it doesn't meet the AI employee concept requirements

## Consequences

**Positive:**
- Aligns with constitution requirements for Agent Skills
- Leverages existing Claude Code infrastructure
- Clean separation between watcher detection and AI processing
- Extensible for future AI capabilities
- Consistent with Claude Code ecosystem

**Negative:**
- Dependency on Claude Code ecosystem
- May be harder to test and debug than inline processing
- Requires Claude Code setup and configuration
- Potentially less predictable AI outputs

## References

- Feature specification: `specs/001-bronze-ai-employee/spec.md`
- Implementation plan: `specs/001-bronze-ai-employee/plan.md`
- Research document: `specs/001-bronze-ai-employee/research.md`
- Contract: `specs/001-bronze-ai-employee/contracts/process-action-items-contract.md`
- Data model: `specs/001-bronze-ai-employee/data-model.md`