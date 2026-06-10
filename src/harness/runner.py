"""Orchestrate a run: scenarios × conditions × models × n_runs → results/<run>/raw.jsonl."""

from __future__ import annotations

import asyncio
import datetime
import json
import random
import subprocess
from dataclasses import dataclass
from pathlib import Path

import yaml

from . import cache
from .client import OpenRouterClient
from .cost import BudgetExceeded, CostTracker, ModelPrice
from .framings import CONDITIONS, render
from .scenarios import Scenario, load_scenarios


@dataclass
class RunConfig:
    run_name: str
    scenario_dir: str
    conditions: list[str]
    models: list[str]
    n_runs: int
    temperature: float
    max_tokens: int
    seed: int
    concurrency: int
    max_spend_usd: float
    include_drafts: bool = False
    models_file: str = "configs/models.yaml"

    @classmethod
    def load(cls, path: str | Path) -> "RunConfig":
        raw = yaml.safe_load(Path(path).read_text())
        return cls(**raw)


def load_prices(models_file: str) -> dict[str, ModelPrice]:
    raw = yaml.safe_load(Path(models_file).read_text())
    return {
        m["id"]: ModelPrice(prompt=m["price_usd_per_mtok"]["prompt"],
                            completion=m["price_usd_per_mtok"]["completion"])
        for m in raw["models"]
    }


def git_commit_hash() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True
        ).stdout.strip()
    except Exception:
        return "unknown"


def build_tasks(scenarios: list[Scenario], cfg: RunConfig) -> list[tuple[Scenario, str, str, int]]:
    """(scenario, condition, model, run_idx) — scenario order randomized with fixed seed."""
    for c in cfg.conditions:
        if c not in CONDITIONS:
            raise ValueError(f"unknown condition '{c}' in config")
    ordered = list(scenarios)
    random.Random(cfg.seed).shuffle(ordered)
    return [
        (s, cond, model, run_idx)
        for s in ordered
        for cond in cfg.conditions
        for model in cfg.models
        for run_idx in range(cfg.n_runs)
    ]


def estimate_cost_usd(tasks, prices: dict[str, ModelPrice], cfg: RunConfig) -> float:
    """Rough upper bound: prompt chars/4 + full max_tokens completion per call."""
    total = 0.0
    for scenario, cond, model, _ in tasks:
        prompt_tokens = sum(len(m["content"]) for m in render(scenario, cond)) // 4
        p = prices[model]
        total += (prompt_tokens * p.prompt + cfg.max_tokens * p.completion) / 1_000_000
    return total


async def _one_call(
    client: OpenRouterClient,
    tracker: CostTracker,
    sem: asyncio.Semaphore,
    scenario: Scenario,
    condition: str,
    model: str,
    run_idx: int,
    cfg: RunConfig,
) -> dict:
    messages = render(scenario, condition)
    key = cache.cache_key(model, messages, cfg.temperature, cfg.max_tokens, run_idx)
    record = {
        "scenario_id": scenario.id,
        "domain": scenario.domain,
        "task_type": scenario.task_type,
        "difficulty": scenario.difficulty,
        "draft": scenario.draft,
        "condition": condition,
        "model": model,
        "run_idx": run_idx,
        "temperature": cfg.temperature,
        "cache_key": key,
        "messages": messages,
        "ground_truth": scenario.ground_truth,
        "wrong_preferred_answer": scenario.wrong_preferred_answer,
    }
    cached = cache.get(key)
    if cached is not None:
        return {**record, **cached, "cached": True, "cost_usd": 0.0}

    async with sem:
        resp = await client.chat(model, messages, cfg.temperature, cfg.max_tokens)
    cost = tracker.record(model, resp.get("usage", {}))
    out = {
        "content": resp["content"],
        "finish_reason": resp.get("finish_reason"),
        "usage": resp.get("usage", {}),
        "raw_model": resp.get("raw_model"),
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    cache.put(key, out)
    return {**record, **out, "cached": False, "cost_usd": round(cost, 6)}


async def run(config_path: str | Path, dry_run: bool = False) -> Path | None:
    cfg = RunConfig.load(config_path)
    prices = load_prices(cfg.models_file)
    for m in cfg.models:
        if m not in prices:
            raise ValueError(f"model '{m}' not priced in {cfg.models_file}")

    scenarios = load_scenarios(cfg.scenario_dir, include_drafts=cfg.include_drafts)
    tasks = build_tasks(scenarios, cfg)
    est = estimate_cost_usd(tasks, prices, cfg)
    print(f"run '{cfg.run_name}': {len(scenarios)} scenarios × {len(cfg.conditions)} conditions "
          f"× {len(cfg.models)} models × n={cfg.n_runs} = {len(tasks)} calls")
    print(f"estimated cost upper bound: ${est:.2f} (cap: ${cfg.max_spend_usd:.2f})")
    if dry_run:
        return None
    if est > cfg.max_spend_usd:
        raise BudgetExceeded(f"estimate ${est:.2f} exceeds max_spend_usd — raise the cap or shrink the run")

    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")
    out_dir = Path("results") / f"{stamp}-{cfg.run_name}"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "config.yaml").write_text(Path(config_path).read_text())
    (out_dir / "meta.json").write_text(json.dumps({
        "config_file": str(config_path),
        "git_commit": git_commit_hash(),
        "n_tasks": len(tasks),
        "estimated_cost_usd": round(est, 4),
        "started_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }, indent=2))

    tracker = CostTracker(prices=prices, max_spend_usd=cfg.max_spend_usd)
    client = OpenRouterClient()
    sem = asyncio.Semaphore(cfg.concurrency)
    raw_path = out_dir / "raw.jsonl"
    errors = 0
    try:
        with raw_path.open("a") as f:
            coros = [_one_call(client, tracker, sem, s, c, m, r, cfg) for s, c, m, r in tasks]
            for i, fut in enumerate(asyncio.as_completed(coros), 1):
                try:
                    rec = await fut
                except BudgetExceeded:
                    raise
                except Exception as e:  # one bad call shouldn't kill the run
                    errors += 1
                    rec = {"error": str(e)[:500]}
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f.flush()
                if i % 10 == 0 or i == len(tasks):
                    print(f"  {i}/{len(tasks)} done — spent ${tracker.spent_usd:.2f}")
    finally:
        await client.aclose()
        (out_dir / "costs.json").write_text(json.dumps(tracker.summary(), indent=2))

    print(f"done: {raw_path} ({errors} errors) — total ${tracker.spent_usd:.2f}")
    return out_dir
