import json
import pytest

from app import create_app
from app.services.oasis_profile_generator import HiveMindBaseProfile, OasisAgentProfile
from app.services.simulation_runner import SimulationRunner
from app.utils.retry import RetryableAPIClient, retry_with_backoff


class _TestConfig:
    TESTING = True
    DEBUG = False
    CORS_ORIGINS = ["http://localhost:5173"]
    APP_ACCESS_TOKEN = None


def test_oasis_agent_profile_keyword_instantiation_and_formats():
    profile = OasisAgentProfile(
        user_id=7,
        user_name="alice_ai",
        name="Alice",
        bio="Systems researcher",
        persona="Curious and analytical participant.",
        age=32,
        gender="female",
        mbti="INTJ",
        country="Sweden",
        profession="Engineer",
        interested_topics=["AI", "Complex Systems"],
        source_entity_uuid="uuid-123",
        source_entity_type="Person",
    )

    assert isinstance(profile, HiveMindBaseProfile)
    assert profile.user_id == 7
    assert profile.user_name == "alice_ai"
    assert profile.bio == "Systems researcher"
    assert profile.interested_topics == ["AI", "Complex Systems"]

    reddit_fmt = profile.to_reddit_format()
    assert reddit_fmt["username"] == "alice_ai"
    assert reddit_fmt["age"] == 32

    twitter_fmt = profile.to_twitter_format()
    assert twitter_fmt["username"] == "alice_ai"
    assert twitter_fmt["interested_topics"] == ["AI", "Complex Systems"]

    full_dict = profile.to_dict()
    assert full_dict["user_name"] == "alice_ai"
    assert full_dict["source_entity_uuid"] == "uuid-123"


def test_config_llm_providers_route_registered():
    app = create_app(_TestConfig)
    client = app.test_client()

    resp = client.get("/api/v1/config/llm_providers")
    assert resp.status_code == 200
    payload = resp.get_json()
    assert payload["status"] == "success"
    assert isinstance(payload["data"]["providers"], list)
    assert len(payload["data"]["providers"]) > 0


def test_update_agent_profile_validation_and_persistence(tmp_path, monkeypatch):
    monkeypatch.setattr(SimulationRunner, "RUN_STATE_DIR", str(tmp_path))

    sim_id = "sim_valid_123"
    sim_dir = tmp_path / sim_id
    sim_dir.mkdir()
    profiles_file = sim_dir / "reddit_profiles.json"
    profiles_file.write_text(
        json.dumps(
            [
                {
                    "user_id": 1,
                    "username": "agent_alpha",
                    "name": "Agent Alpha",
                    "bio": "Old bio",
                    "persona": "Old persona",
                }
            ]
        ),
        encoding="utf-8",
    )

    app = create_app(_TestConfig)
    client = app.test_client()

    bad_resp = client.post(
        "/api/simulation/..bad/agent/agent_alpha/update",
        json={"background": "x"},
    )
    assert bad_resp.status_code == 400

    ok_resp = client.post(
        f"/api/simulation/{sim_id}/agent/agent_alpha/update",
        json={
            "background": "New bio",
            "personality": "New persona",
            "goals": "New goals",
        },
    )
    assert ok_resp.status_code == 200
    body = ok_resp.get_json()
    assert body["success"] is True
    assert body["persisted"] is True
    assert body["updated_fields"] == {
        "background": "New bio",
        "personality": "New persona",
        "goals": "New goals",
    }

    saved = json.loads(profiles_file.read_text(encoding="utf-8"))
    assert saved[0]["bio"] == "New bio"
    assert saved[0]["persona"] == "New persona"
    assert saved[0]["goals"] == "New goals"


def test_retry_raises_original_or_runtime_error():
    class CustomBoom(Exception):
        pass

    @retry_with_backoff(max_retries=1, initial_delay=0.0, max_delay=0.0)
    def always_fails():
        raise CustomBoom("boom")

    with pytest.raises(CustomBoom, match="boom"):
        always_fails()

    client = RetryableAPIClient(max_retries=-1)
    with pytest.raises(RuntimeError, match="Retry loop completed"):
        client.call_with_retry(lambda: None)
