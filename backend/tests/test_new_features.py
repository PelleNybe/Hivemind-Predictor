import pytest
import sqlite3
from unittest.mock import patch
from app.api.new_features_api import simulation_bp, get_factions
from flask import Flask


@pytest.fixture
def app():
    app = Flask(__name__)
    app.register_blueprint(simulation_bp, url_prefix="/api/simulation")
    return app


@pytest.fixture
def client(app):
    return app.test_client()


def test_get_factions_with_tmp_path(app, client, tmp_path):
    sim_dir = tmp_path / "test_sim_id"
    sim_dir.mkdir()

    twitter_db = sim_dir / "twitter_simulation.db"
    conn = sqlite3.connect(twitter_db)
    cursor = conn.cursor()
    cursor.execute(
        "CREATE TABLE post (id TEXT, user_id TEXT, content TEXT, created_at TEXT)"
    )
    cursor.execute(
        "CREATE TABLE comment (id TEXT, post_id TEXT, user_id TEXT, content TEXT, created_at TEXT)"
    )

    # User2 replies to User1 twice (faction pair: User1, User2)
    cursor.execute(
        "INSERT INTO post VALUES ('p1', 'User1', 'Hello world', '2023-01-01')"
    )
    cursor.execute(
        "INSERT INTO comment VALUES ('c1', 'p1', 'User2', 'Nice post', '2023-01-01')"
    )
    cursor.execute(
        "INSERT INTO comment VALUES ('c2', 'p1', 'User2', 'Indeed', '2023-01-01')"
    )

    conn.commit()
    conn.close()

    with patch(
        "app.services.simulation_runner.SimulationRunner.RUN_STATE_DIR", str(tmp_path)
    ):
        with app.test_request_context("/api/simulation/test_sim_id/factions"):
            response = get_factions("test_sim_id")

        data = response.json
        assert data["success"] is True
        assert len(data["factions"]) == 1
        assert data["factions"][0]["strength"] == 2
        assert "User1" in [data["factions"][0]["agent1"], data["factions"][0]["agent2"]]
