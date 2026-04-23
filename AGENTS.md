# AGENTS.md

This file defines collaboration rules for AI agents and human contributors working on StoryBrain Cloud.

## Mission

Build a real, open-source-friendly, interview-ready, enterprise-style cloud AI project for kid-safe story retrieval and controlled narration.

The project should teach architecture thinking. Do not create shallow feature demos or large unreviewable code dumps.

## Non-Negotiable Boundaries

- Do not implement device transport, firmware, hardware drivers, or realtime terminal streaming in the main product.
- Do not build an unbounded child companion agent.
- Do not commit secrets, private datasets, real child logs, or proprietary content.
- Do not claim quality improvements without tests and evaluation.
- Do not add complex agent systems, independent vector databases, mini-MoE, distillation, or quantization unless the phase explicitly justifies the trade-off.

## Engineering Principles

- Start with the v1 demo line: `1000 stories -> retrieval -> safety -> controlled narration -> citation -> optional TTS -> audit`.
- Prefer explicit workflows over hidden agent autonomy.
- Keep adapters replaceable where provider lock-in is a real risk.
- Keep core domain models stable and boring.
- Write deep comments only for non-obvious orchestration, safety, retrieval, or evaluation logic.
- Keep trivial code clean rather than over-commented.

## Review Checklist

Before merging a change, verify:

- The change supports the declared phase.
- Safety and audit behavior are not bypassed.
- Retrieval outputs are evidence-backed when user-facing.
- Provider code uses interfaces rather than leaking vendor logic into workflows.
- Tests or eval cases exist for meaningful behavior.
- Documentation explains the trade-off if the change introduces new infrastructure or framework dependencies.

## Module Ownership

- `apps/api`: public API, auth boundaries, request/response contracts.
- `apps/web`: demo UX and admin/operator console.
- `packages/orchestration`: workflow graph, state transitions, review/approval nodes.
- `packages/rag`: story ingestion, metadata filtering, embeddings, retrieval, rerank, citations.
- `packages/safety`: moderation, age policy, parent policy, prompt injection defense, audit events.
- `packages/speech`: STT/TTS interfaces, mock provider, cloud provider adapters.
- `packages/evals`: offline evals, prompt comparisons, model experiment reports.
- `packages/shared`: shared types, schemas, constants, error models.
- `ml`: isolated model experiments only, never online critical path by default.
- `infra`: local and deployable infrastructure.

## Public Repository Hygiene

Use `.env.example`, never `.env`. Use mock data and redacted logs. Document provider setup without embedding credentials.
