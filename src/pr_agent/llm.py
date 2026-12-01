"""Free LLM client. Uses only stdlib + requests, no paid SDK needed."""
from __future__ import annotations

import json

import requests

from .config import Config


class LLMClient:
    def __init__(self, cfg: Config):
        self.cfg = cfg

    def generate(self, prompt: str) -> str:
        if self.cfg.provider == "gemini":
            return self._gemini(prompt)
        if self.cfg.provider == "ollama":
            return self._ollama(prompt)
        return ""

    def _gemini(self, prompt: str) -> str:
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.cfg.gemini_model}:generateContent"
        )
        r = requests.post(
            url,
            params={"key": self.cfg.gemini_api_key},
            json={"contents": [{"parts": [{"text": prompt}]}]},
            timeout=60,
        )
        r.raise_for_status()
        data = r.json()
        try:
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError, TypeError):
            return ""

    def _ollama(self, prompt: str) -> str:
        r = requests.post(
            f"{self.cfg.ollama_host}/api/generate",
            json={"model": self.cfg.ollama_model, "prompt": prompt, "stream": False},
            timeout=120,
        )
        r.raise_for_status()
        return r.json().get("response", "")
