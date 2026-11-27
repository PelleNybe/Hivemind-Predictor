# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Corax CoLAB

"""
Configuration management
Unify from the project root directory .env File loading configuration
"""

import os
from dotenv import load_dotenv

# Load the project root directory .env document
# path: Hivemind-Predictor/.env (relative to backend/app/config.py)
project_root_env = os.path.join(os.path.dirname(__file__), "../../.env")

if os.path.exists(project_root_env):
    load_dotenv(project_root_env, override=True)
else:
    # If the root directory does not have .env, try to load environment variables (for production environment)
    load_dotenv(override=True)


class Config:
    """FlaskConfiguration class"""

    # CORS Configuration
    _cors_origins = os.environ.get("CORS_ALLOWED_ORIGINS")
    if _cors_origins:
        CORS_ALLOWED_ORIGINS = [origin.strip() for origin in _cors_origins.split(",")]
    else:
        CORS_ALLOWED_ORIGINS = [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "https://coraxcolab.com",
        ]

    # FlaskConfiguration
    SECRET_KEY = os.environ.get("SECRET_KEY")
    DEBUG = os.environ.get("FLASK_DEBUG", "False").lower() == "true"

    # CORS Configuration
    CORS_ORIGINS = [
        origin.strip()
        for origin in os.environ.get(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173,https://coraxcolab.com",
        ).split(",")
        if origin.strip()
    ]

    # JSONConfiguration - DisableASCIIEscape to allow Western to be displayed directly (instead of \uXXXX Format)
    JSON_AS_ASCII = False

    # LLMConfiguration (uniform useOpenAIFormat)
    LLM_API_KEY = os.environ.get("LLM_API_KEY")
    LLM_BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.openai.com/v1")
    LLM_MODEL_NAME = os.environ.get("LLM_MODEL_NAME", "gpt-4o-mini")

    # Provider specific keys
    ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
    GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
    TOGETHER_API_KEY = os.environ.get("TOGETHER_API_KEY")
    COHERE_API_KEY = os.environ.get("COHERE_API_KEY")
    MISTRAL_API_KEY = os.environ.get("MISTRAL_API_KEY")
    OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY")

    # ZepConfiguration
    ZEP_API_KEY = os.environ.get("ZEP_API_KEY")

    # File upload configuration
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50MB
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "../uploads")
    ALLOWED_EXTENSIONS = {"pdf", "md", "txt", "markdown"}

    # Text processing configuration
    DEFAULT_CHUNK_SIZE = 500  # Default cut size
    DEFAULT_CHUNK_OVERLAP = 50  # Default overlap size

    # OASISSimulation configuration
    OASIS_DEFAULT_MAX_ROUNDS = int(os.environ.get("OASIS_DEFAULT_MAX_ROUNDS", "10"))
    OASIS_SIMULATION_DATA_DIR = os.path.join(
        os.path.dirname(__file__), "../uploads/simulations"
    )

    # OASISAction configurations available on the platform
    OASIS_TWITTER_ACTIONS = [
        "CREATE_POST",
        "LIKE_POST",
        "REPOST",
        "FOLLOW",
        "DO_NOTHING",
        "QUOTE_POST",
    ]
    OASIS_REDDIT_ACTIONS = [
        "LIKE_POST",
        "DISLIKE_POST",
        "CREATE_POST",
        "CREATE_COMMENT",
        "LIKE_COMMENT",
        "DISLIKE_COMMENT",
        "SEARCH_POSTS",
        "SEARCH_USER",
        "TREND",
        "REFRESH",
        "DO_NOTHING",
        "FOLLOW",
        "MUTE",
    ]

    # Report AgentConfiguration
    REPORT_AGENT_MAX_TOOL_CALLS = int(
        os.environ.get("REPORT_AGENT_MAX_TOOL_CALLS", "5")
    )
    REPORT_AGENT_MAX_REFLECTION_ROUNDS = int(
        os.environ.get("REPORT_AGENT_MAX_REFLECTION_ROUNDS", "2")
    )
    REPORT_AGENT_TEMPERATURE = float(os.environ.get("REPORT_AGENT_TEMPERATURE", "0.5"))

    @classmethod
    def validate(cls):
        """Verify necessary configuration"""
        errors = []

        if not cls.SECRET_KEY:
            errors.append(
                "SECRET_KEY is not set. Please set it in the .env file or environment variables."
            )

        if not cls.LLM_API_KEY:
            pass
            # errors.append("LLM_API_KEY Not configured")
        if not cls.ZEP_API_KEY:
            pass
            # errors.append("ZEP_API_KEY Not configured")
        return errors


class LLMProvider:
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    OLLAMA = "ollama"
    GROQ = "groq"
    TOGETHER = "together"
    COHERE = "cohere"
    MISTRAL = "mistral"
    OPENROUTER = "openrouter"


# Available LLM backends configuration
AVAILABLE_LLMS = {
    LLMProvider.OPENAI: {
        "name": "OpenAI (GPT-4o)",
        "base_url": "https://api.openai.com/v1",
        "model": "gpt-4o",
    },
    LLMProvider.ANTHROPIC: {
        "name": "Anthropic (Claude 3.5 Sonnet)",
        "base_url": "https://api.anthropic.com/v1",
        "model": "claude-3-5-sonnet-20240620",
    },
    LLMProvider.OLLAMA: {
        "name": "Ollama (Local Llama 3)",
        "base_url": "http://localhost:11434/v1",
        "model": "llama3",
    },
    LLMProvider.GROQ: {
        "name": "Groq (Llama 3 70B)",
        "base_url": "https://api.groq.com/openai/v1",
        "model": "llama3-70b-8192",
    },
    LLMProvider.TOGETHER: {
        "name": "Together AI (Mixtral 8x7B)",
        "base_url": "https://api.together.xyz/v1",
        "model": "mistralai/Mixtral-8x7B-Instruct-v0.1",
    },
    LLMProvider.COHERE: {
        "name": "Cohere (Command R+)",
        "base_url": "https://api.cohere.ai/v1",
        "model": "command-r-plus",
    },
    LLMProvider.MISTRAL: {
        "name": "Mistral (Mistral Large)",
        "base_url": "https://api.mistral.ai/v1",
        "model": "mistral-large-latest",
    },
    LLMProvider.OPENROUTER: {
        "name": "OpenRouter",
        "base_url": "https://openrouter.ai/api/v1",
        "model": "meta-llama/llama-3-70b-instruct",
    },
}
