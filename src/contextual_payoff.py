
from dataclasses import dataclass

from src.payoff import STRATEGIES


@dataclass(frozen=True)
class DAOState:
    turnout: float
    delegation_rate: float
    concentration: float


@dataclass(frozen=True)
class ContextualPayoffParameters:
    active_base: float = 6.0
    delegate_base: float = 5.0
    inactive_base: float = 1.0

    turnout_weight: float = 2.0
    delegation_weight: float = 1.0
    concentration_weight: float = 1.5


def calculate_contextual_payoffs(state, params):
    """
    Công thức minh họa để kiểm tra tính toán.

    Chưa phải payoff chính thức của nghiên cứu.
    """

    for name in (
        "turnout",
        "delegation_rate",
        "concentration",
    ):
        value = getattr(state, name)

        if not 0 <= value <= 1:
            raise ValueError(
                f"{name} must be between 0 and 1"
            )

    payoffs = {
        "A": (
            params.active_base
            + params.turnout_weight * state.turnout
        ),
        "D": (
            params.delegate_base
            + params.delegation_weight * state.delegation_rate
        ),
        "N": (
            params.inactive_base
            + params.concentration_weight * state.concentration
        ),
    }

    assert set(payoffs) == set(STRATEGIES)

    return payoffs


if __name__ == "__main__":
    params = ContextualPayoffParameters()

    state = DAOState(
        turnout=0.4,
        delegation_rate=0.3,
        concentration=0.5,
    )

    payoffs = calculate_contextual_payoffs(
        state,
        params,
    )

    print("=== CONTEXTUAL PAYOFF ENGINE ===")

    for strategy, value in payoffs.items():
        print(strategy, ":", round(value, 4))

    print("CONTEXTUAL PAYOFF SELF-TEST PASS")
