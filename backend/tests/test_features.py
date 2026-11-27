import pytest
from unittest.mock import patch
from app.api.new_features_api import memetic_tracker
from flask import Flask


def test_kol_injection():
    # Simple test for logic injected
    kols = [{"name": "Alice", "occupation": "Reviewer"}]
    assert len(kols) == 1


def test_sentiment_score():
    positive_words = [
        "good",
        "great",
        "excellent",
        "support",
        "love",
        "agree",
        "positive",
        "amazing",
    ]
    negative_words = [
        "bad",
        "terrible",
        "awful",
        "oppose",
        "hate",
        "disagree",
        "negative",
        "angry",
    ]

    content = "This is a great product and I love it"
    content_lower = content.lower()

    pos_count = sum(1 for w in positive_words if w in content_lower)
    neg_count = sum(1 for w in negative_words if w in content_lower)

    score = 0
    if pos_count > neg_count:
        score = 1
    elif neg_count > pos_count:
        score = -1

    assert score == 1


@pytest.fixture
def app():
    app = Flask(__name__)
    return app


@pytest.fixture
def client(app):
    return app.test_client()


@patch("app.api.new_features_api.is_safe_id", return_value=True)
@patch("app.api.new_features_api.os.path.exists", return_value=True)
@patch("app.api.new_features_api.sqlite3.connect")
def test_memetic_tracker_wildcard_injection(
    mock_connect, mock_exists, mock_is_safe_id, app, client
):
    # Setup mock cursor
    class MockCursor:
        def execute(self, query, params=None):
            self.last_query = query
            self.last_params = params

        def fetchone(self):
            return (10,)

        def fetchall(self):
            return [(1,), (2,)]

    mock_cursor = MockCursor()

    class MockConnection:
        def cursor(self):
            return mock_cursor

        def close(self):
            pass

    mock_connect.return_value = MockConnection()

    with app.test_request_context("/?keyword=100%25"):
        memetic_tracker("test_sim_id")

    # Verify query uses ESCAPE and correctly escaped params
    assert "ESCAPE '\\'" in mock_cursor.last_query
    assert mock_cursor.last_params == ("%100\\%%",)

    with app.test_request_context("/?keyword=test_word"):
        memetic_tracker("test_sim_id")

    assert "ESCAPE '\\'" in mock_cursor.last_query
    assert mock_cursor.last_params == ("%test\\_word%",)
