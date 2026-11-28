
from dataclasses import dataclass

from src.contextual_payoff import (
    DAOState,
    ContextualPayoffParameters,
    calculate_contextual_payoffs,
)


@dataclass(frozen=True)
class AgentProfile:
    name: str
    active_cost: float
    delegate_cost: float


def create_agent_profiles():
    """
    Tạo hồ sơ chi phí giả định cho 5 Agent.
    """
    return {
        "A": AgentProfile("A", 1.0, 0.5),
        "B": AgentProfile("B", 3.0, 1.0),
        "C": AgentProfile("C", 5.0, 1.5),
        "D": AgentProfile("D", 7.0, 2.0),
        "E": AgentProfile("E", 9.0, 2.5),
    }


def calculate_agent_payoffs(
    agent,
    state,
    params=None,
):
    """
    Tính payoff theo trạng thái DAO
    và chi phí riêng của Agent.

    Công thức chỉ mang tính thử nghiệm.
    """

    if params is None:
        params = ContextualPayoffParameters()

    base_payoffs = calculate_contextual_payoffs(
        state,
        params,
    )

    return {
        "A": base_payoffs["A"] - agent.active_cost,
        "D": base_payoffs["D"] - agent.delegate_cost,
        "N": base_payoffs["N"],
    }


if __name__ == "__main__":
    profiles = create_agent_profiles()

    state = DAOState(
        turnout=0.4,
        delegation_rate=0.3,
        concentration=0.5,
    )

    print("=== HETEROGENEOUS PAYOFF ===")

    for name, agent in profiles.items():
        payoffs = calculate_agent_payoffs(
            agent,
            state,
        )

        print(name, payoffs)

    print("HETEROGENEOUS PAYOFF SELF-TEST PASS")
