# ADR 0003: Runtime Framework Boundaries

## Status

Accepted for v1.

## Decision

- Use FastAPI for the backend API.
- Use Next.js for the web demo and admin console.
- Use LangGraph for main workflow orchestration.
- Use LangChain only as optional integration glue.
- Use OpenAI Agents SDK for later support-assistant style agents, not the core child-facing workflow.
- Use DSPy only in the experiment/optimization layer.
- Use LlamaIndex only as optional retrieval/eval helper, not the system orchestrator.

## Why

FastAPI keeps the backend close to Python ML/RAG/speech tooling while preserving typed API contracts. Next.js is suitable for a polished demo plus admin console in one app. LangGraph provides explicit workflow control.

The other frameworks are useful, but each should sit where it creates value without owning the business runtime.

## Alternatives And Rejections

- Node backend: good for web teams, weaker alignment with ML experimentation.
- Full LangChain runtime: fast to build but harder to reason about in safety-critical workflow boundaries.
- LlamaIndex as total architecture: strong data framework, but not the main policy/workflow engine.
- DSPy online runtime: optimization logic should not be mixed into production path until proven.

## Learning Value

This boundary teaches an important senior-level skill: using frameworks as tools, not letting frameworks become the architecture.
