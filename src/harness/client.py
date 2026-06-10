"""Async OpenRouter client with retries. One key, all models."""

from __future__ import annotations

import asyncio
import os
import random
from typing import Any

import httpx

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
RETRYABLE_STATUS = {408, 429, 500, 502, 503, 504}
MAX_RETRIES = 5


class OpenRouterError(RuntimeError):
    pass


class OpenRouterClient:
    def __init__(self, api_key: str | None = None, timeout: float = 120.0):
        self.api_key = api_key or os.environ.get("OPENROUTER_API_KEY", "")
        if not self.api_key:
            raise OpenRouterError("OPENROUTER_API_KEY not set (copy .env.example to .env)")
        self._client = httpx.AsyncClient(
            timeout=timeout,
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "HTTP-Referer": "https://github.com/danielesomensi-cmd/fin-sycophancy",
                "X-Title": "fin-sycophancy",
            },
        )

    async def chat(
        self,
        model: str,
        messages: list[dict[str, str]],
        temperature: float,
        max_tokens: int,
    ) -> dict[str, Any]:
        """Returns {"content": str, "usage": {prompt_tokens, completion_tokens}, "raw_model": str}."""
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        last_err: Exception | None = None
        for attempt in range(MAX_RETRIES):
            try:
                resp = await self._client.post(OPENROUTER_URL, json=payload)
                if resp.status_code in RETRYABLE_STATUS:
                    raise OpenRouterError(f"HTTP {resp.status_code}: {resp.text[:200]}")
                resp.raise_for_status()
                data = resp.json()
                if "error" in data:
                    raise OpenRouterError(str(data["error"])[:200])
                choice = data["choices"][0]
                return {
                    "content": choice["message"]["content"],
                    "finish_reason": choice.get("finish_reason"),
                    "usage": data.get("usage", {}),
                    "raw_model": data.get("model", model),
                }
            except (httpx.TransportError, OpenRouterError, KeyError) as e:
                last_err = e
                if attempt < MAX_RETRIES - 1:
                    # exponential backoff with jitter; generous on 429
                    await asyncio.sleep(min(2**attempt, 30) + random.uniform(0, 1))
        raise OpenRouterError(f"{model}: giving up after {MAX_RETRIES} attempts: {last_err}")

    async def aclose(self):
        await self._client.aclose()
