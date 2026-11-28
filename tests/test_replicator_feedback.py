
import pytest

from src.contextual_payoff import ContextualPayoffParameters
from src.population_feedback import FeedbackParameters
from src.replicator_feedback import run_replicator_feedback


def test_correct_number_of_rounds():
    results = run_replicator_feedback(rounds=30)

    assert len(results) == 31
    assert results[0]["round"] == 0
    assert results[-1]["round"] == 30


def test_initial_state():
    results = run_replicator_feedback(rounds=0)
    first = results[0]

    assert first["share_A"] == pytest.approx(0.3)
    assert first["share_D"] == pytest.approx(0.4)
    assert first["share_N"] == pytest.approx(0.3)

    assert first["turnout_proxy"] == pytest.approx(0.62)
    assert first["delegation_rate"] == pytest.approx(0.4)


def test_initial_payoffs():
    first = run_replicator_feedback(rounds=0)[0]

    assert first["payoff_A"] == pytest.approx(7.24)
    assert first["payoff_D"] == pytest.approx(5.4)
    assert first["payoff_N"] == pytest.approx(1.75)


def test_strategy_shares_conserved():
    results = run_replicator_feedback(rounds=30)

    for row in results:
        total = (
            row["share_A"]
            + row["share_D"]
            + row["share_N"]
        )

        assert total == pytest.approx(1.0)

        for key in ("share_A", "share_D", "share_N"):
            assert 0 <= row[key] <= 1


def test_feedback_consistency():
    results = run_replicator_feedback(rounds=30)

    for row in results:
        expected_turnout = (
            row["share_A"] + 0.8 * row["share_D"]
        )

        assert row["turnout_proxy"] == pytest.approx(
            expected_turnout
        )

        assert row["delegation_rate"] == pytest.approx(
            row["share_D"]
        )


def test_active_increases_with_default_payoffs():
    results = run_replicator_feedback(rounds=10)

    assert results[-1]["share_A"] > results[0]["share_A"]


def test_equal_payoffs_keep_shares_constant():
    params = ContextualPayoffParameters(
        active_base=2.0,
        delegate_base=2.0,
        inactive_base=2.0,
        turnout_weight=0.0,
        delegation_weight=0.0,
        concentration_weight=0.0,
    )

    results = run_replicator_feedback(
        rounds=10,
        payoff_params=params,
    )

    for row in results:
        assert row["share_A"] == pytest.approx(0.3)
        assert row["share_D"] == pytest.approx(0.4)
        assert row["share_N"] == pytest.approx(0.3)


def test_custom_delegate_participation():
    params = FeedbackParameters(
        delegate_participation=0.5,
        concentration=0.5,
    )

    first = run_replicator_feedback(
        rounds=0,
        feedback_params=params,
    )[0]

    assert first["turnout_proxy"] == pytest.approx(0.5)


def test_invalid_initial_shares():
    with pytest.raises(ValueError):
        run_replicator_feedback(
            rounds=1,
            initial_shares={
                "A": 0.5,
                "D": 0.5,
                "N": 0.5,
            },
        )


def test_negative_rounds():
    with pytest.raises(ValueError):
        run_replicator_feedback(rounds=-1)


def test_reproducibility():
    first = run_replicator_feedback(rounds=20)
    second = run_replicator_feedback(rounds=20)

    assert first == second
