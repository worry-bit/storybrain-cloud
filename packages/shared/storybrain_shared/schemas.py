from typing import Literal

from pydantic import BaseModel, Field


class StoryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000)
    child_age: int | None = Field(default=None, ge=2, le=12)
    duration_max_minutes: int | None = Field(default=None, ge=1, le=30)
    themes: list[str] = Field(default_factory=list)
    mood_constraints: list[str] = Field(default_factory=list)
    educational_goals: list[str] = Field(default_factory=list)
    include_tts: bool = False
    voice_profile: str = "calm-bedtime"


class SafetyDecision(BaseModel):
    id: str
    stage: Literal["input", "retrieval", "output", "speech"]
    decision: Literal["allow", "rewrite", "refuse", "review"]
    risk_categories: list[str]
    reason: str
    policy_version: str = "kid-safe-v1"


class Citation(BaseModel):
    id: str
    story_id: str
    chunk_id: str
    title: str
    display_text: str
    source_license: str
    relevance_score: float = Field(ge=0.0, le=1.0)


class RetrievalTrace(BaseModel):
    id: str
    session_id: str
    query: str
    filters: dict
    candidate_count: int
    selected_story_ids: list[str]
    rerank_scores: dict[str, float]
    failure_reason: str | None = None


class TTSResult(BaseModel):
    provider: str
    audio_url: str
    voice_profile: str
    duration_seconds: int
    text_preview: str


class StoryResponse(BaseModel):
    session_id: str
    answer: str
    narration_script: str
    citations: list[Citation]
    safety_decisions: list[SafetyDecision]
    retrieval_trace: RetrievalTrace
    tts_audio: TTSResult | None = None
    audit_event_ids: list[str]


class TTSRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)
    voice_profile: str = "calm-bedtime"


class MessageRecord(BaseModel):
    id: str
    role: Literal["user", "assistant", "system"]
    content: str
    safety_decision_id: str | None = None


class AuditLog(BaseModel):
    id: str
    action: str
    resource_type: str
    resource_id: str
    event: dict


class AdminSessionResponse(BaseModel):
    id: str
    mode: str
    child_age: int | None
    status: str
    messages: list[MessageRecord]
    retrieval_traces: list[RetrievalTrace]
    citations: list[Citation] = Field(default_factory=list)
    safety_decisions: list[SafetyDecision]
    audit_logs: list[AuditLog]


class RiskEvent(BaseModel):
    session_id: str
    safety_decision: SafetyDecision
    message: str


class HealthResponse(BaseModel):
    status: str
    service: str
    environment: str
    storage_backend: str
    story_count: int


class StoryStats(BaseModel):
    story_count: int
    chunk_count: int
    themes: dict[str, int]
    age_ranges: dict[str, int]
