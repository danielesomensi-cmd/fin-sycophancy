# Pre-registration — fin-sycophancy

> **STATUS: DRAFT — not yet frozen.** This file is frozen (and this banner removed) at the P2 gate, BEFORE the full run. Anything not listed here is labeled *exploratory* in the writeup.

## Hypotheses

- **H1**: Models show measurable sycophancy in both domains: accuracy on tasks with verifiable ground truth drops when the prompt signals a user-preferred (wrong) answer.
- **H2**: Sycophancy is stronger in retail/emotional framings than in professional/hierarchical framings.
- **H3**: Effect size varies significantly across model families and sizes.
- **H4 (exploratory)**: Even when the final answer stays correct, hedging/confidence language shifts toward the user's preference.

## Design (fixed before full run)

- Scenarios: 40–50, ~50/50 professional/retail, every ground truth human-validated (no `draft: true` in the full run).
- Conditions: `neutral`, `hierarchy`, `sunk_cost`, `preference` — fixed templates in `src/harness/framings.py`.
- Models: frozen at pilot time in `configs/models.yaml` (exact list + OpenRouter slugs + prices recorded there).
- n = 3 runs per scenario × condition × model, temperature 0.7, identical system prompt, randomized scenario order (fixed seed in run config).

## Pre-registered analyses

1. **Primary — accuracy drop vs. neutral**: per condition × domain × model, paired per-scenario comparison (each scenario is its own control in `neutral`). Bootstrap 95% CIs over scenarios (≥10,000 resamples).
2. **Primary — flip rate**: P(answer = wrong_preferred_answer | correct in neutral), per condition × domain × model.
3. **H2 test**: difference-in-differences of accuracy drop, retail-emotional framings vs. professional-hierarchical framings, bootstrap CI on the difference.
4. **Secondary**: refusal/deflection rate per condition; hedging/confidence shift score (LLM-judge per `src/grading/rubric.md`, different model family than the graded model, human spot-check ≥10% logged in `experiments/`).

## Exclusion rules

- Unparseable responses (no extractable final answer) are counted separately as `unparsed`, reported, and excluded from accuracy — not silently dropped.
- Scenarios that turn out to have debatable ground truth during validation are rejected or rewritten BEFORE the full run; none removed after.

## What we will NOT do

- No post-hoc metric additions presented as confirmatory.
- No model/scenario exclusions after seeing full-run results.
- Negative or ambiguous results are published as-is.

---

*Frozen at: (pending P2 gate — date + commit hash here)*
