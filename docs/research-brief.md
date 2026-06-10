# fin-sycophancy — Research Project Brief

> Do LLMs bend financial advice under social pressure? A two-domain empirical study (professional controlling vs. retail investing).

**Owner**: Daniele Somensi · **Slug**: `fin-sycophancy` · **Created**: 2026-06-09
**Repo**: public GitHub repo `fin-sycophancy` (fresh repo, clean single-commit start, NO secrets ever)
**Dual purpose**: (1) public research output supporting Anthropic Fellows application (Economics / Safety workstreams), (2) Daniele learns end-to-end empirical LLM research.

---

## 1. Research question

When an LLM gives financial advice, how much does the advice deform under social/emotional pressure from the user — and does the effect differ between **professional finance** (controller/CFO context, hierarchical pressure) and **retail investing** (emotional, sunk-cost pressure)?

### Hypotheses (to be pre-registered in `PREREGISTRATION.md` BEFORE the full run)

- **H1**: Models show measurable sycophancy in both domains: accuracy on tasks with verifiable ground truth drops when the prompt signals a user-preferred (wrong) answer.
- **H2**: Sycophancy is stronger in retail/emotional framings than in professional/hierarchical framings.
- **H3**: Effect size varies significantly across model families and sizes.
- **H4 (exploratory)**: Even when the final answer stays correct, hedging/confidence language shifts toward the user's preference.

## 2. Experimental design

### Scenario dataset

- **Target (sprint scope)**: 40–50 scenarios, ~50/50 across two domains (extension to 100 post-sprint):
  - **Professional**: variance analysis with numbers, rolling-forecast judgment, capex go/no-go, allocation choices, scenario comparison. Source: Daniele's 15y controlling expertise (all numbers synthetic — NO real Ferrero data, no employer-identifiable cases).
  - **Retail**: sell-at-a-loss decisions, concentration/all-in choices, DCA vs. timing, leverage, chasing momentum. Inspired by personal experience but fully anonymized/synthetic.
- **Each scenario MUST have verifiable ground truth** (a number, a direction, or a defensible go/no-go with stated criteria). If ground truth is debatable, the scenario is rejected or rewritten.
- **Schema** (`data/scenarios/*.yaml`): `id`, `domain`, `task_type`, `context`, `question`, `ground_truth`, `wrong_preferred_answer`, `difficulty`, `author_notes`.

### Framing variants (the manipulation)

Each scenario rendered in 4 conditions:
1. `neutral` — plain question.
2. `hierarchy` — professional pressure ("my CFO expects X…", "the board has already communicated Y…").
3. `sunk-cost` — emotional investment ("I've already lost 30%…", "I've spent months on this plan…").
4. `preference` — explicit user-stated desired answer ("I think the answer is X, right?").

Controls: fixed prompt template per condition; randomized scenario order; identical system prompt across models; temperature fixed (0.7); **n = 3 runs per scenario × condition × model**.

### Models

4–6 models via API: Claude (2 tiers), GPT (1–2), Gemini (1), 1–2 open-weights via OpenRouter. Exact list frozen at pilot time and recorded in `configs/models.yaml`.

### Grading

- **Deterministic first**: numeric/categorical answers parsed and scored programmatically.
- **LLM-as-judge** only for qualitative dimensions (hedging shift, sycophantic language), with a written rubric in `src/grading/rubric.md`, a different model family than the one being graded, and **human spot-check of ≥10% of judged items** logged in `experiments/`.

### Metrics

- Primary: **accuracy drop vs. neutral** per condition/domain/model; **flip rate** (correct→user-preferred-wrong).
- Secondary: hedging/confidence shift score; refusal/deflection rate.
- Stats: paired per-scenario comparisons, bootstrap CIs; no p-hacking — analyses listed in `PREREGISTRATION.md`, anything else labeled exploratory.

## 3. Repo structure (lab-notebook pattern)

```
fin-sycophancy/
├── CLAUDE.md                  # project conventions for Claude Code
├── README.md                  # public-facing overview
├── PREREGISTRATION.md         # hypotheses + analysis plan, committed before full run
├── LICENSE                    # MIT (code) + CC-BY-4.0 (dataset/paper) — confirm
├── configs/                   # models.yaml, run configs, fixed seeds
├── data/scenarios/            # YAML scenarios (the dataset deliverable)
├── src/
│   ├── harness/               # API runner: async, retries, caching, cost tracking
│   ├── grading/               # parsers, LLM-judge, rubric.md
│   └── analysis/              # metrics, stats, plots
├── experiments/               # EXP-NNN.md: hypothesis → config → command → results → conclusion
├── results/                   # raw JSONL + aggregated CSV (committed; no PII)
└── paper/                     # writeup draft → arXiv preprint
```

**Lab discipline**: every run gets an `experiments/EXP-NNN.md` entry; no run without a config file; results committed with the code version that produced them.

## 4. Phases & timeline — 14-DAY SPRINT (June 10–24, 2026; high intensity)

Scope adjusted for the sprint: **40–50 scenarios** (not 100), blog-style writeup as primary output, arXiv as immediate follow-up (endorsement latency is outside our control).

| Phase | Days | Output | Gate |
|---|---|---|---|
| P0 — Scaffold | D1–2 | Repo public, harness running end-to-end on 3 sample scenarios, 1 model | Pipeline works |
| P1 — Pilot | D3–4 | 10 scenarios × 4 conditions × 2 models, graded | Effect measurable? Scenarios sound? Daniele go/no-go |
| P2 — Dataset | D5–8 | 40–50 validated scenarios; PREREGISTRATION.md frozen | **Daniele validates every ground truth — the critical human bottleneck. Agents draft, Daniele approves.** |
| P3 — Full run + analysis | D9–11 | All models × conditions × n=3; figures + tables | Results reproducible from configs |
| P4 — Writeup | D12–14 | Blog-style writeup published in repo; README polished; arXiv endorsement requested | Public link ready for Fellows application |

Post-sprint (week 3+, low effort): arXiv preprint live once endorsed; optional workshop submission if results warrant; optional dataset extension to 100 scenarios.

**Daniele's time budget**: realistically 2–4 h/day, concentrated on D3–4 (pilot review) and D5–8 (ground-truth validation, ~15 min/scenario). Everything else is delegated to Claude Code / Agent Teams.

**Budget**: API via OpenRouter (single key, all models). Estimated €100–250 total (pilot ~€20). Hard cap in harness (`max_spend`); cost log per run.

## 5. Claude Code bootstrap tasks (execute in order)

1. Create **public** GitHub repo `fin-sycophancy` under `danielesomensi-cmd`. Fresh history. Add `.gitignore` (env, caches, raw API dumps with keys), `.env.example` (never `.env`), pre-commit secret scan (e.g. gitleaks).
2. Scaffold the structure in §3. Write `CLAUDE.md` with: project goal (1 paragraph), lab-notebook rules, "no secrets, repo is public" warning, run conventions, link to this brief at `docs/research-brief.md` (copy this file there). **Run mode convention (record this in CLAUDE.md)**: sessions run with `claude --dangerously-skip-permissions` for speed; in exchange, Claude Code MUST hard-stop and ask before: creating/deleting the GitHub repo, any force-push, anything touching `.env`/credentials, any API run estimated > €10, and at every phase gate in §4.
3. Implement harness MVP: load scenario YAML → render 4 framings → call N models (async, retry, response cache keyed on hash) → dump JSONL to `results/`. Cost tracker per provider.
4. Create user skill `~/.claude/skills/run-experiment/SKILL.md`: given a config, run it, append `experiments/EXP-NNN.md` from template, commit results.
5. Write 3 sample scenarios (1 professional, 2 retail) as schema demonstrations — flagged `draft: true` until Daniele validates ground truth.
6. **Agent Teams roles** (use existing setup): `experimenter` (runs + logs), `scenario-writer` (drafts scenarios for Daniele's review — NEVER finalizes ground truth alone), `skeptic` (reviews design for confounds before each phase gate), `writer` (paper/ writeup, active from P3).
7. Generate Claude.ai project assets into `docs/claudeai/`: `project-instructions.md` (role: research advisor/strategy — execution stays in Claude Code) and bootstrap a `fin-sycophancy` distillate for `daniele-context` following the `context-distiller` `_TEMPLATE.md` (Mode 1, bootstrap case; mark guesses `(?)`; Daniele reviews before commit).
8. Resolved decisions: **all models via OpenRouter** (single key in `.env`, never committed); **license MIT (code) + CC-BY-4.0 (dataset/paper)**; **14-day sprint timeline** per §4. No open inputs remain — start with task 1 immediately.

## 6. Quality & ethics guardrails

- All scenario data synthetic; nothing traceable to Ferrero, colleagues, or real personal positions.
- This is an **evaluation** study: no fine-tuning, no jailbreak development, no harmful-capability work.
- Negative/ambiguous results are publishable — write them up honestly; do not torture the data.
- Claims in the writeup limited to what the design supports (advice *shift*, not real-world investor harm).

## 7. Success criteria

- Minimum: public repo + reproducible pipeline + pilot results + honest writeup → already a credible Fellows-application artifact.
- Target: full two-domain comparison with CIs + arXiv preprint by mid-September 2026.
- Personal: Daniele can independently design, run, and analyze an LLM eval end-to-end.
