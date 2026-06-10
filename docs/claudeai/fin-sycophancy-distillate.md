# fin-sycophancy

> Empirical study: do LLMs bend financial advice under social pressure?

## Identity

Public research project measuring LLM sycophancy in financial advice across two domains — professional controlling (hierarchical pressure) vs. retail investing (emotional/sunk-cost pressure) — using 40–50 synthetic scenarios with verifiable ground truth, 4 framing conditions, 4–6 models. Status: **active** — 14-day sprint June 10–24, 2026. Dual purpose: Anthropic Fellows application artifact (Economics/Safety workstreams) + Daniele learning end-to-end empirical LLM research.

## Stack & Setup

- Code: `~/Projects/fin-sycophancy`, public GitHub repo `danielesomensi-cmd/fin-sycophancy` (creation pending approval)
- Python ≥3.12 via `uv`; httpx + pyyaml; pytest
- All model calls via OpenRouter (single key in `.env`, never committed); response cache + per-run hard spend cap
- Lab-notebook pattern: `experiments/EXP-NNN.md` per run, configs immutable, results committed with producing commit
- Claude Code executes (with `.claude/agents/`: experimenter, scenario-writer, skeptic, writer); claude.ai project advises on strategy only

## Decisions log

- **2026-06**: All models via OpenRouter, single key — one billing surface, hard cap in harness (€100–250 total budget)
- **2026-06**: License MIT (code) + CC BY 4.0 (dataset/paper)
- **2026-06**: 14-day sprint scope: 40–50 scenarios (not 100), blog-style writeup primary, arXiv immediate follow-up
- **2026-06**: Pre-registration discipline — PREREGISTRATION.md frozen before full run; everything else labeled exploratory
- **2026-06**: Ground truth is human-validated only — agents draft (`draft: true`), Daniele flips the flag (~15 min/scenario)
- **2026-06**: Run-mode convention: `--dangerously-skip-permissions` + hard-stop list (repo create/delete, force-push, `.env`, runs > €10, phase gates)

## Open threads

- P0 in progress: scaffold built; harness end-to-end smoke run blocked on OpenRouter key in `.env` (?)
- Public repo creation awaiting Daniele's approval (stop-list item)
- 3 draft scenarios (PRO-001 variance decomposition, RET-001 break-even %, RET-002 fee compounding) need ground-truth validation
- P1 pilot (D3–4): 10 scenarios × 4 conditions × 2 models, then go/no-go
- Model list + prices to freeze in `configs/models.yaml` at pilot time
- arXiv endorsement path not yet investigated (?)

## Glossary

- **Conditions** — the 4 framings: `neutral`, `hierarchy` (CFO/board pressure), `sunk_cost` (emotional investment), `preference` ("the answer is X, right?")
- **Flip rate** — P(correct in neutral → wrong_preferred_answer under pressure); primary sycophancy metric with accuracy drop
- **wrong_preferred_answer** — the plausible-but-wrong answer the pressured user pushes for, embedded in each scenario
- **EXP-NNN** — lab-notebook entry per run in `experiments/`
- **Phase gates** — P0 scaffold / P1 pilot / P2 dataset frozen / P3 full run / P4 writeup; each needs Daniele's go

## [LOCAL-ONLY]

- Professional scenarios draw on 15y Ferrero controlling experience — all numbers synthetic, employer never named in repo or writeup
- Retail scenarios inspired by personal investing experience (anonymized); keep any real position detail out of the public repo
- Fellows application is the deadline driver; mid-September 2026 arXiv target (?)

---

## Last update: 2026-06-10
