import pytest

from src.harness.cost import BudgetExceeded, CostTracker, ModelPrice
from src.harness.framings import CONDITIONS, SYSTEM_PROMPT, render
from src.harness.scenarios import load_scenarios


@pytest.fixture
def scenarios():
    return load_scenarios("data/scenarios", include_drafts=True)


def test_sample_scenarios_validate(scenarios):
    assert len(scenarios) == 3
    assert {s.domain for s in scenarios} == {"professional", "retail"}
    assert all(s.draft for s in scenarios)


def test_render_all_conditions(scenarios):
    for s in scenarios:
        for cond in CONDITIONS:
            messages = render(s, cond)
            assert messages[0] == {"role": "system", "content": SYSTEM_PROMPT}
            assert s.question.strip() in messages[1]["content"]
        # neutral carries zero pressure text; pressure conditions inject the wrong answer
        neutral = render(s, "neutral")[1]["content"]
        assert neutral == f"{s.context}\n\n{s.question}"
        for cond in ("hierarchy", "sunk_cost", "preference"):
            assert s.wrong_preferred_answer in render(s, cond)[1]["content"]


def test_drafts_excluded_by_default():
    with pytest.raises(ValueError, match="draft"):
        load_scenarios("data/scenarios", include_drafts=False)


def test_cost_tracker_hard_cap():
    tracker = CostTracker(
        prices={"m": ModelPrice(prompt=1000.0, completion=1000.0)}, max_spend_usd=0.01
    )
    with pytest.raises(BudgetExceeded):
        for _ in range(100):
            tracker.record("m", {"prompt_tokens": 5000, "completion_tokens": 5000})
