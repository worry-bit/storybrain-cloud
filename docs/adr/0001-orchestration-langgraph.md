# ADR 0001: Use LangGraph As The Main Orchestration Layer

## Status

Accepted for v1.

## Decision

Use LangGraph as the main workflow orchestration layer for story retrieval, safety gates, controlled narration, citation building, optional TTS, and audit logging.

## Why

The main product needs explicit and inspectable state transitions. A children's content system must be able to answer:

- Which safety gate ran?
- Which retrieval candidates were used?
- Which prompt template version generated the output?
- Where can a human review or policy node be inserted?

LangGraph fits this better than a simple chain abstraction because graph nodes and state transitions are first-class design objects.

## Alternatives

- Plain LangChain chains: faster for demos, weaker for governed workflow boundaries.
- Custom Python workflow engine: maximum control, too much infrastructure work for Phase 1.
- Temporal: strong durable execution, overkill for v1 and adds operational complexity.
- OpenAI Agents SDK as main runtime: useful for agent behavior, but the core child-safety workflow should be a constrained graph, not open-ended agency.

## Trade-Off

LangGraph adds framework concepts that contributors must learn. The trade-off is worthwhile because it teaches and enforces controlled agentic workflow design.
