
import pytest

from src.replicator import (
    ReplicatorConfig,
    replicator_step,
)


def test_replicator_expected_values():
    shares = {"A": 0.3, "D": 0.4, "N": 0.3}
    payoffs = {"A": 6.0, "D": 5.0, "N": 1.0}

    result = replicator_step(shares, payoffs)

    assert result["A"] == pytest.approx(0.357)
    assert result["D"] == pytest.approx(0.436)
    assert result["N"] == pytest.approx(0.207)


def test_shares_sum_to_one():
    shares = {"A": 0.3, "D": 0.4, "N": 0.3}
    payoffs = {"A": 6.0, "D": 5.0, "N": 1.0}

    result = replicator_step(shares, payoffs)

    assert sum(result.values()) == pytest.approx(1.0)


def test_equal_payoffs_do_not_change_shares():
    shares = {"A": 0.2, "D": 0.5, "N": 0.3}
    payoffs = {"A": 4.0, "D": 4.0, "N": 4.0}

    result = replicator_step(shares, payoffs)

    for strategy in shares:
        assert result[strategy] == pytest.approx(
            shares[strategy]
        )


def test_zero_share_remains_zero():
    shares = {"A": 0.0, "D": 0.6, "N": 0.4}
    payoffs = {"A": 10.0, "D": 5.0, "N": 1.0}

    result = replicator_step(shares, payoffs)

    assert result["A"] == 0.0


def test_higher_payoff_strategy_grows():
    shares = {"A": 0.3, "D": 0.4, "N": 0.3}
    payoffs = {"A": 6.0, "D": 5.0, "N": 1.0}

    result = replicator_step(shares, payoffs)

    assert result["A"] > shares["A"]
    assert result["D"] > shares["D"]
    assert result["N"] < shares["N"]


def test_invalid_shares_sum():
    shares = {"A": 0.3, "D": 0.3, "N": 0.3}
    payoffs = {"A": 6.0, "D": 5.0, "N": 1.0}

    with pytest.raises(ValueError):
        replicator_step(shares, payoffs)


def test_negative_share():
    shares = {"A": -0.1, "D": 0.7, "N": 0.4}
    payoffs = {"A": 6.0, "D": 5.0, "N": 1.0}

    with pytest.raises(ValueError):
        replicator_step(shares, payoffs)


def test_invalid_learning_rate():
    shares = {"A": 0.3, "D": 0.4, "N": 0.3}
    payoffs = {"A": 6.0, "D": 5.0, "N": 1.0}

    with pytest.raises(ValueError):
        replicator_step(
            shares,
            payoffs,
            ReplicatorConfig(learning_rate=0),
        )


def test_large_step_rejected():
    shares = {"A": 0.3, "D": 0.4, "N": 0.3}
    payoffs = {"A": 6.0, "D": 5.0, "N": 1.0}

    with pytest.raises(ValueError):
        replicator_step(
            shares,
            payoffs,
            ReplicatorConfig(learning_rate=1.0),
        )
