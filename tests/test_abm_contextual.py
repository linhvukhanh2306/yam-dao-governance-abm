
import pytest

from src.abm_contextual import (
    measure_dao_state,
    run_contextual_abm,
)
from src.abm import create_agents
from src.contextual_payoff import (
    ContextualPayoffParameters,
    calculate_contextual_payoffs,
)


def test_runs_correct_number_of_rounds():
    results = run_contextual_abm(rounds=10)

    assert len(results) == 10
    assert results[0]["round"] == 1
    assert results[-1]["round"] == 10


def test_uses_previous_round_state():
    members = create_agents()
    initial_state, _ = measure_dao_state(members)

    expected_payoffs = calculate_contextual_payoffs(
        initial_state,
        ContextualPayoffParameters(),
    )

    results = run_contextual_abm(rounds=2)

    assert results[0]["previous_turnout"] == pytest.approx(
        initial_state.turnout
    )

    assert results[0]["payoff_A"] == pytest.approx(
        expected_payoffs["A"]
    )

    assert results[1]["previous_turnout"] == pytest.approx(
        results[0]["current_turnout"]
    )


def test_voting_power_is_preserved():
    results = run_contextual_abm(rounds=10)

    for row in results:
        assert row["allocated_power"] == pytest.approx(150)
        assert 0 <= row["votes_cast"] <= 150


def test_metrics_are_valid():
    results = run_contextual_abm(rounds=10)

    for row in results:
        assert 0 <= row["current_turnout"] <= 1
        assert 0 <= row["delegation_rate"] <= 1
        assert 0 <= row["hhi"] <= 1


def test_default_all_active():
    results = run_contextual_abm(rounds=10)

    for row in results:
        assert row["strategy"] == "A"
        assert row["current_turnout"] == 1.0


def test_zero_rounds():
    assert run_contextual_abm(rounds=0) == []


def test_negative_rounds():
    with pytest.raises(ValueError):
        run_contextual_abm(rounds=-1)
