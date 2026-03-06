from __future__ import annotations

from abc import ABC, abstractmethod

import requests

from app.config import Settings


class LLMProvider(ABC):
    @property
    @abstractmethod
    def is_available(self) -> bool:
        ...

    @abstractmethod
    def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        ...


class MockLLMProvider(LLMProvider):
    @property
    def is_available(self) -> bool:
        return False

    def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        return "Mock mode active. Deterministic agent logic produced this report without external LLM calls."


class OpenAICompatibleProvider(LLMProvider):
    def __init__(
        self,
        api_key: str,
        base_url: str,
        model: str,
        timeout_sec: int = 30,
    ) -> None:
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout_sec = timeout_sec

    @property
    def is_available(self) -> bool:
        return bool(self.api_key)

    def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.2,
        }
        response = requests.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json=payload,
            timeout=self.timeout_sec,
        )
        response.raise_for_status()
        body = response.json()
        return body["choices"][0]["message"]["content"].strip()


def create_llm_provider(settings: Settings) -> LLMProvider:
    if settings.openai_api_key:
        return OpenAICompatibleProvider(
            api_key=settings.openai_api_key,
            base_url="https://api.openai.com/v1",
            model="gpt-4o-mini",
            timeout_sec=settings.request_timeout_sec,
        )
    if settings.groq_api_key:
        return OpenAICompatibleProvider(
            api_key=settings.groq_api_key,
            base_url="https://api.groq.com/openai/v1",
            model="llama-3.1-8b-instant",
            timeout_sec=settings.request_timeout_sec,
        )
    return MockLLMProvider()
