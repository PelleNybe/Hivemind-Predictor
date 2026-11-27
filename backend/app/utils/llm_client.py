# SPDX-License-Identifier: AGPL-3.0-only
# Copyright (c) 2026 Corax CoLAB

"""
LLMclient encapsulation
Use uniformlyOpenAIformat call
"""

import json
import re
from typing import Optional, Dict, Any, List
from openai import OpenAI

from ..config import Config, AVAILABLE_LLMS


class LLMClient:
    """LLMclient"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        provider: Optional[str] = None,
    ):
        self.api_key = api_key or Config.LLM_API_KEY
        self.base_url = base_url or Config.LLM_BASE_URL
        self.model = model or Config.LLM_MODEL_NAME

        if provider and provider in AVAILABLE_LLMS:
            self.base_url = AVAILABLE_LLMS[provider]["base_url"]
            self.model = AVAILABLE_LLMS[provider]["model"]
            # Anthropic needs specific key structure usually, but we use an OpenAI wrapper or raw requests
            if provider == "anthropic":
                self.api_key = Config.ANTHROPIC_API_KEY or self.api_key
            elif provider == "groq":
                self.api_key = Config.GROQ_API_KEY or self.api_key
            elif provider == "together":
                self.api_key = Config.TOGETHER_API_KEY or self.api_key
            elif provider == "cohere":
                self.api_key = Config.COHERE_API_KEY or self.api_key
            elif provider == "mistral":
                self.api_key = Config.MISTRAL_API_KEY or self.api_key
            elif provider == "openrouter":
                self.api_key = Config.OPENROUTER_API_KEY or self.api_key

        if not self.api_key and provider != "ollama":
            raise ValueError(f"LLM_API_KEY Not configured for {provider}")

        # Ollama might not need an API key
        if provider == "ollama" and not self.api_key:
            self.api_key = "ollama"

        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.7,
        max_tokens: int = 4096,
        response_format: Optional[Dict] = None,
    ) -> str:
        """
        Send chat request

        Args:
            messages: Message list
            temperature: Temperature parameter
            max_tokens: maximumtokennumber
            response_format: response format (e.g.JSONmodel)

        Returns:
            Model response text
        """
        kwargs = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        if response_format:
            kwargs["response_format"] = response_format

        response = self.client.chat.completions.create(**kwargs)
        content = response.choices[0].message.content
        # Some models (such asMiniMax M2.5) will be incontentContains<think>Thinking content needs to be removed
        content = re.sub(r"<think>[\s\S]*?</think>", "", content).strip()
        return content

    def chat_json(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.3,
        max_tokens: int = 4096,
    ) -> Dict[str, Any]:
        """
        Send chat request and returnJSON

        Args:
            messages: Message list
            temperature: Temperature parameter
            max_tokens: maximumtokennumber

        Returns:
            parsedJSONobject
        """
        response = self.chat(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            response_format={"type": "json_object"},
        )
        # clean upmarkdowncode block tag
        cleaned_response = response.strip()
        cleaned_response = re.sub(
            r"^```(?:json)?\s*\n?", "", cleaned_response, flags=re.IGNORECASE
        )
        cleaned_response = re.sub(r"\n?```\s*$", "", cleaned_response)
        cleaned_response = cleaned_response.strip()

        try:
            return json.loads(cleaned_response)
        except json.JSONDecodeError:
            raise ValueError(f"LLMreturnedJSONInvalid format: {cleaned_response}")
