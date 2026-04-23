# apps/api

FastAPI service for StoryBrain Cloud.

Phase 1 now includes:

- Health endpoint.
- Story search and narration API.
- Session and audit APIs.
- Mock TTS endpoint.
- In-memory store seeded with 1,000 open-source-safe mock stories.
- Tests.

## Run

Memory mode:

```bash
PYTHONPATH=apps/api:packages/orchestration:packages/rag:packages/safety:packages/speech:packages/shared \
  .venv/bin/uvicorn storybrain_api.main:app --reload
```

PostgreSQL mode:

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

Docker Compose mode:

```bash
docker compose up -d postgres api
curl --noproxy "*" http://127.0.0.1:8000/health
```

## Test

```bash
.venv/bin/python -m pytest
```
