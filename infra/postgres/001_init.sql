CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS stories (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    language TEXT NOT NULL DEFAULT 'zh-CN',
    source_type TEXT NOT NULL DEFAULT 'mock',
    license TEXT NOT NULL,
    age_min INTEGER NOT NULL,
    age_max INTEGER NOT NULL,
    estimated_duration_seconds INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'active',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS story_metadata (
    story_id TEXT PRIMARY KEY REFERENCES stories(id) ON DELETE CASCADE,
    themes TEXT[] NOT NULL DEFAULT '{}',
    characters TEXT[] NOT NULL DEFAULT '{}',
    mood TEXT[] NOT NULL DEFAULT '{}',
    educational_goals TEXT[] NOT NULL DEFAULT '{}',
    sensitive_topics TEXT[] NOT NULL DEFAULT '{}',
    style_tags TEXT[] NOT NULL DEFAULT '{}',
    metadata_json JSONB NOT NULL DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS story_chunks (
    id TEXT PRIMARY KEY,
    story_id TEXT NOT NULL REFERENCES stories(id) ON DELETE CASCADE,
    chunk_index INTEGER NOT NULL,
    content TEXT NOT NULL,
    embedding vector(8),
    token_count INTEGER NOT NULL,
    safety_level TEXT NOT NULL DEFAULT 'safe',
    metadata_json JSONB NOT NULL DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS sessions (
    id TEXT PRIMARY KEY,
    mode TEXT NOT NULL,
    child_age INTEGER,
    status TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS messages (
    id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    role TEXT NOT NULL,
    content TEXT NOT NULL,
    content_redacted TEXT,
    safety_decision_id TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS retrieval_traces (
    id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE,
    query TEXT NOT NULL,
    filters_json JSONB NOT NULL DEFAULT '{}',
    candidate_ids TEXT[] NOT NULL DEFAULT '{}',
    rerank_scores_json JSONB NOT NULL DEFAULT '{}',
    failure_reason TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS citations (
    id TEXT PRIMARY KEY,
    retrieval_trace_id TEXT NOT NULL REFERENCES retrieval_traces(id) ON DELETE CASCADE,
    story_id TEXT NOT NULL REFERENCES stories(id),
    chunk_id TEXT NOT NULL REFERENCES story_chunks(id),
    display_text TEXT NOT NULL,
    source_license TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS safety_decisions (
    id TEXT PRIMARY KEY,
    session_id TEXT REFERENCES sessions(id) ON DELETE CASCADE,
    stage TEXT NOT NULL,
    decision TEXT NOT NULL,
    risk_categories TEXT[] NOT NULL DEFAULT '{}',
    policy_version TEXT NOT NULL,
    reason TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS policies (
    id TEXT PRIMARY KEY,
    policy_type TEXT NOT NULL,
    version TEXT NOT NULL,
    rules_json JSONB NOT NULL DEFAULT '{}',
    status TEXT NOT NULL DEFAULT 'active',
    created_by TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS prompt_templates (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    version TEXT NOT NULL,
    template TEXT NOT NULL,
    variables_schema JSONB NOT NULL DEFAULT '{}',
    status TEXT NOT NULL DEFAULT 'draft',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS evaluations (
    id TEXT PRIMARY KEY,
    eval_type TEXT NOT NULL,
    dataset_ref TEXT NOT NULL,
    config_json JSONB NOT NULL DEFAULT '{}',
    metrics_json JSONB NOT NULL DEFAULT '{}',
    artifact_uri TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS audit_logs (
    id TEXT PRIMARY KEY,
    actor_id TEXT,
    action TEXT NOT NULL,
    resource_type TEXT NOT NULL,
    resource_id TEXT NOT NULL,
    event_json JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY,
    email TEXT NOT NULL UNIQUE,
    display_name TEXT NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS roles (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    permissions_json JSONB NOT NULL DEFAULT '{}'
);

CREATE INDEX IF NOT EXISTS idx_stories_age_range ON stories (age_min, age_max);
CREATE INDEX IF NOT EXISTS idx_stories_duration ON stories (estimated_duration_seconds);
CREATE INDEX IF NOT EXISTS idx_stories_status ON stories (status);
CREATE INDEX IF NOT EXISTS idx_story_chunks_story_id ON story_chunks (story_id);
CREATE INDEX IF NOT EXISTS idx_story_chunks_safety ON story_chunks (safety_level);
CREATE INDEX IF NOT EXISTS idx_story_chunks_embedding ON story_chunks USING hnsw (embedding vector_cosine_ops);
CREATE INDEX IF NOT EXISTS idx_retrieval_traces_session ON retrieval_traces (session_id);
CREATE INDEX IF NOT EXISTS idx_safety_decisions_session ON safety_decisions (session_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_resource ON audit_logs (resource_type, resource_id);
