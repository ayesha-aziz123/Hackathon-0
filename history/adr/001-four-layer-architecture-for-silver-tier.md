# ADR: Silver Tier Four-Layer Architecture

## Status
Proposed

## Context
We need to implement the Silver Tier Personal AI Employee that extends Bronze tier with multi-channel monitoring (Gmail, WhatsApp, LinkedIn) and Human-in-the-Loop (HITL) approval workflow. The architecture must handle perception (monitoring multiple channels), reasoning (processing with Claude Code), action (executing external actions via MCP servers), and orchestration (coordinating the workflow).

## Decision
We will implement a four-layer architecture consisting of:

1. **Perception Layer**: Multiple specialized watchers (Gmail, WhatsApp, LinkedIn, filesystem) that detect events and create action items
2. **Reasoning Layer**: Claude Code with existing skills that processes action items and creates plans/approval requests
3. **Action Layer**: FastMCP servers that execute external actions (email, LinkedIn posts, browser automation)
4. **Orchestration Layer**: Orchestrator that watches the /Approved/ folder and routes to appropriate MCP servers

## Alternatives Considered

### Monolithic Architecture
- **Approach**: Single application handling all responsibilities
- **Pros**: Simpler deployment, fewer moving parts
- **Cons**: Difficult to maintain, harder to scale individual components, failure in one area affects everything

### Two-Tier Architecture (Client-Server)
- **Approach**: Simple client monitoring channels and server executing actions
- **Pros**: Simpler than four layers
- **Cons**: Doesn't properly separate concerns, harder to implement approval workflow, less flexible

### Microservices Architecture
- **Approach**: Each component as completely independent microservice
- **Pros**: Maximum scalability and independence
- **Cons**: Overly complex for this use case, significant operational overhead, harder to develop and test

## Rationale
The four-layer architecture provides the right balance of separation of concerns while maintaining simplicity. It allows:
- Independent scaling and maintenance of each layer
- Clear separation between monitoring, processing, execution, and coordination
- Easy implementation of the required approval workflow
- Backward compatibility with Bronze tier
- Proper error isolation and graceful degradation

## Consequences

### Positive
- Clear separation of responsibilities makes code easier to understand and maintain
- Components can be developed and tested independently
- Failure in one layer doesn't necessarily bring down the entire system
- Easy to add new channels or action types by extending specific layers
- Supports the required approval workflow naturally

### Negative
- More components to deploy and monitor
- More complex initial setup compared to monolithic approach
- Potential for increased latency between layers
- More complex debugging when issues span multiple layers

## Implementation Notes
- Each layer communicates through the Obsidian vault file system following the established patterns from Bronze tier
- MCP servers use FastMCP framework with Pydantic validation
- All external actions follow the approval workflow: Needs_Action → Pending_Approval → Approved → execution → Done/Failed
- Credential sanitization is implemented at the orchestration and action layers
- Retry logic with exponential backoff is implemented for resilience