# Data Model Draft

## Core Tables

### stories

Canonical story records.

Important fields:

- `id`
- `title`
- `language`
- `source_type`
- `license`
- `age_min`
- `age_max`
- `estimated_duration_seconds`
- `status`
- `created_at`
- `updated_at`

Index candidates:

- `(age_min, age_max)`
- `status`
- `language`
- `estimated_duration_seconds`

### story_metadata

Structured and semi-structured story descriptors.

Important fields:

- `story_id`
- `themes`
- `characters`
- `mood`
- `educational_goals`
- `sensitive_topics`
- `style_tags`
- `metadata_json`

Use JSONB for flexible tags and experiment-only attributes. Do not hide frequently filtered fields only inside JSONB.

### story_chunks

Retrieval units.

Important fields:

- `id`
- `story_id`
- `chunk_index`
- `content`
- `embedding`
- `token_count`
- `safety_level`
- `metadata_json`

Index candidates:

- `story_id`
- `safety_level`
- pgvector ANN index on `embedding`

### sessions

Conversation or request session container.

Important fields:

- `id`
- `user_id`
- `mode`
- `child_age`
- `parent_policy_id`
- `status`
- `created_at`

### messages

Request and response messages.

Important fields:

- `id`
- `session_id`
- `role`
- `content`
- `content_redacted`
- `safety_decision_id`
- `created_at`

### retrieval_traces

Full retrieval evidence for observability and debugging.

Important fields:

- `id`
- `session_id`
- `query`
- `filters_json`
- `candidate_ids`
- `rerank_scores_json`
- `failure_reason`
- `created_at`

### citations

User-facing evidence references.

Important fields:

- `id`
- `retrieval_trace_id`
- `story_id`
- `chunk_id`
- `quote_span`
- `display_text`
- `source_license`

### safety_decisions

Policy decisions for input, retrieval, and output.

Important fields:

- `id`
- `session_id`
- `stage`
- `decision`
- `risk_categories`
- `policy_version`
- `reason`
- `created_at`

### policies

Age, parent, and operational policies.

Important fields:

- `id`
- `policy_type`
- `version`
- `rules_json`
- `status`
- `created_by`

### prompt_templates

Versioned prompts for controlled workflow nodes.

Important fields:

- `id`
- `name`
- `version`
- `template`
- `variables_schema`
- `status`

### evaluations

Offline prompt, retrieval, safety, and model eval results.

Important fields:

- `id`
- `eval_type`
- `dataset_ref`
- `config_json`
- `metrics_json`
- `artifact_uri`
- `created_at`

### audit_logs

Append-only governance log.

Important fields:

- `id`
- `actor_id`
- `action`
- `resource_type`
- `resource_id`
- `event_json`
- `created_at`

### users / roles

RBAC base.

Important fields:

- `users.id`
- `users.email`
- `users.display_name`
- `roles.name`
- `roles.permissions_json`

## Design Rationale

PostgreSQL + pgvector keeps structured data, JSONB metadata, audit records, and vector search in one operational boundary for v1. This lowers open-source setup cost and supports transparent debugging.

Move to a specialized vector/search service only after corpus size, latency, or hybrid retrieval quality justifies the operational cost.
