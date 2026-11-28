
import pytest

from src.contextual_payoff import (
    DAOState,
    ContextualPayoffParameters,
    calculate_contextual_payoffs,
)


def test_default_contextual_payoffs():
    state = DAOState(
        turnout=0.4,
        delegation_rate=0.3,
        concentration=0.5,
    )

    params = ContextualPayoffParameters()

    result = calculate_contextual_payoffs(
        state, params
    )

    assert result["A"] == pytest.approx(6.8)
    assert result["D"] == pytest.approx(5.3)
    assert result["N"] == pytest.approx(1.75)


def test_turnout_changes_active_payoff():
    params = ContextualPayoffParameters()

    low = DAOState(0.2, 0.3, 0.5)
    high = DAOState(0.8, 0.3, 0.5)

    low_result = calculate_contextual_payoffs(
        low, params
    )
    high_result = calculate_contextual_payoffs(
        high, params
    )

    assert high_result["A"] > low_result["A"]
    assert high_result["D"] == low_result["D"]
    assert high_result["N"] == low_result["N"]


def test_delegation_changes_delegate_payoff():
    params = ContextualPayoffParameters()

    low = DAOState(0.4, 0.1, 0.5)
    high = DAOState(0.4, 0.9, 0.5)

    low_result = calculate_contextual_payoffs(
        low, params
    )
    high_result = calculate_contextual_payoffs(
        high, params
    )

    assert high_result["D"] > low_result["D"]


def test_concentration_changes_inactive_payoff():
    params = ContextualPayoffParameters()

    low = DAOState(0.4, 0.3, 0.1)
    high = DAOState(0.4, 0.3, 0.9)

    low_result = calculate_contextual_payoffs(
        low, params
    )
    high_result = calculate_contextual_payoffs(
        high, params
    )

    assert high_result["N"] > low_result["N"]


@pytest.mark.parametrize(
    "state",
    [
        DAOState(-0.1, 0.3, 0.5),
        DAOState(1.1, 0.3, 0.5),
        DAOState(0.4, -0.1, 0.5),
        DAOState(0.4, 1.1, 0.5),
        DAOState(0.4, 0.3, -0.1),
        DAOState(0.4, 0.3, 1.1),
    ],
)
def test_invalid_state_values(state):
    params = ContextualPayoffParameters()

    with pytest.raises(ValueError):
        calculate_contextual_payoffs(state, params)


def test_boundary_values():
    params = ContextualPayoffParameters()

    state = DAOState(
        turnout=0,
        delegation_rate=1,
        concentration=0,
    )

    result = calculate_contextual_payoffs(
        state, params
    )

    assert result["A"] == 6.0
    assert result["D"] == 6.0
    assert result["N"] == 1.0
