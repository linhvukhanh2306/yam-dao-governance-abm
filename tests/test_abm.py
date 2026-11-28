
import pytest

from src.abm import ABMConfig, run_abm


def test_abm_runs_all_rounds():
    result = run_abm(ABMConfig(rounds=10, seed=42))

    assert len(result) == 10
    assert result[0]["round"] == 1
    assert result[-1]["round"] == 10


def test_abm_preserves_voting_power():
    result = run_abm(ABMConfig(rounds=10, seed=42))

    for row in result:
        assert row["allocated_power"] == pytest.approx(150)


def test_votes_cast_within_limits():
    result = run_abm(ABMConfig(rounds=10, seed=42))

    for row in result:
        assert 0 <= row["votes_cast"] <= row["allocated_power"]
        assert 0 <= row["turnout"] <= 1


def test_strategy_counts_sum_to_agent_count():
    result = run_abm(ABMConfig(rounds=10, seed=42))

    for row in result:
        assert (
            row["active"]
            + row["delegate"]
            + row["inactive"]
        ) == 5


def test_seed_reproducibility():
    config = ABMConfig(rounds=10, seed=42)

    first = run_abm(config)
    second = run_abm(config)

    assert first == second


def test_unsupported_mode():
    with pytest.raises(ValueError):
        run_abm(
            ABMConfig(
                rounds=5,
                delegation_mode="transitive",
            )
        )
