from collections import Counter
from uuid import uuid4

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

from .mock_corpus import StoryDocument
from .retrieval import RetrievalFilters, SearchResult, score_story


class InMemoryStoryStore:
    """Small deterministic store for Phase 1 local demos and tests."""

    def __init__(self) -> None:
        self._documents: list[StoryDocument] = []
        self._sessions: dict[str, AdminSessionResponse] = {}
        self._traces: dict[str, RetrievalTrace] = {}

    @property
    def story_count(self) -> int:
        return len(self._documents)

    def seed(self, documents: list[StoryDocument]) -> None:
        self._documents = documents

    def stats(self) -> StoryStats:
        themes: Counter[str] = Counter()
        age_ranges: Counter[str] = Counter()
        chunk_count = 0
        for document in self._documents:
            themes.update(document.story.themes)
            age_ranges.update([f"{document.story.age_min}-{document.story.age_max}"])
            chunk_count += len(document.chunks)
        return StoryStats(
            story_count=len(self._documents),
            chunk_count=chunk_count,
            themes=dict(themes),
            age_ranges=dict(age_ranges),
        )

    def search(self, query: str, filters: RetrievalFilters, limit: int = 5) -> list[SearchResult]:
        results: list[SearchResult] = []
        for document in self._documents:
            for chunk in document.chunks:
                result = score_story(query=query, filters=filters, story=document.story, chunk=chunk)
                if result is not None:
                    results.append(result)
        results.sort(key=lambda item: item.score, reverse=True)
        return results[:limit]

    def create_session(self, child_age: int | None) -> AdminSessionResponse:
        session = AdminSessionResponse(
            id=f"session-{uuid4().hex}",
            mode="story_narration",
            child_age=child_age,
            status="started",
            messages=[],
            retrieval_traces=[],
            citations=[],
            safety_decisions=[],
            audit_logs=[],
        )
        self._sessions[session.id] = session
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
        self._sessions[session_id].messages.append(message)
        return message

    def add_safety_decision(self, session_id: str, decision: SafetyDecision) -> SafetyDecision:
        self._sessions[session_id].safety_decisions.append(decision)
        return decision

    def add_trace(self, trace: RetrievalTrace) -> RetrievalTrace:
        self._traces[trace.id] = trace
        self._sessions[trace.session_id].retrieval_traces.append(trace)
        return trace

    def add_citations(self, session_id: str, trace_id: str, citations: list[Citation]) -> list[Citation]:
        self._sessions[session_id].citations.extend(citations)
        return citations

    def add_audit_log(self, session_id: str, action: str, resource_type: str, resource_id: str, event: dict) -> AuditLog:
        audit_log = AuditLog(
            id=f"audit-{uuid4().hex}",
            action=action,
            resource_type=resource_type,
            resource_id=resource_id,
            event=event,
        )
        self._sessions[session_id].audit_logs.append(audit_log)
        return audit_log

    def complete_session(self, session_id: str) -> None:
        session = self._sessions[session_id]
        self._sessions[session_id] = session.model_copy(update={"status": "completed"})

    def get_session(self, session_id: str) -> AdminSessionResponse | None:
        return self._sessions.get(session_id)

    def get_retrieval_trace(self, trace_id: str) -> RetrievalTrace | None:
        return self._traces.get(trace_id)

    def list_risk_events(self) -> list[RiskEvent]:
        events: list[RiskEvent] = []
        for session in self._sessions.values():
            for decision in session.safety_decisions:
                if decision.decision != "allow":
                    events.append(
                        RiskEvent(
                            session_id=session.id,
                            safety_decision=decision,
                            message=f"{decision.stage} decision was {decision.decision}: {decision.reason}",
                        )
                    )
        return events


def citations_from_results(trace_id: str, results: list[SearchResult]) -> list[Citation]:
    citations: list[Citation] = []
    for result in results:
        citations.append(
            Citation(
                id=f"citation-{uuid4().hex}",
                story_id=result.story.id,
                chunk_id=result.chunk.id,
                title=result.story.title,
                display_text=result.chunk.content[:240],
                source_license=result.story.license,
                relevance_score=round(result.score, 3),
            )
        )
    return citations
