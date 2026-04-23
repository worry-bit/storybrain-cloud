# Phase 1 Minimal Loop

## What Exists Now

The first runnable loop is intentionally small:

`request -> filter extraction -> safety input gate -> story retrieval -> retrieval trace -> controlled narration -> output safety gate -> optional mock TTS -> audit`

Implemented capabilities:

- FastAPI service.
- 1,000 deterministic mock stories generated locally.
- Metadata-aware retrieval for age, duration, theme, mood, and educational goal.
- Cited answer with retrieval trace id.
- Input, retrieval, and output safety decisions.
- Mock TTS provider.
- Admin endpoints for sessions, retrieval traces, and risk events.
- Next.js demo/admin source baseline.
- PostgreSQL + pgvector Docker schema and persistent store baseline.
- Python CI template in `docs/ci/github-actions-api-tests.yml`.
- Next.js build baseline.

## Why The Store Starts In Memory

The in-memory store makes the first loop easy to run and test without Docker. This avoids a common Phase 1 failure mode: spending all early time on infrastructure before the product loop is visible.

The Postgres schema and `PostgresStoryStore` are now present. Local API tests still default to memory for speed, while Docker-based smoke tests can validate persistent sessions, traces, citations, safety decisions, and audit logs.

## How To Validate

Run:

```bash
.venv/bin/python -m pytest
```

The tests cover:

- Mock corpus seeding.
- Story search and narration.
- Citations and retrieval trace.
- Mock TTS.
- Admin session trace.
- Refusal path and risk event visibility.

Run the persistent smoke path when Docker is available:

```bash
docker compose up -d postgres
PYTHONPATH=apps/api:packages/orchestration:packages/rag:packages/safety:packages/speech:packages/shared \
  DATABASE_URL=postgresql://storybrain:storybrain@localhost:5432/storybrain \
  STORYBRAIN_STORAGE_BACKEND=postgres \
  .venv/bin/python scripts/smoke_postgres_flow.py
```

Run the API through Docker Compose:

```bash
docker compose up -d postgres api
curl --noproxy "*" http://127.0.0.1:8000/health
```

## Known Gaps

- The retrieval scorer is deterministic and explainable, not a production embedding/rerank stack.
- The controlled narration is template-based; later phases will move this into LangGraph nodes with provider-backed LLM calls.
- The GitHub token used in this session does not have `workflow` scope, so the CI file is stored as a template instead of being pushed to `.github/workflows`.
- Docker Compose can build the API with the classic builder; the local Docker install warns that the buildx plugin is not installed, but the current API image still builds.

## Next Step

Move retrieval ranking into a cleaner repository interface, then add production-grade embedding provider and reranker boundaries.
