# ADR 0002: Use PostgreSQL + pgvector For V1

## Status

Accepted for v1.

## Decision

Use PostgreSQL as the primary database and pgvector for vector embeddings.

## Why

V1 starts with about 1,000 stories. At this scale, separate vector infrastructure would be more operational burden than product value. PostgreSQL supports:

- Structured story metadata.
- JSONB for extensible tags.
- Audit logs and governance data.
- RBAC-related tables.
- Vector similarity search through pgvector.

## Alternatives

- Pinecone, Weaviate, Milvus, or Qdrant from day one: useful at larger scale, but over-designed for the v1 demo and increases open-source setup friction.
- SQLite + local vector index: simple but weaker for enterprise-style data modeling and future scaling.
- Elasticsearch/OpenSearch only: strong keyword search, not sufficient alone for embedding-based semantic retrieval.

## Trade-Off

PostgreSQL + pgvector may not remain optimal at 100,000+ stories with heavy concurrent retrieval. The planned evolution is to keep PostgreSQL as source of truth and split retrieval into a dedicated service when metrics justify it.
