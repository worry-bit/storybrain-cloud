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
