# Infrastructure Notes

V1 should be cloud-neutral and local-first:

- Docker Compose for local development.
- PostgreSQL + pgvector as the only required data service at first.
- Optional Redis only after a measured need appears.
- Provider credentials supplied through environment variables, never committed.

Future deployment should remain Kubernetes-ready, but Phase 1 should not require Kubernetes to run.

Planned files for Phase 1:

- `docker-compose.yml`
- `.env.example`
- API Dockerfile
- Web Dockerfile
- Database migration configuration

## Current Baseline

`docker-compose.yml` defines:

- PostgreSQL with pgvector.
- FastAPI service.
- Next.js web service.

`infra/postgres/001_init.sql` creates the Phase 1 schema for stories, chunks, retrieval traces, citations, safety decisions, audit logs, prompt templates, evaluations, users, and roles.

The API defaults to an in-memory store for the first runnable loop. This keeps local tests fast and avoids requiring Docker on every contributor machine. The Postgres schema is ready for the next step: wiring the repository interface to persistent storage.
