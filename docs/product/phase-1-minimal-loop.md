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
- PostgreSQL + pgvector Docker schema baseline.
- Python CI template in `docs/ci/github-actions-api-tests.yml`.

## Why The Store Starts In Memory

The in-memory store makes the first loop easy to run and test without Docker. This avoids a common Phase 1 failure mode: spending all early time on infrastructure before the product loop is visible.

The Postgres schema is already present so the next implementation step can replace the in-memory store behind the same interface.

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

## Known Gaps

- The API repository is not yet wired to PostgreSQL persistence.
- The retrieval scorer is deterministic and explainable, not a production embedding/rerank stack.
- The controlled narration is template-based; later phases will move this into LangGraph nodes with provider-backed LLM calls.
- The web app source exists, but package installation/build should be re-verified in an environment where npm completes normally.
- The GitHub token used in this session does not have `workflow` scope, so the CI file is stored as a template instead of being pushed to `.github/workflows`.

## Next Step

Wire `InMemoryStoryStore` behind a formal repository interface and add a `PostgresStoryStore` using the existing pgvector schema.
