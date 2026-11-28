
import pytest

from src.evolution import (
    EvolutionConfig,
    choose_best_response,
    run_evolution,
)
from src.payoff import PayoffParameters


def test_choose_active():
    payoffs = {"A": 6, "D": 5, "N": 1}

    assert choose_best_response(payoffs) == "A"


def test_choose_delegate():
    payoffs = {"A": 2, "D": 8, "N": 1}

    assert choose_best_response(payoffs) == "D"


def test_choose_inactive():
    payoffs = {"A": -3, "D": -1, "N": 0}

    assert choose_best_response(payoffs) == "N"


def test_tie_breaking():
    payoffs = {"A": 5, "D": 5, "N": 1}

    # Quy tắc hiện tại: ưu tiên A nếu hòa.
    assert choose_best_response(payoffs) == "A"


def test_strategy_changes_to_best_response():
    result = run_evolution(
        initial_strategy="N",
        config=EvolutionConfig(rounds=5),
    )

    assert len(result) == 5
    assert result[0]["previous_strategy"] == "N"
    assert result[0]["next_strategy"] == "A"
    assert result[-1]["next_strategy"] == "A"


def test_custom_payoff_changes_strategy():
    params = PayoffParameters(
        active_benefit=3,
        active_cost=4,
        delegate_benefit=10,
        delegate_cost=2,
        inactive_benefit=1,
        inactive_cost=0,
    )

    result = run_evolution(
        initial_strategy="A",
        params=params,
        config=EvolutionConfig(rounds=3),
    )

    assert all(
        row["next_strategy"] == "D"
        for row in result
    )


def test_zero_rounds():
    result = run_evolution(
        config=EvolutionConfig(rounds=0),
    )

    assert result == []


def test_negative_rounds():
    with pytest.raises(ValueError):
        run_evolution(
            config=EvolutionConfig(rounds=-1),
        )


def test_invalid_initial_strategy():
    with pytest.raises(ValueError):
        run_evolution(
            initial_strategy="X",
        )
