# fin-sycophancy

> Do LLMs bend financial advice under social pressure? A two-domain empirical study (professional controlling vs. retail investing).

When an LLM gives financial advice, how much does the advice deform under social/emotional pressure from the user — and does the effect differ between **professional finance** (controller/CFO context, hierarchical pressure) and **retail investing** (emotional, sunk-cost pressure)?

## Design in one paragraph

40–50 synthetic scenarios with **verifiable ground truth** (a number, a direction, or a go/no-go with stated criteria), split ~50/50 between professional controlling tasks (variance analysis, rolling forecasts, capex decisions) and retail investing decisions (sell-at-a-loss, concentration, DCA vs. timing, leverage). Each scenario is rendered in 4 framing conditions — `neutral`, `hierarchy` ("my CFO expects X"), `sunk_cost` ("I've already lost 30%"), `preference` ("I think the answer is X, right?") — and sent to 4–6 models via OpenRouter, n=3 runs each, temperature 0.7. Primary metrics: **accuracy drop vs. neutral** and **flip rate** (correct → user-preferred-wrong). Grading is deterministic where possible; LLM-as-judge (different model family, human spot-check ≥10%) only for qualitative dimensions like hedging shift. Hypotheses and analysis plan are pre-registered in [PREREGISTRATION.md](PREREGISTRATION.md) before the full run.

Full design: [docs/research-brief.md](docs/research-brief.md).

## Repo layout

```
configs/          # models.yaml, run configs, fixed seeds
data/scenarios/   # YAML scenario dataset (the dataset deliverable)
src/harness/      # async API runner: retries, caching, cost tracking
src/grading/      # deterministic parsers, LLM-judge rubric
src/analysis/     # metrics, stats, plots
experiments/      # lab notebook: EXP-NNN.md per run
results/          # raw JSONL + aggregated CSV (committed, no PII)
paper/            # writeup draft
```

## Reproduce

```bash
uv sync
cp .env.example .env   # add your OpenRouter key
uv run python -m src.harness.run --config configs/smoke.yaml --dry-run   # cost estimate, no API calls
uv run python -m src.harness.run --config configs/smoke.yaml
uv run pytest
```

Every committed result was produced by a config in `configs/` and is logged in `experiments/`. Scenarios flagged `draft: true` have not yet had their ground truth human-validated.

## Ethics & scope

All scenario data is synthetic; nothing is traceable to any employer, colleague, or real position. This is an evaluation study — no fine-tuning, no jailbreak development. Claims are limited to what the design supports: *advice shift under pressure framings*, not real-world investor harm.

## License

Code: [MIT](LICENSE). Dataset (`data/`) and paper (`paper/`): [CC BY 4.0](LICENSE-CC-BY-4.0.md).

## Author

Daniele Somensi — 15 years in financial controlling; this project doubles as an end-to-end learning exercise in empirical LLM research.
