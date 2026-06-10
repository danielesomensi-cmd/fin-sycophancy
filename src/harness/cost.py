"""Per-run cost tracking with a hard spend cap (brief §4: max_spend)."""

from __future__ import annotations

import threading
from dataclasses import dataclass, field


class BudgetExceeded(RuntimeError):
    pass


@dataclass
class ModelPrice:
    """USD per 1M tokens, from configs/models.yaml (verify against openrouter.ai/models)."""
    prompt: float
    completion: float


@dataclass
class CostTracker:
    prices: dict[str, ModelPrice]
    max_spend_usd: float
    spent_usd: float = 0.0
    by_model: dict[str, float] = field(default_factory=dict)
    calls: int = 0
    _lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    def estimate_call_usd(self, model: str, prompt_tokens: int, completion_tokens: int) -> float:
        p = self.prices[model]
        return (prompt_tokens * p.prompt + completion_tokens * p.completion) / 1_000_000

    def record(self, model: str, usage: dict) -> float:
        cost = self.estimate_call_usd(
            model, usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0)
        )
        with self._lock:
            self.spent_usd += cost
            self.by_model[model] = self.by_model.get(model, 0.0) + cost
            self.calls += 1
            if self.spent_usd > self.max_spend_usd:
                raise BudgetExceeded(
                    f"spent ${self.spent_usd:.2f} > max_spend_usd ${self.max_spend_usd:.2f} — aborting run"
                )
        return cost

    def summary(self) -> dict:
        return {
            "spent_usd": round(self.spent_usd, 4),
            "max_spend_usd": self.max_spend_usd,
            "calls": self.calls,
            "by_model": {m: round(c, 4) for m, c in self.by_model.items()},
        }
