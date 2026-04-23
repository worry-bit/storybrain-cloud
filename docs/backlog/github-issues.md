# GitHub Issue Backlog

This backlog is written so it can later be copied or imported into GitHub Issues.

## Epic 0: Phase 0 Architecture Baseline

### Issue 0.1: Create repository baseline

Acceptance criteria:

- Monorepo directories exist.
- README explains positioning, scope, roadmap, and open-source boundary.
- AGENTS.md defines contributor and AI agent rules.

### Issue 0.2: Write architecture documentation

Acceptance criteria:

- Context diagram exists.
- Layered architecture diagram exists.
- V1 data flow exists.
- Module boundaries are explicit.

### Issue 0.3: Write data model draft

Acceptance criteria:

- Tables include stories, story_chunks, story_metadata, sessions, messages, retrieval_traces, citations, safety_decisions, policies, prompt_templates, evaluations, audit_logs, users, and roles.
- JSONB and index usage are explained.
- 1000-story and 100000-story paths are both addressed.

### Issue 0.4: Write threat model

Acceptance criteria:

- Child safety risks are covered.
- Prompt injection and retrieval contamination are covered.
- Secrets and open-source boundaries are covered.
- RBAC and audit risks are covered.

### Issue 0.5: Write ADRs

Acceptance criteria:

- LangGraph decision is documented.
- PostgreSQL + pgvector decision is documented.
- Runtime framework boundaries are documented.
- Speech abstraction is documented.
- Model optimization boundary is documented.

## Epic 1: Phase 1 Minimal Runnable System

### Issue 1.1: Initialize FastAPI service

Acceptance criteria:

- Health endpoint exists.
- Typed settings exist.
- API contract placeholder for story search/narration exists.
- Unit test baseline exists.

### Issue 1.2: Initialize Next.js app

Acceptance criteria:

- Demo page exists.
- Admin shell exists.
- API client boundary exists.

### Issue 1.3: Add PostgreSQL + pgvector local infrastructure

Acceptance criteria:

- Docker Compose starts PostgreSQL with pgvector.
- Migration tool is selected.
- Initial schema migration exists.

### Issue 1.4: Build story ingestion MVP

Acceptance criteria:

- Mock/open-license story source format is defined.
- Ingestion writes stories, metadata, chunks, and embeddings.
- Ingestion can be rerun safely in local development.

### Issue 1.5: Build retrieval + cited answer MVP

Acceptance criteria:

- Metadata filters are applied.
- Vector retrieval returns candidate chunks.
- Response includes citations and retrieval trace id.

### Issue 1.6: Add safety policy skeleton

Acceptance criteria:

- Input gate exists.
- Retrieval safety gate exists.
- Output gate exists.
- Safety decisions are stored.

### Issue 1.7: Add speech provider abstraction

Acceptance criteria:

- TTS provider interface exists.
- Mock TTS provider exists.
- One real TTS provider adapter boundary exists without credentials committed.

### Issue 1.8: Add audit baseline

Acceptance criteria:

- Sessions, messages, retrieval traces, citations, and safety decisions are recorded.
- Admin API can read a session trace.

## Epic 2: Phase 2 Mainline Quality

### Issue 2.1: Add reranking

Acceptance criteria:

- Reranker interface exists.
- Baseline reranker is implemented.
- Evaluation compares retrieval with and without reranking.

### Issue 2.2: Implement controlled narration workflow

Acceptance criteria:

- LangGraph workflow includes intent, retrieval, safety, narration, citation, TTS, and audit nodes.
- Workflow state is inspectable.

### Issue 2.3: Build operator admin views

Acceptance criteria:

- Operators can inspect sessions, citations, safety decisions, and failure reasons.
- Risk sessions are visible.

### Issue 2.4: Add prompt and evaluation panel

Acceptance criteria:

- Prompt template versions are visible.
- Eval runs can be inspected.

## Epic 3: Phase 3 Model Experiments

### Issue 3.1: Define one small-task fine-tuning experiment

Acceptance criteria:

- Task is selected based on observed weakness.
- Dataset construction is documented.
- Baseline metrics are recorded.
- Fine-tuned result includes before/after comparison.

### Issue 3.2: Write evaluation report

Acceptance criteria:

- Metrics, dataset, cost, latency, and rollback path are documented.

## Epic 4: Optional Labs

### Issue 4.1: Design labs/mini-moe research note

Acceptance criteria:

- Clearly marked as educational.
- Not imported into production runtime.
- Includes why it is not business-critical.
