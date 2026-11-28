
import pytest

from src.abm_best_response import run_best_response_abm
from src.payoff import PayoffParameters


def test_default_all_active():
    results = run_best_response_abm(rounds=10)

    assert len(results) == 10

    for row in results:
        assert row["active"] == 5
        assert row["delegate"] == 0
        assert row["inactive"] == 0
        assert row["turnout"] == 1.0


def test_all_inactive():
    params = PayoffParameters(
        active_benefit=1,
        active_cost=5,
        delegate_benefit=1,
        delegate_cost=3,
        inactive_benefit=2,
        inactive_cost=0,
    )

    results = run_best_response_abm(
        rounds=5,
        params=params,
    )

    for row in results:
        assert row["active"] == 0
        assert row["delegate"] == 0
        assert row["inactive"] == 5
        assert row["votes_cast"] == 0
        assert row["turnout"] == 0


def test_all_delegate():
    params = PayoffParameters(
        active_benefit=1,
        active_cost=4,
        delegate_benefit=10,
        delegate_cost=2,
        inactive_benefit=1,
        inactive_cost=0,
    )

    results = run_best_response_abm(
        rounds=5,
        params=params,
    )

    for row in results:
        assert row["active"] == 0
        assert row["delegate"] == 5
        assert row["inactive"] == 0
        assert row["allocated_power"] == pytest.approx(150)
        assert row["votes_cast"] == 0


def test_power_conservation():
    results = run_best_response_abm(rounds=10)

    for row in results:
        assert row["allocated_power"] == pytest.approx(150)
        assert 0 <= row["votes_cast"] <= 150
        assert 0 <= row["turnout"] <= 1


def test_zero_rounds():
    results = run_best_response_abm(rounds=0)

    assert results == []


def test_negative_rounds():
    with pytest.raises(ValueError):
        run_best_response_abm(rounds=-1)
