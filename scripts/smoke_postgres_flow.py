from storybrain_api.settings import settings
from storybrain_orchestration.workflow import StoryNarrationWorkflow
from storybrain_rag.mock_corpus import generate_mock_stories
from storybrain_rag.postgres_store import PostgresStoryStore
from storybrain_safety.policy import SafetyPolicy
from storybrain_shared.schemas import StoryRequest
from storybrain_speech.providers import MockTTSProvider


def main() -> None:
    if not settings.database_url:
        raise SystemExit("DATABASE_URL is required for the PostgreSQL smoke test")

    store = PostgresStoryStore(settings.database_url)
    if store.story_count == 0:
        store.seed(generate_mock_stories(settings.mock_story_count))

    workflow = StoryNarrationWorkflow(
        store=store,
        safety_policy=SafetyPolicy(),
        tts_provider=MockTTSProvider(),
    )
    response = workflow.run(
        StoryRequest(
            query="给 5 岁小朋友讲一个关于勇气的睡前故事，不要太刺激",
            include_tts=True,
        )
    )
    print(
        f"session={response.session_id} citations={len(response.citations)} "
        f"trace={response.retrieval_trace.id} tts={response.tts_audio.provider if response.tts_audio else 'none'}"
    )


if __name__ == "__main__":
    main()
