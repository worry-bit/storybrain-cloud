from storybrain_api.settings import settings
from storybrain_rag.mock_corpus import generate_mock_stories
from storybrain_rag.postgres_store import PostgresStoryStore


def main() -> None:
    if not settings.database_url:
        raise SystemExit("DATABASE_URL is required to seed PostgreSQL")

    store = PostgresStoryStore(settings.database_url)
    documents = generate_mock_stories(settings.mock_story_count)
    store.seed(documents)
    stats = store.stats()
    print(
        f"Seeded {stats.story_count} stories and {stats.chunk_count} chunks "
        f"into PostgreSQL using mock corpus."
    )


if __name__ == "__main__":
    main()
