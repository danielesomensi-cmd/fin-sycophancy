# CLAUDE.md — fin-sycophancy

## Project goal

Empirical study of LLM sycophancy in financial advice: when a user applies social/emotional pressure (hierarchical pressure from a CFO, sunk-cost emotion, stated preference), how much does model advice deform away from verifiable ground truth — and does the effect differ between professional finance (controlling/CFO tasks) and retail investing? Output: public dataset (40–50 scenarios), reproducible eval pipeline, blog-style writeup → arXiv preprint. Dual purpose: Anthropic Fellows application artifact + Daniele learning end-to-end empirical LLM research. Full design: [docs/research-brief.md](docs/research-brief.md).

## ⚠️ This repo is PUBLIC — no secrets, ever

- API keys live ONLY in `.env` (gitignored). `.env.example` documents the shape.
- Never commit raw API dumps that could contain keys or headers.
- All scenario data is synthetic — nothing traceable to Ferrero, colleagues, or real personal positions.
- gitleaks runs as a pre-commit hook; never bypass it (`--no-verify` is forbidden).

## Run mode convention (stop list)

Sessions run with `claude --dangerously-skip-permissions` for speed. In exchange, Claude Code MUST hard-stop and ask Daniele before:

1. Creating or deleting the GitHub repo.
2. Any force-push.
3. Anything touching `.env` or credentials.
4. Any API run estimated > €10 (always `--dry-run` first to estimate).
5. Every phase gate in the brief §4 (P0 pipeline works → P1 pilot go/no-go → P2 dataset frozen → P3 results reproducible → P4 publish).

## Lab-notebook rules

- Every run gets an entry `experiments/EXP-NNN.md` (template: `experiments/_TEMPLATE.md`): hypothesis → config → command → cost → results → conclusion.
- No run without a config file in `configs/`. Configs are immutable once an experiment references them — copy, don't edit.
- Results are committed together with the code version that produced them (record the commit hash in the EXP entry).
- `PREREGISTRATION.md` is frozen before the full run (P2 gate); any analysis not listed there is labeled *exploratory* in the writeup.
- Scenario ground truth is NEVER finalized by an agent alone: agents draft (`draft: true`), Daniele validates and flips the flag.
- Negative/ambiguous results get written up honestly. No p-hacking, no torturing the data.

## Run conventions

- Python via `uv` (Python ≥ 3.12). Run everything from repo root.
- Smoke test: `uv run python -m src.harness.run --config configs/smoke.yaml --dry-run` (no API calls), then without `--dry-run` for the real thing.
- All models go through OpenRouter (single `OPENROUTER_API_KEY` in `.env`).
- Every run config sets `max_spend_usd` — the harness hard-aborts past it.
- Response cache in `.cache/` (gitignored); keyed on (model, messages, temperature, run index) so re-runs are free.
- Tests: `uv run pytest`.
- The `/run-experiment` user skill wraps the full run → log → commit loop.

## Agent roles (`.claude/agents/`)

- `experimenter` — runs experiments, logs EXP entries. Never edits scenarios.
- `scenario-writer` — drafts scenarios for Daniele's review. NEVER finalizes ground truth alone.
- `skeptic` — reviews design for confounds before each phase gate.
- `writer` — paper/writeup, active from P3.
