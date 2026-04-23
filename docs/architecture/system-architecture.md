# System Architecture

## Context Diagram

```mermaid
flowchart LR
    Child["Child / Parent Request"] --> Demo["Web Demo"]
    Operator["Operator / Reviewer"] --> Admin["Admin Console"]
    Device["Future Device Channel"] -. reserved API boundary .-> API["StoryBrain Cloud API"]
    Demo --> API
    Admin --> API
    API --> Workflow["Workflow Orchestration"]
    Workflow --> Retrieval["Story Retrieval"]
    Workflow --> Safety["Safety & Governance"]
    Workflow --> Speech["Speech Layer"]
    Retrieval --> Postgres["PostgreSQL + pgvector"]
    Safety --> Postgres
    Speech --> Provider["STT/TTS Providers"]
```

## Layered Architecture

```mermaid
flowchart TB
    subgraph Experience
        Web["Next.js Demo"]
        Admin["Next.js Admin"]
        API["FastAPI API"]
    end
    subgraph Orchestration
        Graph["LangGraph Workflow"]
        Agent["Support Assistant Runtime"]
        PolicyNode["Policy / Review Nodes"]
        State["Session State"]
    end
    subgraph Knowledge
        Ingest["Ingestion Pipeline"]
        Chunk["Chunking + Metadata"]
        Embed["Embeddings"]
        Retrieve["Hybrid Retrieval"]
        Rerank["Rerank"]
        Cite["Citation Builder"]
    end
    subgraph Speech
        STT["STT Provider Interface"]
        TTS["TTS Provider Interface"]
        Normalize["Transcript Normalization"]
        Voice["Voice Profiles"]
    end
    subgraph Governance
        Moderate["Input / Output Moderation"]
        Age["Age Policy"]
        Parent["Parent Policy"]
        Inject["Prompt Injection Defense"]
        Audit["Audit Logging"]
        RBAC["RBAC"]
    end
    subgraph Experiments
        Evals["Offline Evals"]
        PromptOpt["Prompt Experiments"]
        FineTune["Small-task Fine-tuning"]
    end
    Experience --> Orchestration
    Orchestration --> Knowledge
    Orchestration --> Speech
    Orchestration --> Governance
    Knowledge --> Experiments
```

## V1 Data Flow

```mermaid
sequenceDiagram
    participant U as User
    participant API as FastAPI
    participant WF as LangGraph Workflow
    participant SAF as Safety
    participant RAG as Retrieval
    participant LLM as LLM Provider
    participant TTS as TTS Provider
    participant DB as PostgreSQL

    U->>API: story search/narration request
    API->>WF: create session workflow
    WF->>SAF: input moderation and age policy
    SAF-->>WF: allow / rewrite / refuse
    WF->>RAG: metadata filter + retrieval
    RAG->>DB: query stories, chunks, embeddings
    DB-->>RAG: candidates
    RAG-->>WF: ranked candidates + evidence
    WF->>SAF: retrieval safety gate
    WF->>LLM: controlled narration prompt with evidence
    LLM-->>WF: narration script
    WF->>SAF: output safety check
    WF->>TTS: synthesize optional audio
    WF->>DB: audit, traces, citations, safety decisions
    WF-->>API: answer, script, citations, trace ids
    API-->>U: response
```

## Module Boundaries

- Orchestration owns state transitions, not provider details.
- RAG owns retrieval evidence and citations, not final policy decisions.
- Safety owns policy decisions, not story ranking.
- Speech owns STT/TTS provider behavior, not story workflow logic.
- Admin reads traces and decisions; it must not bypass workflow gates.

## Scaling Path

For 1,000 stories, PostgreSQL + pgvector is enough and keeps operations simple. For 100,000 stories:

- Keep PostgreSQL as source of truth for stories, policies, users, audit, and structured metadata.
- Split retrieval into a dedicated service if ANN latency or indexing overhead becomes limiting.
- Add a search engine for lexical/hybrid retrieval if keyword precision becomes important.
- Add Redis or a task queue only after measured latency or concurrency pressure appears.
