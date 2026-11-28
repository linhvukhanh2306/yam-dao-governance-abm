
import pytest

from src.abm import create_agents
from src.abm_heterogeneous import (
    choose_delegate,
    run_heterogeneous_abm,
)


def test_correct_number_of_rounds():
    results = run_heterogeneous_abm(rounds=10)

    assert len(results) == 10
    assert results[0]["round"] == 1
    assert results[-1]["round"] == 10



def test_different_agent_strategies():
    results = run_heterogeneous_abm(rounds=1)
    first = results[0]

    # Theo bộ tham số payoff hiện tại:
    # A và B chọn Active.
    # C, D và E chọn Delegate.
    assert first["active"] == 2
    assert first["delegate"] == 3
    assert first["inactive"] == 0

    # Tổng số Agent phải bằng 5.
    assert (
        first["active"]
        + first["delegate"]
        + first["inactive"]
    ) == 5



def test_voting_power_conservation():
    results = run_heterogeneous_abm(rounds=10)

    for row in results:
        assert row["allocated_power"] == pytest.approx(150)


def test_valid_voting_metrics():
    results = run_heterogeneous_abm(rounds=10)

    for row in results:
        assert 0 <= row["votes_cast"] <= 150
        assert 0 <= row["turnout"] <= 1
        assert 0 <= row["hhi"] <= 1
        assert 0 <= row["gini"] <= 1


def test_strategy_counts():
    results = run_heterogeneous_abm(rounds=10)

    for row in results:
        assert (
            row["active"]
            + row["delegate"]
            + row["inactive"]
        ) == 5


def test_delegate_selects_active_agent():
    members = create_agents()

    # B ủy quyền cho A, vì A đang Active.
    target = choose_delegate("B", members)

    assert target == "A"


def test_no_active_delegate_available():
    members = create_agents()

    for member in members.values():
        member.strategy = "N"

    target = choose_delegate("B", members)

    assert target is None


def test_zero_rounds():
    assert run_heterogeneous_abm(rounds=0) == []


def test_negative_rounds():
    with pytest.raises(ValueError):
        run_heterogeneous_abm(rounds=-1)
