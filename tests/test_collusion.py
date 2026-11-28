
import pytest

from src.collusion import (
    CollusionParameters,
    calculate_collusion_payoffs,
    choose_collusion_action,
)


def test_default_payoffs():
    params = CollusionParameters()

    result = calculate_collusion_payoffs(params)

    assert result["honest"] == pytest.approx(3.0)
    assert result["collude"] == pytest.approx(4.0)


def test_default_action():
    params = CollusionParameters()

    assert choose_collusion_action(params) == "collude"


def test_high_penalty_prevents_collusion():
    params = CollusionParameters(
        penalty=30.0
    )

    result = calculate_collusion_payoffs(params)

    assert result["collude"] < result["honest"]
    assert choose_collusion_action(params) == "honest"


def test_higher_success_probability_increases_payoff():
    low = CollusionParameters(
        success_probability=0.2
    )
    high = CollusionParameters(
        success_probability=0.9
    )

    low_result = calculate_collusion_payoffs(low)
    high_result = calculate_collusion_payoffs(high)

    assert (
        high_result["collude"]
        > low_result["collude"]
    )


def test_higher_coordination_cost_reduces_payoff():
    low = CollusionParameters(
        coordination_cost=1.0
    )
    high = CollusionParameters(
        coordination_cost=5.0
    )

    assert (
        calculate_collusion_payoffs(low)["collude"]
        > calculate_collusion_payoffs(high)["collude"]
    )


def test_equal_payoffs_choose_honest():
    params = CollusionParameters(
        private_benefit=6.0,
        success_probability=1.0,
        coordination_cost=2.0,
        detection_probability=0.2,
        penalty=5.0,
        honest_payoff=3.0,
    )

    assert calculate_collusion_payoffs(
        params
    )["collude"] == pytest.approx(3.0)

    assert choose_collusion_action(params) == "honest"


@pytest.mark.parametrize(
    "probability",
    [-0.1, 1.1],
)
def test_invalid_success_probability(probability):
    params = CollusionParameters(
        success_probability=probability
    )

    with pytest.raises(ValueError):
        calculate_collusion_payoffs(params)


@pytest.mark.parametrize(
    "probability",
    [-0.1, 1.1],
)
def test_invalid_detection_probability(probability):
    params = CollusionParameters(
        detection_probability=probability
    )

    with pytest.raises(ValueError):
        calculate_collusion_payoffs(params)


def test_negative_coordination_cost():
    params = CollusionParameters(
        coordination_cost=-1.0
    )

    with pytest.raises(ValueError):
        calculate_collusion_payoffs(params)


def test_negative_penalty():
    params = CollusionParameters(
        penalty=-5.0
    )

    with pytest.raises(ValueError):
        calculate_collusion_payoffs(params)


def test_zero_success_probability():
    params = CollusionParameters(
        success_probability=0.0
    )

    result = calculate_collusion_payoffs(params)

    assert result["collude"] == pytest.approx(-3.0)
