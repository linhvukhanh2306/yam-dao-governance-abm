
import pytest

from src.abm_heterogeneous import run_heterogeneous_abm


def run_one_round(policy):
    return run_heterogeneous_abm(
        rounds=1,
        delegation_policy=policy,
    )[0]


def test_same_strategy_counts():
    first = run_one_round("first_active")
    trust = run_one_round("trust")

    for key in ("active", "delegate", "inactive"):
        assert first[key] == trust[key]

    assert first["active"] == 2
    assert first["delegate"] == 3
    assert first["inactive"] == 0


def test_same_total_voting_power():
    first = run_one_round("first_active")
    trust = run_one_round("trust")

    assert first["allocated_power"] == pytest.approx(150)
    assert trust["allocated_power"] == pytest.approx(150)


def test_same_turnout():
    first = run_one_round("first_active")
    trust = run_one_round("trust")

    assert first["turnout"] == pytest.approx(1.0)
    assert trust["turnout"] == pytest.approx(1.0)


def test_different_power_concentration():
    first = run_one_round("first_active")
    trust = run_one_round("trust")

    assert first["top_power_share"] == pytest.approx(
        130 / 150
    )

    assert trust["top_power_share"] == pytest.approx(
        110 / 150
    )

    assert first["top_power_share"] > trust["top_power_share"]
    assert first["hhi"] > trust["hhi"]


def test_incoming_delegation_distribution():
    first = run_one_round("first_active")
    trust = run_one_round("trust")

    assert first["incoming_delegations"]["A"] == 3
    assert first["incoming_delegations"]["B"] == 0

    assert trust["incoming_delegations"]["A"] == 1
    assert trust["incoming_delegations"]["B"] == 2


def test_invalid_delegation_policy():
    with pytest.raises(ValueError):
        run_heterogeneous_abm(
            rounds=1,
            delegation_policy="unknown",
        )


def test_deterministic_results():
    for policy in ("first_active", "trust"):
        first = run_heterogeneous_abm(
            rounds=10,
            delegation_policy=policy,
        )

        second = run_heterogeneous_abm(
            rounds=10,
            delegation_policy=policy,
        )

        assert first == second
