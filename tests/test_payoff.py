
import pytest

from src.payoff import (
    PayoffParameters,
    calculate_payoff,
    calculate_all_payoffs,
    find_best_strategy,
)


def test_active_payoff():
    params = PayoffParameters()

    assert calculate_payoff("A", params) == 6.0


def test_delegate_payoff():
    params = PayoffParameters()

    assert calculate_payoff("D", params) == 5.0


def test_inactive_payoff():
    params = PayoffParameters()

    assert calculate_payoff("N", params) == 1.0


def test_all_payoffs():
    params = PayoffParameters()

    result = calculate_all_payoffs(params)

    assert result == {
        "A": 6.0,
        "D": 5.0,
        "N": 1.0,
    }


def test_best_strategy():
    params = PayoffParameters()

    assert find_best_strategy(params) == "A"


def test_custom_parameters():
    params = PayoffParameters(
        active_benefit=5,
        active_cost=4,
        delegate_benefit=10,
        delegate_cost=2,
        inactive_benefit=1,
        inactive_cost=0,
    )

    assert calculate_payoff("A", params) == 1
    assert calculate_payoff("D", params) == 8
    assert calculate_payoff("N", params) == 1

    assert find_best_strategy(params) == "D"


def test_invalid_strategy():
    params = PayoffParameters()

    with pytest.raises(ValueError):
        calculate_payoff("X", params)


def test_negative_payoff():
    params = PayoffParameters(
        active_benefit=2,
        active_cost=5,
    )

    assert calculate_payoff("A", params) == -3
