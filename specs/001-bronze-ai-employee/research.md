# Research: My AI Employee (Bronze Tier)

## Overview
This document captures the research and decision-making process for implementing the Bronze tier AI employee with Obsidian vault integration, watchers, and Claude Code skills.

## Key Decisions Made

### 1. Watcher Selection: Filesystem vs Gmail
**Decision**: Implement filesystem watcher (monitoring a designated folder) rather than Gmail watcher for initial Bronze tier implementation.

**Rationale**:
- Filesystem monitoring is simpler to implement and test
- Avoids complex OAuth setup and Gmail API integration
- Lower barrier to entry for initial setup
- Still fulfills the core requirement of detecting new items

**Alternatives considered**:
- Gmail watcher: Would require OAuth flow, API quotas, and more complex error handling
- Database watcher: Not applicable to this use case
- Webhook-based watcher: Would require external services (violates Bronze tier constraints)

### 2. BaseWatcher Pattern Implementation
**Decision**: Use the BaseWatcher pattern as specified in requirements for the watcher implementation.

**Rationale**:
- Provides a standardized interface for different types of watchers
- Enables easy extension to other watcher types in the future
- Follows established patterns in the codebase

**Alternatives considered**:
- Custom standalone watcher: Would lack extensibility and standardization
- Third-party watcher libraries: Might not integrate well with Claude Code skills

### 3. Claude Code Agent Skill Integration
**Decision**: Implement the process-action-items skill as specified in the existing agent skill structure at `.claude/skills/process-action-items/`.

**Rationale**:
- Aligns with the constitution requirement for Agent Skills for all AI behavior
- Leverages existing Claude Code infrastructure
- Provides a clean separation between watcher detection and AI processing

**Alternatives considered**:
- Inline prompting: Would violate constitution requirements
- Standalone AI service: Would exceed Bronze tier scope

### 4. Obsidian Vault Structure
**Decision**: Implement the required folder structure: Inbox/, Needs_Action/, Done/, Plans/ with Dashboard.md and Company_Handbook.md.

**Rationale**:
- Directly satisfies constitution requirements
- Provides clear separation of concerns for different stages of processing
- Enables easy tracking of system state

**Alternatives considered**:
- Different folder names: Would not align with user stories and specifications
- Flat structure: Would lack organization and clarity

### 5. Configuration via Environment Variables
**Decision**: Store all configuration in .env file as specified in requirements.

**Rationale**:
- Aligns with constitution requirement for secure configuration
- Prevents secrets from being committed to the repository
- Provides flexibility for different user setups

**Alternatives considered**:
- Configuration in vault files: Would violate constitution's secure configuration principles
- Hardcoded configuration: Would not allow for customization

### 6. Processing State Management
**Decision**: Use YAML frontmatter in action item files to track processing state (type, received timestamp, status, priority).

**Rationale**:
- Enables reliable tracking of processing state
- Maintains metadata alongside content
- Follows Obsidian conventions
- Supports the requirement to prevent duplicate processing

**Alternatives considered**:
- Separate tracking files: Would create additional complexity
- Filename-based tracking: Would be less reliable and harder to parse

## Best Practices Identified

### File Handling
- Preserve YAML frontmatter when moving files between directories
- Use atomic file operations to prevent corruption during concurrent access
- Include error handling for file permission issues

### Error Resilience
- Implement retry logic for transient failures
- Continue operation after errors rather than crashing
- Log errors appropriately without exposing sensitive information

### Duplicate Prevention
- Track processed item IDs/hashes to prevent duplicate file creation
- Use file hashes or timestamps to identify previously processed items
- Implement idempotent operations where possible

## Technology Stack Research

### Python 3.13+
- Latest Python version provides newest features and security patches
- Good ecosystem for file watching and system integration
- Compatible with Claude Code requirements

### File Watching Libraries
- watchdog library: Most mature and cross-platform Python file watching solution
- Standard choice for file system monitoring in Python applications
- Good performance and reliability characteristics

### Obsidian Integration
- Standard file system operations sufficient for Obsidian vault integration
- No special Obsidian API needed - just structured file operations
- Markdown files with YAML frontmatter are standard and well-supported

## Unknowns Resolved
All requirements specified in the feature specification have been clarified and incorporated into the implementation approach.