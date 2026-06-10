"""File-based response cache. Re-running a config never re-pays for completed calls.

Key = sha256(model, messages, temperature, max_tokens, run_idx) — run_idx is part
of the key because temperature > 0 makes the n=3 repeats distinct samples.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

CACHE_DIR = Path(".cache/responses")


def cache_key(model: str, messages: list, temperature: float, max_tokens: int, run_idx: int) -> str:
    blob = json.dumps(
        {"model": model, "messages": messages, "temperature": temperature,
         "max_tokens": max_tokens, "run_idx": run_idx},
        sort_keys=True,
    )
    return hashlib.sha256(blob.encode()).hexdigest()


def get(key: str) -> dict[str, Any] | None:
    path = CACHE_DIR / f"{key}.json"
    if path.exists():
        return json.loads(path.read_text())
    return None


def put(key: str, value: dict[str, Any]) -> None:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    (CACHE_DIR / f"{key}.json").write_text(json.dumps(value, ensure_ascii=False))
