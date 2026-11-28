
from src.contextual_payoff import (
    DAOState,
    ContextualPayoffParameters,
    calculate_contextual_payoffs,
)
from src.replicator import (
    ReplicatorConfig,
    replicator_step,
)


def run_replicator_simulation(
    rounds=30,
    initial_shares=None,
    state=None,
    payoff_params=None,
    learning_rate=0.1,
):
    """
    Mô phỏng Replicator Dynamics.

    DAOState được giữ cố định.
    Chưa có phản hồi từ mạng lưới ABM.
    """

    if rounds < 0:
        raise ValueError("Rounds must not be negative")

    if initial_shares is None:
        initial_shares = {
            "A": 0.3,
            "D": 0.4,
            "N": 0.3,
        }

    if state is None:
        state = DAOState(
            turnout=0.4,
            delegation_rate=0.3,
            concentration=0.5,
        )

    if payoff_params is None:
        payoff_params = ContextualPayoffParameters()

    shares = initial_shares.copy()
    config = ReplicatorConfig(
        learning_rate=learning_rate
    )

    history = []

    for round_number in range(rounds + 1):

        payoffs = calculate_contextual_payoffs(
            state,
            payoff_params,
        )

        history.append({
            "round": round_number,
            "share_A": shares["A"],
            "share_D": shares["D"],
            "share_N": shares["N"],
            "payoff_A": payoffs["A"],
            "payoff_D": payoffs["D"],
            "payoff_N": payoffs["N"],
        })

        if round_number < rounds:
            shares = replicator_step(
                shares,
                payoffs,
                config,
            )

    return history


if __name__ == "__main__":
    results = run_replicator_simulation(
        rounds=30,
    )

    print("=== REPLICATOR SIMULATION ===")

    for row in results:
        print(
            f"Round {row['round']:02d}",
            f"A={row['share_A']:.4f}",
            f"D={row['share_D']:.4f}",
            f"N={row['share_N']:.4f}",
        )

    print("REPLICATOR SIMULATION PASS")
