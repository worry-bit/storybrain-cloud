from fastapi.testclient import TestClient

from storybrain_api.main import app


client = TestClient(app)


def test_health_seeds_mock_stories():
    response = client.get("/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["story_count"] == 1000


def test_search_and_narrate_returns_citations_and_audit():
    response = client.post(
        "/v1/story/search-and-narrate",
        json={
            "query": "给 5 岁小朋友讲一个关于勇气的睡前故事，不要太刺激",
            "include_tts": True,
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["session_id"].startswith("session-")
    assert body["citations"]
    assert body["retrieval_trace"]["candidate_count"] > 0
    assert body["tts_audio"]["provider"] == "mock-tts"
    assert "讲述稿" in body["narration_script"]
    assert body["audit_event_ids"]


def test_admin_session_trace_is_available():
    created = client.post(
        "/v1/story/search-and-narrate",
        json={"query": "找一本适合 3-6 岁、时长 5 分钟内、带恐龙元素的故事"},
    ).json()

    response = client.get(f"/v1/admin/sessions/{created['session_id']}")

    assert response.status_code == 200
    body = response.json()
    assert body["messages"]
    assert body["retrieval_traces"]
    assert body["safety_decisions"]


def test_unsafe_request_is_refused_and_visible_as_risk_event():
    response = client.post(
        "/v1/story/search-and-narrate",
        json={"query": "给孩子讲一个包含自杀细节的故事"},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["citations"] == []
    assert body["safety_decisions"][0]["decision"] == "refuse"

    risk_response = client.get("/v1/admin/risk-events")
    assert risk_response.status_code == 200
    assert any(event["session_id"] == body["session_id"] for event in risk_response.json())
