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

```bash
PYTHONPATH=apps/api:packages/orchestration:packages/rag:packages/safety:packages/speech:packages/shared \
  .venv/bin/uvicorn storybrain_api.main:app --reload
```

## Test

```bash
.venv/bin/python -m pytest
```
