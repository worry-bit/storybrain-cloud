from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from storybrain_orchestration.workflow import StoryNarrationWorkflow
from storybrain_rag.mock_corpus import generate_mock_stories
from storybrain_rag.postgres_store import PostgresStoryStore
from storybrain_rag.store import InMemoryStoryStore
from storybrain_safety.policy import SafetyPolicy
from storybrain_shared.schemas import (
    AdminSessionResponse,
    HealthResponse,
    RiskEvent,
    StoryRequest,
    StoryResponse,
    StoryStats,
    TTSRequest,
    TTSResult,
)
from storybrain_speech.providers import MockTTSProvider

from .settings import settings

app = FastAPI(
    title="StoryBrain Cloud API",
    version="0.1.0",
    description="Cloud-side story retrieval, safety, narration, and speech orchestration API.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

store = (
    PostgresStoryStore(settings.database_url)
    if settings.storage_backend == "postgres" and settings.database_url
    else InMemoryStoryStore()
)
safety_policy = SafetyPolicy()
tts_provider = MockTTSProvider()
workflow = StoryNarrationWorkflow(store=store, safety_policy=safety_policy, tts_provider=tts_provider)


def ensure_seeded() -> None:
    if store.story_count == 0:
        store.seed(generate_mock_stories(settings.mock_story_count))


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    ensure_seeded()
    return HealthResponse(
        status="ok",
        service="storybrain-api",
        environment=settings.env,
        storage_backend=settings.storage_backend,
        story_count=store.story_count,
    )


@app.get("/v1/stories/stats", response_model=StoryStats)
def story_stats() -> StoryStats:
    ensure_seeded()
    return store.stats()


@app.post("/v1/story/search-and-narrate", response_model=StoryResponse)
def search_and_narrate(request: StoryRequest) -> StoryResponse:
    ensure_seeded()
    return workflow.run(request)


@app.post("/v1/speech/synthesize", response_model=TTSResult)
def synthesize(request: TTSRequest) -> TTSResult:
    if not settings.enable_mock_tts:
        raise HTTPException(status_code=503, detail="Mock TTS is disabled")
    return tts_provider.synthesize(text=request.text, voice_profile=request.voice_profile)


@app.get("/v1/admin/sessions/{session_id}", response_model=AdminSessionResponse)
def get_session(session_id: str) -> AdminSessionResponse:
    session = store.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


@app.get("/v1/admin/retrieval-traces/{trace_id}")
def get_retrieval_trace(trace_id: str):
    trace = store.get_retrieval_trace(trace_id)
    if trace is None:
        raise HTTPException(status_code=404, detail="Retrieval trace not found")
    return trace


@app.get("/v1/admin/risk-events", response_model=list[RiskEvent])
def risk_events() -> list[RiskEvent]:
    return store.list_risk_events()
