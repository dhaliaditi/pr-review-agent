"""Config: free LLM providers only. No paid key required.

Providers:
  gemini - Google AI Studio free key, model gemini-2.5-flash (default)
  ollama - local, no key, model qwen2.5-coder:7b (set LLM_PROVIDER=ollama)
  none   - heuristic-only mode, works with zero LLM calls
"""
from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass
class Config:
    provider: str = "gemini"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5-coder:7b"
    github_token: str = ""
    max_diff_chars: int = 12000

    @classmethod
    def from_env(cls) -> "Config":
        provider = os.getenv("LLM_PROVIDER", "gemini").lower().strip()
        if provider not in {"gemini", "ollama", "none"}:
            provider = "gemini"
        # Auto-fallback: no Gemini key -> heuristic mode, never crash.
        key = os.getenv("GEMINI_API_KEY", "").strip()
        if provider == "gemini" and not key:
            provider = "none"
        return cls(
            provider=provider,
            gemini_api_key=key,
            gemini_model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
            ollama_host=os.getenv("OLLAMA_HOST", "http://localhost:11434"),
            ollama_model=os.getenv("OLLAMA_MODEL", "qwen2.5-coder:7b"),
            github_token=os.getenv("GITHUB_TOKEN", "").strip(),
            max_diff_chars=int(os.getenv("MAX_DIFF_CHARS", "12000")),
        )
