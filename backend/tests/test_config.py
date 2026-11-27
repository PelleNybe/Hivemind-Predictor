from app.config import Config


def test_config_initialization():
    config = Config()
    assert config is not None


def test_config_validate_missing_secret_key_debug_true(monkeypatch):
    monkeypatch.setattr(Config, "SECRET_KEY", None)
    monkeypatch.setattr(Config, "DEBUG", True)
    errors = Config.validate()
    assert len(errors) == 1
    assert (
        "SECRET_KEY is not set. Please set it in the .env file or environment variables."
        in errors[0]
    )


def test_config_validate_missing_secret_key_debug_false(monkeypatch):
    monkeypatch.setattr(Config, "SECRET_KEY", None)
    monkeypatch.setattr(Config, "DEBUG", False)
    errors = Config.validate()
    assert len(errors) == 1
    assert (
        "SECRET_KEY is not set. Please set it in the .env file or environment variables."
        in errors[0]
    )


def test_config_validate_with_secret_key(monkeypatch):
    monkeypatch.setattr(Config, "SECRET_KEY", "test_secret_key")
    errors = Config.validate()
    assert len(errors) == 0
