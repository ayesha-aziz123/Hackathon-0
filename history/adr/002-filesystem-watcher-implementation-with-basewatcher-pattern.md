---
status: accepted
date: 2026-01-19
---

# ADR-002: Filesystem Watcher Implementation with BaseWatcher Pattern

## Context

The AI employee system needs to monitor external sources for new items that require attention. The requirements specify using a watcher pattern, and we need to decide which type of watcher to implement for the Bronze tier. We must choose between a filesystem watcher (monitoring a folder for new files) or a Gmail watcher (monitoring email inbox).

Additionally, we need to decide on the implementation approach for the watcher to ensure extensibility and maintainability.

## Decision

We will implement a filesystem watcher using the BaseWatcher pattern with the following specifics:

- Use Python's `watchdog` library for cross-platform file system monitoring
- Implement the BaseWatcher abstract class as the foundation for all watcher types
- Monitor a designated folder for new files
- Create action item files in the `Needs_Action/` folder when new files are detected
- Use file hashes or IDs to prevent duplicate processing
- Implement resilient error handling to continue operation after transient failures

## Alternatives Considered

**Gmail Watcher:**
- Would require OAuth setup, API quotas, and complex error handling
- More feature-rich as it could monitor email directly
- Rejected due to complexity, external dependencies, and Bronze tier constraints

**Custom Standalone Watcher:**
- Simple implementation without abstract base class
- Faster initial development
- Rejected as it would lack extensibility and standardization for future watcher types

**Third-party Watcher Libraries:**
- Could leverage existing solutions
- Less control over implementation details
- Rejected as the BaseWatcher pattern better aligns with extensibility requirements

**Polling-based Approach:**
- Periodically scan folders instead of event-driven watching
- Simpler to implement and debug
- Rejected due to higher resource usage and slower response times

## Consequences

**Positive:**
- Simple, reliable implementation with minimal external dependencies
- Cross-platform compatibility through the watchdog library
- Extensible to other watcher types through the BaseWatcher pattern
- Lower barrier to entry for initial setup and testing
- Aligns with Bronze tier scope constraints

**Negative:**
- Limited to file-based inputs initially
- Requires users to save emails/files to a monitored folder
- May miss items if they're not saved to the monitored location
- Potential race conditions with rapid file creation

## References

- Feature specification: `specs/001-bronze-ai-employee/spec.md`
- Implementation plan: `specs/001-bronze-ai-employee/plan.md`
- Research document: `specs/001-bronze-ai-employee/research.md`
- Data model: `specs/001-bronze-ai-employee/data-model.md`