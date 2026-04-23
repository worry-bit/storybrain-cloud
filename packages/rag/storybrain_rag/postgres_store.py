from collections import Counter
from uuid import uuid4

import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

from storybrain_shared.schemas import (
    AdminSessionResponse,
    AuditLog,
    Citation,
    MessageRecord,
    RetrievalTrace,
    RiskEvent,
    SafetyDecision,
    StoryStats,
)

from .embeddings import embed_text
from .mock_corpus import Story, StoryChunk, StoryDocument
from .retrieval import RetrievalFilters, SearchResult, score_story


def _vector_literal(values: list[float]) -> str:
    return "[" + ",".join(str(round(value, 6)) for value in values) + "]"


class PostgresStoryStore:
    """PostgreSQL-backed store for Phase 1 persistence.

    Retrieval still scores candidates in Python so the behavior stays identical
    to the in-memory demo. The database stores vectors, traces, citations, and
    audit artifacts now; later phases can move ANN ranking into SQL.
    """

    def __init__(self, database_url: str) -> None:
        self.database_url = database_url

    def _connect(self):
        return psycopg.connect(self.database_url, row_factory=dict_row)

    @property
    def story_count(self) -> int:
        with self._connect() as conn:
            result = conn.execute("SELECT count(*) AS count FROM stories").fetchone()
            return int(result["count"])

    def seed(self, documents: list[StoryDocument]) -> None:
        with self._connect() as conn:
            with conn.transaction():
                for document in documents:
                    story = document.story
                    conn.execute(
                        """
                        INSERT INTO stories (
                            id, title, language, source_type, license, age_min, age_max,
                            estimated_duration_seconds, status
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'active')
                        ON CONFLICT (id) DO UPDATE SET
                            title = EXCLUDED.title,
                            age_min = EXCLUDED.age_min,
                            age_max = EXCLUDED.age_max,
                            estimated_duration_seconds = EXCLUDED.estimated_duration_seconds,
                            updated_at = now()
                        """,
                        (
                            story.id,
                            story.title,
                            story.language,
                            story.source_type,
                            story.license,
                            story.age_min,
                            story.age_max,
                            story.estimated_duration_seconds,
                        ),
                    )
                    conn.execute(
                        """
                        INSERT INTO story_metadata (
                            story_id, themes, characters, mood, educational_goals,
                            sensitive_topics, style_tags, metadata_json
                        )
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                        ON CONFLICT (story_id) DO UPDATE SET
                            themes = EXCLUDED.themes,
                            characters = EXCLUDED.characters,
                            mood = EXCLUDED.mood,
                            educational_goals = EXCLUDED.educational_goals,
                            sensitive_topics = EXCLUDED.sensitive_topics,
                            style_tags = EXCLUDED.style_tags,
                            metadata_json = EXCLUDED.metadata_json
                        """,
                        (
                            story.id,
                            story.themes,
                            story.characters,
                            story.mood,
                            story.educational_goals,
                            story.sensitive_topics,
                            story.style_tags,
                            Jsonb({"summary": story.summary}),
                        ),
                    )
                    for chunk in document.chunks:
                        conn.execute(
                            """
                            INSERT INTO story_chunks (
                                id, story_id, chunk_index, content, embedding,
                                token_count, safety_level, metadata_json
                            )
                            VALUES (%s, %s, %s, %s, %s::vector, %s, %s, %s)
                            ON CONFLICT (id) DO UPDATE SET
                                content = EXCLUDED.content,
                                embedding = EXCLUDED.embedding,
                                token_count = EXCLUDED.token_count,
                                safety_level = EXCLUDED.safety_level,
                                metadata_json = EXCLUDED.metadata_json
                            """,
                            (
                                chunk.id,
                                chunk.story_id,
                                chunk.chunk_index,
                                chunk.content,
                                _vector_literal(chunk.embedding),
                                chunk.token_count,
                                chunk.safety_level,
                                Jsonb({}),
                            ),
                        )

    def stats(self) -> StoryStats:
        themes: Counter[str] = Counter()
        age_ranges: Counter[str] = Counter()
        with self._connect() as conn:
            story_rows = conn.execute("SELECT age_min, age_max FROM stories").fetchall()
            theme_rows = conn.execute("SELECT themes FROM story_metadata").fetchall()
            chunk_row = conn.execute("SELECT count(*) AS count FROM story_chunks").fetchone()
        for row in story_rows:
            age_ranges.update([f"{row['age_min']}-{row['age_max']}"])
        for row in theme_rows:
            themes.update(row["themes"] or [])
        return StoryStats(
            story_count=len(story_rows),
            chunk_count=int(chunk_row["count"]),
            themes=dict(themes),
            age_ranges=dict(age_ranges),
        )

    def search(self, query: str, filters: RetrievalFilters, limit: int = 5) -> list[SearchResult]:
        duration_seconds = filters.duration_max_minutes * 60 if filters.duration_max_minutes is not None else None
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT
                    s.id, s.title, s.language, s.source_type, s.license,
                    s.age_min, s.age_max, s.estimated_duration_seconds,
                    m.themes, m.characters, m.mood, m.educational_goals,
                    m.sensitive_topics, m.style_tags, m.metadata_json,
                    c.id AS chunk_id, c.chunk_index, c.content, c.token_count, c.safety_level
                FROM stories s
                JOIN story_metadata m ON m.story_id = s.id
                JOIN story_chunks c ON c.story_id = s.id
                WHERE s.status = 'active'
                  AND (%s::int IS NULL OR (s.age_min <= %s AND s.age_max >= %s))
                  AND (%s::int IS NULL OR s.estimated_duration_seconds <= %s)
                """,
                (
                    filters.child_age,
                    filters.child_age,
                    filters.child_age,
                    duration_seconds,
                    duration_seconds,
                ),
            ).fetchall()

        results: list[SearchResult] = []
        for row in rows:
            summary = row["metadata_json"].get("summary", "")
            story = Story(
                id=row["id"],
                title=row["title"],
                language=row["language"],
                source_type=row["source_type"],
                license=row["license"],
                age_min=row["age_min"],
                age_max=row["age_max"],
                estimated_duration_seconds=row["estimated_duration_seconds"],
                themes=row["themes"] or [],
                characters=row["characters"] or [],
                mood=row["mood"] or [],
                educational_goals=row["educational_goals"] or [],
                sensitive_topics=row["sensitive_topics"] or [],
                style_tags=row["style_tags"] or [],
                summary=summary,
            )
            chunk = StoryChunk(
                id=row["chunk_id"],
                story_id=row["id"],
                chunk_index=row["chunk_index"],
                content=row["content"],
                embedding=embed_text(row["content"]),
                token_count=row["token_count"],
                safety_level=row["safety_level"],
            )
            result = score_story(query=query, filters=filters, story=story, chunk=chunk)
            if result is not None:
                results.append(result)

        results.sort(key=lambda item: item.score, reverse=True)
        return results[:limit]

    def create_session(self, child_age: int | None) -> AdminSessionResponse:
        session_id = f"session-{uuid4().hex}"
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO sessions (id, mode, child_age, status) VALUES (%s, %s, %s, %s)",
                (session_id, "story_narration", child_age, "started"),
            )
        session = self.get_session(session_id)
        if session is None:
            raise RuntimeError("Failed to create session")
        return session

    def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        safety_decision_id: str | None = None,
    ) -> MessageRecord:
        message = MessageRecord(
            id=f"message-{uuid4().hex}",
            role=role,
            content=content,
            safety_decision_id=safety_decision_id,
        )
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO messages (id, session_id, role, content, content_redacted, safety_decision_id)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (message.id, session_id, role, content, content[:500], safety_decision_id),
            )
        return message

    def add_safety_decision(self, session_id: str, decision: SafetyDecision) -> SafetyDecision:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO safety_decisions (
                    id, session_id, stage, decision, risk_categories, policy_version, reason
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    decision.id,
                    session_id,
                    decision.stage,
                    decision.decision,
                    decision.risk_categories,
                    decision.policy_version,
                    decision.reason,
                ),
            )
        return decision

    def add_trace(self, trace: RetrievalTrace) -> RetrievalTrace:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO retrieval_traces (
                    id, session_id, query, filters_json, candidate_ids,
                    rerank_scores_json, failure_reason
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    trace.id,
                    trace.session_id,
                    trace.query,
                    Jsonb(trace.filters),
                    trace.selected_story_ids,
                    Jsonb(trace.rerank_scores),
                    trace.failure_reason,
                ),
            )
        return trace

    def add_citations(self, session_id: str, trace_id: str, citations: list[Citation]) -> list[Citation]:
        with self._connect() as conn:
            for citation in citations:
                conn.execute(
                    """
                    INSERT INTO citations (
                        id, retrieval_trace_id, story_id, chunk_id, display_text, source_license
                    )
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON CONFLICT (id) DO NOTHING
                    """,
                    (
                        citation.id,
                        trace_id,
                        citation.story_id,
                        citation.chunk_id,
                        citation.display_text,
                        citation.source_license,
                    ),
                )
        return citations

    def add_audit_log(self, session_id: str, action: str, resource_type: str, resource_id: str, event: dict) -> AuditLog:
        event = {"session_id": session_id, **event}
        audit_log = AuditLog(
            id=f"audit-{uuid4().hex}",
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            event=event,
        )
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO audit_logs (id, actor_id, action, resource_type, resource_id, event_json)
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (audit_log.id, None, action, resource_type, resource_id, Jsonb(event)),
            )
        return audit_log

    def complete_session(self, session_id: str) -> None:
        with self._connect() as conn:
            conn.execute("UPDATE sessions SET status = 'completed' WHERE id = %s", (session_id,))

    def get_session(self, session_id: str) -> AdminSessionResponse | None:
        with self._connect() as conn:
            session = conn.execute("SELECT * FROM sessions WHERE id = %s", (session_id,)).fetchone()
            if session is None:
                return None
            messages = [
                MessageRecord(
                    id=row["id"],
                    role=row["role"],
                    content=row["content"],
                    safety_decision_id=row["safety_decision_id"],
                )
                for row in conn.execute(
                    "SELECT * FROM messages WHERE session_id = %s ORDER BY created_at, id",
                    (session_id,),
                ).fetchall()
            ]
            traces = [
                RetrievalTrace(
                    id=row["id"],
                    session_id=row["session_id"],
                    query=row["query"],
                    filters=row["filters_json"],
                    candidate_count=len(row["candidate_ids"] or []),
                    selected_story_ids=row["candidate_ids"] or [],
                    rerank_scores=row["rerank_scores_json"],
                    failure_reason=row["failure_reason"],
                )
                for row in conn.execute(
                    "SELECT * FROM retrieval_traces WHERE session_id = %s ORDER BY created_at, id",
                    (session_id,),
                ).fetchall()
            ]
            citations = [
                Citation(
                    id=row["id"],
                    story_id=row["story_id"],
                    chunk_id=row["chunk_id"],
                    title=row["title"],
                    display_text=row["display_text"],
                    source_license=row["source_license"],
                    relevance_score=0.0,
                )
                for row in conn.execute(
                    """
                    SELECT c.*, s.title
                    FROM citations c
                    JOIN stories s ON s.id = c.story_id
                    JOIN retrieval_traces rt ON rt.id = c.retrieval_trace_id
                    WHERE rt.session_id = %s
                    ORDER BY c.id
                    """,
                    (session_id,),
                ).fetchall()
            ]
            safety_decisions = [
                SafetyDecision(
                    id=row["id"],
                    stage=row["stage"],
                    decision=row["decision"],
                    risk_categories=row["risk_categories"] or [],
                    policy_version=row["policy_version"],
                    reason=row["reason"],
                )
                for row in conn.execute(
                    "SELECT * FROM safety_decisions WHERE session_id = %s ORDER BY created_at, id",
                    (session_id,),
                ).fetchall()
            ]
            audit_logs = [
                AuditLog(
                    id=row["id"],
                    action=row["action"],
                    resource_type=row["resource_type"],
                    resource_id=row["resource_id"],
                    event=row["event_json"],
                )
                for row in conn.execute(
                    "SELECT * FROM audit_logs WHERE resource_id = %s OR event_json->>'session_id' = %s ORDER BY created_at, id",
                    (session_id, session_id),
                ).fetchall()
            ]
        return AdminSessionResponse(
            id=session["id"],
            mode=session["mode"],
            child_age=session["child_age"],
            status=session["status"],
            messages=messages,
            retrieval_traces=traces,
            citations=citations,
            safety_decisions=safety_decisions,
            audit_logs=audit_logs,
        )

    def get_retrieval_trace(self, trace_id: str) -> RetrievalTrace | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM retrieval_traces WHERE id = %s", (trace_id,)).fetchone()
        if row is None:
            return None
        return RetrievalTrace(
            id=row["id"],
            session_id=row["session_id"],
            query=row["query"],
            filters=row["filters_json"],
            candidate_count=len(row["candidate_ids"] or []),
            selected_story_ids=row["candidate_ids"] or [],
            rerank_scores=row["rerank_scores_json"],
            failure_reason=row["failure_reason"],
        )

    def list_risk_events(self) -> list[RiskEvent]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT session_id, id, stage, decision, risk_categories, policy_version, reason
                FROM safety_decisions
                WHERE decision <> 'allow'
                ORDER BY created_at DESC
                LIMIT 100
                """
            ).fetchall()
        return [
            RiskEvent(
                session_id=row["session_id"],
                safety_decision=SafetyDecision(
                    id=row["id"],
                    stage=row["stage"],
                    decision=row["decision"],
                    risk_categories=row["risk_categories"] or [],
                    policy_version=row["policy_version"],
                    reason=row["reason"],
                ),
                message=f"{row['stage']} decision was {row['decision']}: {row['reason']}",
            )
            for row in rows
        ]
