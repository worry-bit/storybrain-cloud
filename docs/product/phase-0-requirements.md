# Phase 0 Requirements And Scope

## Product Name

Recommended name: **StoryBrain Cloud**

Subtitle: cloud AI orchestration and knowledge engine for kid-safe story experiences.

## Product Positioning

StoryBrain Cloud is not a hardware project and not a generic chatbot. It is a cloud-side AI capability platform for AI toys and children's content devices.

It demonstrates:

- Enterprise-grade agent and workflow design.
- Realistic product boundaries.
- RAG, evaluation, safety, speech abstraction, and model optimization practices.

## Primary Users

- Child user: indirectly receives safe story narration.
- Parent: configures age, risk, duration, and content preferences.
- Operator/content reviewer: reviews traces, failures, risky sessions, prompts, policies, and metadata.
- Support/content team: asks internal questions about retrieval failures, safety blocks, and content feedback.
- Developer/ML engineer: extends providers, evaluates prompts, and runs model experiments.

## V1 Demo Line

`Text request -> intent extraction -> metadata filtering -> story retrieval -> rerank -> safety gate -> controlled narration -> citations -> optional TTS -> audit record`

V1 must include:

- Text input.
- Story retrieval.
- Metadata filtering for age, theme, duration, mood, and educational goal.
- Cited answer.
- Safety filtering.
- Controlled narration script.
- At least one TTS provider interface and one mock provider.
- Session and audit records.
- Admin view for results and evidence.

V1 must not include:

- Complex multi-agent negotiation.
- Large-scale commercial multi-tenancy.
- Realtime end-to-end voice calls.
- mini-MoE.
- Device SDKs or transport protocols.

## V2

- STT support.
- Multiple speech providers and optional fallback.
- A/B prompt and routing evaluation.
- Enterprise support assistant over internal knowledge.
- More complete admin workflows.

## V3

- One proven small-task fine-tuning capability integrated behind evaluation gates.
- Larger corpus scaling path.
- Operational analytics and policy governance.

## Success Criteria

- The demo is explainable in five minutes.
- Every user-facing answer can show retrieval evidence.
- Safety decisions are inspectable.
- Provider swaps do not change business workflows.
- The project can run locally without private enterprise infrastructure.
