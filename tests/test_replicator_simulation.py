
import pytest

from src.contextual_payoff import (
    DAOState,
    ContextualPayoffParameters,
)
from src.replicator_simulation import (
    run_replicator_simulation,
)


def test_correct_number_of_rounds():
    result = run_replicator_simulation(rounds=30)

    # Bao gồm trạng thái ban đầu ở vòng 0.
    assert len(result) == 31
    assert result[0]["round"] == 0
    assert result[-1]["round"] == 30


def test_initial_shares():
    result = run_replicator_simulation(rounds=1)

    assert result[0]["share_A"] == pytest.approx(0.3)
    assert result[0]["share_D"] == pytest.approx(0.4)
    assert result[0]["share_N"] == pytest.approx(0.3)


def test_shares_sum_to_one():
    result = run_replicator_simulation(rounds=30)

    for row in result:
        total = (
            row["share_A"]
            + row["share_D"]
            + row["share_N"]
        )

        assert total == pytest.approx(1.0)


def test_shares_remain_valid():
    result = run_replicator_simulation(rounds=30)

    for row in result:
        for key in ("share_A", "share_D", "share_N"):
            assert 0 <= row[key] <= 1


def test_active_increases_with_default_payoffs():
    result = run_replicator_simulation(rounds=10)

    assert result[-1]["share_A"] > result[0]["share_A"]


def test_equal_payoffs_keep_shares_constant():
    params = ContextualPayoffParameters(
        active_base=2.0,
        delegate_base=2.0,
        inactive_base=2.0,
        turnout_weight=0.0,
        delegation_weight=0.0,
        concentration_weight=0.0,
    )

    result = run_replicator_simulation(
        rounds=10,
        payoff_params=params,
    )

    for row in result:
        assert row["share_A"] == pytest.approx(0.3)
        assert row["share_D"] == pytest.approx(0.4)
        assert row["share_N"] == pytest.approx(0.3)


def test_zero_rounds():
    result = run_replicator_simulation(rounds=0)

    assert len(result) == 1
    assert result[0]["round"] == 0


def test_negative_rounds():
    with pytest.raises(ValueError):
        run_replicator_simulation(rounds=-1)


def test_invalid_initial_shares():
    with pytest.raises(ValueError):
        run_replicator_simulation(
            rounds=1,
            initial_shares={
                "A": 0.5,
                "D": 0.5,
                "N": 0.5,
            },
        )


def test_custom_initial_shares():
    result = run_replicator_simulation(
        rounds=1,
        initial_shares={
            "A": 0.5,
            "D": 0.3,
            "N": 0.2,
        },
    )

    assert result[0]["share_A"] == pytest.approx(0.5)
    assert result[0]["share_D"] == pytest.approx(0.3)
    assert result[0]["share_N"] == pytest.approx(0.2)
