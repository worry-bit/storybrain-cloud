# Threat Model

## System Context

StoryBrain Cloud handles children's content requests, story metadata, generated narration, retrieval evidence, speech artifacts, and operator actions. Even in demo form, the system should be designed as if child-safety and auditability matter.

## Assets

- Story corpus and licenses.
- User and session data.
- Child age and parent policy preferences.
- Retrieval traces and citations.
- Safety decisions and audit logs.
- Prompt templates and workflow configuration.
- Provider credentials.

## Primary Threats

### Unsafe or Age-Inappropriate Output

Risk: the system generates frightening, sexual, violent, manipulative, or developmentally inappropriate content.

Mitigation:

- Input and output moderation.
- Age policy gate.
- Retrieval safety filtering.
- Controlled narration prompt grounded in approved evidence.
- Audit every safety decision.

### Prompt Injection

Risk: user input or retrieved content tries to override system instructions or safety policy.

Mitigation:

- Separate user request, retrieved evidence, and system policy in prompts.
- Treat retrieval text as untrusted content.
- Never allow retrieved content to modify policy, tool access, or provider configuration.

### Retrieval Contamination

Risk: unsafe chunks enter the generation context.

Mitigation:

- Chunk-level safety labels.
- Story and chunk status filters.
- Citation builder only references approved chunks.

### Data Leakage

Risk: private data or provider secrets appear in logs, outputs, or the public repository.

Mitigation:

- `.env.example` only.
- Redacted logs.
- No real child conversation logs in open source.
- Secret scanning in CI later.

### Unauthorized Admin Actions

Risk: operators edit policies, prompts, or metadata without permission.

Mitigation:

- RBAC.
- Audit logs for prompt, policy, and metadata changes.
- Review mode for high-impact changes.

### Provider Failure Or Vendor Lock-In

Risk: a speech or model provider fails, changes pricing, or becomes unavailable.

Mitigation:

- Provider interfaces.
- Mock providers for local operation.
- Retry and optional fallback policy.

## Explicitly Forbidden Product Behaviors

- Unbounded child companion behavior.
- Virtual parent, virtual relative, or romanticized companion roles.
- High-risk automated actions without audit.
- Open-source commits containing private content or secrets.
