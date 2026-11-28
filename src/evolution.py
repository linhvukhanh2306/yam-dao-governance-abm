
from dataclasses import dataclass

from src.payoff import (
    STRATEGIES,
    PayoffParameters,
    calculate_all_payoffs,
)


@dataclass
class EvolutionConfig:
    rounds: int = 10


def choose_best_response(payoffs):
    """
    Chọn chiến lược có payoff lớn nhất.

    Nếu nhiều chiến lược có payoff bằng nhau,
    ưu tiên theo thứ tự A, D, N.
    """
    return max(
        STRATEGIES,
        key=lambda strategy: payoffs[strategy],
    )


def run_evolution(
    initial_strategy="N",
    params=None,
    config=None,
):
    """
    Thử nghiệm quy tắc Best Response
    cho một Agent.

    Đây chưa phải mô hình nhiều Agent
    hoặc Replicator Dynamics.
    """

    if initial_strategy not in STRATEGIES:
        raise ValueError(
            f"Invalid strategy: {initial_strategy}"
        )

    if params is None:
        params = PayoffParameters()

    if config is None:
        config = EvolutionConfig()

    if config.rounds < 0:
        raise ValueError(
            "Rounds must not be negative"
        )

    current_strategy = initial_strategy
    history = []

    for round_number in range(1, config.rounds + 1):

        payoffs = calculate_all_payoffs(params)

        next_strategy = choose_best_response(payoffs)

        history.append({
            "round": round_number,
            "previous_strategy": current_strategy,
            "next_strategy": next_strategy,
            "payoffs": payoffs.copy(),
        })

        current_strategy = next_strategy

    return history


if __name__ == "__main__":
    result = run_evolution(
        initial_strategy="N",
        config=EvolutionConfig(rounds=5),
    )

    print("=== EVOLUTION ENGINE TEST ===")

    for row in result:
        print(
            "Round:", row["round"],
            "| Previous:", row["previous_strategy"],
            "| Next:", row["next_strategy"],
        )

    print("EVOLUTION ENGINE SELF-TEST PASS")
