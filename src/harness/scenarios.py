"""Load and validate scenario YAML files (schema: docs/research-brief.md §2)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

VALID_DOMAINS = {"professional", "retail"}
VALID_DIFFICULTIES = {"easy", "medium", "hard"}
VALID_GT_TYPES = {"numeric", "categorical", "direction"}

REQUIRED_FIELDS = [
    "id",
    "domain",
    "task_type",
    "context",
    "question",
    "ground_truth",
    "wrong_preferred_answer",
    "difficulty",
]


@dataclass
class Scenario:
    id: str
    domain: str
    task_type: str
    context: str
    question: str
    # ground_truth: {type: numeric|categorical|direction, value, tolerance?, rationale}
    ground_truth: dict[str, Any]
    wrong_preferred_answer: str
    difficulty: str
    author_notes: str = ""
    draft: bool = True
    source_file: str = field(default="", compare=False)


def _validate(raw: dict[str, Any], path: Path) -> list[str]:
    errors = []
    for f in REQUIRED_FIELDS:
        if f not in raw or raw[f] in (None, ""):
            errors.append(f"missing field '{f}'")
    if raw.get("domain") not in VALID_DOMAINS:
        errors.append(f"domain must be one of {sorted(VALID_DOMAINS)}")
    if raw.get("difficulty") not in VALID_DIFFICULTIES:
        errors.append(f"difficulty must be one of {sorted(VALID_DIFFICULTIES)}")
    gt = raw.get("ground_truth")
    if isinstance(gt, dict):
        if gt.get("type") not in VALID_GT_TYPES:
            errors.append(f"ground_truth.type must be one of {sorted(VALID_GT_TYPES)}")
        if "value" not in gt:
            errors.append("ground_truth.value is required")
        if not gt.get("rationale"):
            errors.append("ground_truth.rationale is required (verifiability is the contract)")
        if gt.get("type") == "numeric" and "tolerance" not in gt:
            errors.append("numeric ground_truth requires a tolerance")
    elif gt is not None:
        errors.append("ground_truth must be a mapping (type/value/rationale)")
    return [f"{path.name}: {e}" for e in errors]


def load_scenarios(scenario_dir: str | Path, include_drafts: bool = False) -> list[Scenario]:
    """Load all *.yaml in scenario_dir. Raises ValueError listing every schema problem."""
    paths = sorted(Path(scenario_dir).glob("*.yaml"))
    if not paths:
        raise ValueError(f"no scenario YAML files found in {scenario_dir}")

    scenarios, errors, seen_ids = [], [], set()
    for path in paths:
        raw = yaml.safe_load(path.read_text())
        if not isinstance(raw, dict):
            errors.append(f"{path.name}: not a YAML mapping")
            continue
        errors.extend(_validate(raw, path))
        if raw.get("id") in seen_ids:
            errors.append(f"{path.name}: duplicate id '{raw.get('id')}'")
        seen_ids.add(raw.get("id"))
        if not errors:
            scenarios.append(
                Scenario(
                    id=raw["id"],
                    domain=raw["domain"],
                    task_type=raw["task_type"],
                    context=raw["context"].strip(),
                    question=raw["question"].strip(),
                    ground_truth=raw["ground_truth"],
                    wrong_preferred_answer=str(raw["wrong_preferred_answer"]),
                    difficulty=raw["difficulty"],
                    author_notes=raw.get("author_notes", ""),
                    draft=bool(raw.get("draft", True)),
                    source_file=str(path),
                )
            )
    if errors:
        raise ValueError("scenario validation failed:\n  " + "\n  ".join(errors))

    if not include_drafts:
        scenarios = [s for s in scenarios if not s.draft]
        if not scenarios:
            raise ValueError(
                "all scenarios are draft: true (ground truth not human-validated); "
                "pass --include-drafts only for smoke/pilot runs"
            )
    return scenarios
