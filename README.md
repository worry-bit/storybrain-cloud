# StoryBrain Cloud

Cloud AI orchestration and knowledge engine for kid-safe story experiences.

StoryBrain Cloud is a cloud-side AI platform for AI toys and children's content devices. It focuses on controlled story retrieval, workflow orchestration, RAG, safety governance, speech provider abstraction, evaluation, and model experiments.

The project deliberately does **not** implement device firmware, realtime device transport, hardware drivers, or an open-ended child companion bot.

## Product Positioning

The v1 demo has one strong storyline:

> Intelligent retrieval and controlled narration over about 1,000 children's stories.

Given a request such as "tell a 5-year-old a bedtime story about courage", the system should:

1. Understand the request.
2. Retrieve story candidates with metadata filters.
3. Apply age and safety policies.
4. Generate a controlled narration script grounded in citations.
5. Optionally synthesize audio through a TTS provider.
6. Record retrieval traces, citations, safety decisions, and audit logs.

## Scope

In scope:

- Cloud API and admin/demo web app.
- Story ingestion, metadata extraction, retrieval, reranking, and citations.
- Controlled LangGraph workflow for story search and narration.
- Safety policies, parent policies, audit logging, and RBAC design.
- STT/TTS provider abstraction with mock/local and cloud provider slots.
- Evaluation, prompt experiments, and small-task model optimization.

Out of scope:

- Device SDKs and firmware.
- Realtime device transport protocols.
- Hardware audio/video streaming.
- Complex multi-device networking.
- Unbounded child companionship or virtual-relative experiences.

## Architecture Layers

```mermaid
flowchart TB
    User["Child / Parent / Operator"] --> Web["Experience Layer: Web Demo + Admin"]
    Web --> API["FastAPI Cloud API"]
    API --> Orchestration["Orchestration Layer: LangGraph Workflows"]
    Orchestration --> Safety["Safety & Governance"]
    Orchestration --> RAG["Knowledge & Retrieval"]
    Orchestration --> Speech["Speech Provider Abstraction"]
    RAG --> DB["PostgreSQL + pgvector"]
    Safety --> Audit["Audit Logs"]
    Speech --> TTS["TTS Provider"]
    Speech --> STT["STT Provider"]
    Orchestration --> Evals["Evaluation & Model Experiments"]
```

## Monorepo Layout

```text
apps/
  api/                  FastAPI service
  web/                  Next.js demo and admin console
packages/
  orchestration/        LangGraph workflows and state models
  agents/               Controlled agent helpers and support assistant
  rag/                  Ingestion, retrieval, rerank, citations
  safety/               Moderation, age policy, parent policy, audit
  speech/               STT/TTS provider interfaces and adapters
  evals/                Offline evaluation and prompt/model experiments
  shared/               Shared schemas and contracts
ml/                     Fine-tuning, distillation, and benchmark experiments
infra/                  Docker Compose, deployment notes, env examples
docs/                   Architecture, ADRs, security, product, backlog
scripts/                Developer and data utility scripts
```

## Phase Roadmap

- Phase 0: Requirements, architecture, ADRs, threat model, data model, backlog, and learning notes.
- Phase 1: Minimal runnable system with FastAPI, Next.js, PostgreSQL + pgvector, ingestion, retrieval, cited answer, safety skeleton, speech abstraction, audit, Docker Compose, CI, and tests.
- Phase 2: Metadata filtering, rerank, controlled narration workflow, admin console, risk audit, prompt/eval panel, optional STT and provider fallback.
- Phase 3: One clearly scoped model optimization experiment with an evaluation report.
- Phase 4: Optional `labs/mini-moe` research design only. It is not a business dependency.

## Open Source Boundary

This repository must not include:

- Secrets, API keys, tokens, or private endpoints.
- Private children's content, enterprise datasets, or personal data.
- Real child conversation logs.
- Provider-specific credentials.
- Any data that cannot be redistributed under a clear license.

Use mock data or explicitly open-licensed datasets only.

## Current Status

Phase 1 minimal loop is now started. The API can run a deterministic local demo over a 1,000-story mock corpus:

- request understanding through lightweight filter extraction
- metadata-aware story retrieval
- cited response
- safety decisions
- mock TTS
- session, retrieval trace, and audit records

## Local Development

Create the Python environment and run API tests:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/python -m pytest
```

Run the API:

```bash
PYTHONPATH=apps/api:packages/orchestration:packages/rag:packages/safety:packages/speech:packages/shared \
  .venv/bin/uvicorn storybrain_api.main:app --reload
```

Try the story endpoint:

```bash
curl -X POST http://localhost:8000/v1/story/search-and-narrate \
  -H "Content-Type: application/json" \
  -d '{"query":"给 5 岁小朋友讲一个关于勇气的睡前故事，不要太刺激","include_tts":true}'
```

Run the web app after installing its dependencies:

```bash
npm install --prefix apps/web
npm run dev --prefix apps/web
```

The local Docker baseline is defined in `docker-compose.yml`. This environment expects Docker to be installed locally.

Run with PostgreSQL persistence:

```bash
docker compose up -d postgres
PYTHONPATH=apps/api:packages/orchestration:packages/rag:packages/safety:packages/speech:packages/shared \
  DATABASE_URL=postgresql://storybrain:storybrain@localhost:5432/storybrain \
  STORYBRAIN_STORAGE_BACKEND=postgres \
  .venv/bin/python scripts/seed_mock_stories.py
PYTHONPATH=apps/api:packages/orchestration:packages/rag:packages/safety:packages/speech:packages/shared \
  DATABASE_URL=postgresql://storybrain:storybrain@localhost:5432/storybrain \
  STORYBRAIN_STORAGE_BACKEND=postgres \
  .venv/bin/uvicorn storybrain_api.main:app --reload
```

The GitHub Actions API test workflow is stored as `docs/ci/github-actions-api-tests.yml`. Move it to `.github/workflows/ci.yml` when pushing with a token that has the `workflow` scope.
