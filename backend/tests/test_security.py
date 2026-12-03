from app.utils.security import is_safe_id, sanitize_csv_field, redact_sensitive_data
from unittest.mock import MagicMock, patch
import sys

_MOCKED_MODULES = [
    "flask",
    "flask_cors",
    "flask_socketio",
    "app.utils.socket_events",
    "app.config",
    "app.utils.logger",
    "app.services.simulation_runner",
    "app.api",
    "app.utils.system_monitor",
]


def setUpModule():
    global _patcher
    _patcher = patch.dict("sys.modules", {mod: MagicMock() for mod in _MOCKED_MODULES})
    _patcher.start()


def tearDownModule():
    _patcher.stop()
    for mod in _MOCKED_MODULES:
        if mod in sys.modules:
            del sys.modules[mod]


def test_is_safe_id_valid():
    assert is_safe_id("valid-id_123") is True
    assert is_safe_id("sim_abc") is True


def test_is_safe_id_empty_string():
    # This is the specific edge case mentioned in the issue
    assert is_safe_id("") is False


def test_is_safe_id_none():
    assert is_safe_id(None) is False


def test_is_safe_id_non_string():
    assert is_safe_id(123) is False
    assert is_safe_id(["id"]) is False


def test_is_safe_id_invalid_characters():
    assert is_safe_id("invalid id") is False
    assert is_safe_id("id/with/slash") is False
    assert is_safe_id("id\\with\\backslash") is False
    assert is_safe_id("id..") is False
    assert is_safe_id("id$") is False
    assert is_safe_id("id@") is False


def test_sanitize_csv_field_normal():
    assert sanitize_csv_field("normal") == "normal"
    assert sanitize_csv_field("123") == "123"


def test_sanitize_csv_field_dangerous_prefixes():
    assert sanitize_csv_field("=cmd") == "'=cmd"
    assert sanitize_csv_field("+sum") == "'+sum"
    assert sanitize_csv_field("-minus") == "'-minus"
    assert sanitize_csv_field("@at") == "'@at"
    assert sanitize_csv_field("\ttab") == "'\ttab"
    assert sanitize_csv_field("\rreturn") == "'\rreturn"


def test_sanitize_csv_field_dangerous_char_not_at_start():
    assert sanitize_csv_field("text=cmd") == "text=cmd"
    assert sanitize_csv_field("123+456") == "123+456"


def test_sanitize_csv_field_non_string():
    assert sanitize_csv_field(123) == 123
    assert sanitize_csv_field(None) is None
    assert sanitize_csv_field(["list"]) == ["list"]


def test_sanitize_csv_field_empty_string():
    assert sanitize_csv_field("") == ""


def test_sanitize_csv_field_single_dangerous_char():
    assert sanitize_csv_field("=") == "'="
    assert sanitize_csv_field("+") == "'+"
    assert sanitize_csv_field("-") == "'-"
    assert sanitize_csv_field("@") == "'@"


def test_sanitize_csv_field_already_quoted():
    # It might be unexpected but according to the current implementation,
    # strings starting with a quote are not prepended again.
    assert sanitize_csv_field("'=cmd") == "'=cmd"
    assert sanitize_csv_field("'+sum") == "'+sum"


def test_sanitize_csv_field_whitespace_prefixes():
    # Space doesn't trigger the sanitization but tabs and returns do
    assert sanitize_csv_field(" =cmd") == " =cmd"
    assert sanitize_csv_field("\n=cmd") == "\n=cmd"


def test_sanitize_csv_field_multiline():
    assert sanitize_csv_field("=cmd\nline2") == "'=cmd\nline2"
    assert sanitize_csv_field("line1\n=cmd") == "line1\n=cmd"


def test_redact_sensitive_data_dict_simple():
    data = {"username": "user", "password": "mypassword", "id": 1}
    expected = {"username": "user", "password": "***REDACTED***", "id": 1}
    assert redact_sensitive_data(data) == expected


def test_redact_sensitive_data_dict_nested():
    data = {
        "user": {"name": "Alice", "api_key": "12345abcde"},
        "config": {"timeout": 30, "secret_key": "supersecret"},
    }
    expected = {
        "user": {"name": "Alice", "api_key": "***REDACTED***"},
        "config": {"timeout": 30, "secret_key": "***REDACTED***"},
    }
    assert redact_sensitive_data(data) == expected


def test_redact_sensitive_data_list_nested():
    data = [
        {"id": 1, "token": "abc"},
        {"id": 2, "authorization": "Bearer xyz"},
        "normal string",
        ["nested", {"secret": "hide me"}],
    ]
    expected = [
        {"id": 1, "token": "***REDACTED***"},
        {"id": 2, "authorization": "***REDACTED***"},
        "normal string",
        ["nested", {"secret": "***REDACTED***"}],
    ]
    assert redact_sensitive_data(data) == expected


def test_redact_sensitive_data_case_insensitive():
    data = {
        "PASSWORD": "pwd",
        "Api_Key": "key",
        "Token": "tok",
        "SECRET": "sec",
        "AUTHORIZATION": "auth",
        "Secret_Key": "sk",
    }
    expected = {
        "PASSWORD": "***REDACTED***",
        "Api_Key": "***REDACTED***",
        "Token": "***REDACTED***",
        "SECRET": "***REDACTED***",
        "AUTHORIZATION": "***REDACTED***",
        "Secret_Key": "***REDACTED***",
    }
    assert redact_sensitive_data(data) == expected


def test_redact_sensitive_data_non_string_keys():
    data = {1: "one", None: "none", "password": "pwd"}
    expected = {1: "one", None: "none", "password": "***REDACTED***"}
    assert redact_sensitive_data(data) == expected


def test_redact_sensitive_data_other_types():
    assert redact_sensitive_data("string") == "string"
    assert redact_sensitive_data(123) == 123
    assert redact_sensitive_data(None) is None
    assert redact_sensitive_data(True) is True


def test_redact_sensitive_data_partial_match():
    data = {
        "my_password_field": "pwd",
        "api_key_for_service": "key",
        "jwt_token": "tok",
    }
    expected = {
        "my_password_field": "***REDACTED***",
        "api_key_for_service": "***REDACTED***",
        "jwt_token": "***REDACTED***",
    }
    assert redact_sensitive_data(data) == expected


def test_access_token_guard_enforced_when_configured():
    from app import create_app

    class ProtectedConfig:
        TESTING = True
        DEBUG = False
        CORS_ORIGINS = ["http://localhost:5173"]
        APP_ACCESS_TOKEN = "super-secret-prod-token"

    app = create_app(ProtectedConfig)
    client = app.test_client()

    # /health remains accessible without token
    assert client.get("/health").status_code == 200

    # /api/* rejects missing or invalid token
    assert client.get("/api/simulation/history").status_code == 401
    assert (
        client.get(
            "/api/simulation/history",
            headers={"Authorization": "Bearer wrong-token"},
        ).status_code
        == 401
    )

    # /api/* allows valid Bearer or X-Access-Token
    assert (
        client.get(
            "/api/simulation/history",
            headers={"Authorization": "Bearer super-secret-prod-token"},
        ).status_code
        != 401
    )
    assert (
        client.get(
            "/api/simulation/history",
            headers={"X-Access-Token": "super-secret-prod-token"},
        ).status_code
        != 401
    )


def test_access_token_guard_disabled_by_default():
    from app import create_app

    class OpenConfig:
        TESTING = True
        DEBUG = False
        CORS_ORIGINS = ["http://localhost:5173"]
        APP_ACCESS_TOKEN = None

    app = create_app(OpenConfig)
    client = app.test_client()

    assert client.get("/api/simulation/history").status_code != 401
