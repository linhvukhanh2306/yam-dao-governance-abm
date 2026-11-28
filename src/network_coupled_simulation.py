
from src.coalition_network import analyze_network_coalition
from src.collusion import (
    CollusionParameters,
    calculate_collusion_payoffs,
)
from src.contextual_payoff import (
    ContextualPayoffParameters,
    calculate_contextual_payoffs,
)
from src.delegation import Member
from src.population_feedback import (
    FeedbackParameters,
    calculate_population_state,
)
from src.replicator import (
    ReplicatorConfig,
    replicator_step,
)


def create_network():
    """Mạng lưới 5 Agent giả định."""
    return {
        "A": Member("A", 10, "A"),
        "B": Member("B", 20, "A"),
        "C": Member("C", 30, "D", "A"),
        "D": Member("D", 40, "D", "B"),
        "E": Member("E", 50, "D", "B"),
    }


def run_network_coupled_simulation(
    rounds=30,
    coalition_members=None,
    coalition_threshold=0.5,
    collusion_weight=0.1,
):
    """
    Mô phỏng quần thể có bổ sung lợi thế
    thông đồng từ mạng lưới ủy quyền.

    Lưu ý:
    - Mạng lưới được giữ cố định.
    - Tỷ lệ quần thể A/D/N thay đổi qua vòng.
    - Đây là mô hình lai thử nghiệm.
    """

    if not isinstance(rounds, int) or rounds < 0:
        raise ValueError("Invalid rounds")

    if coalition_members is None:
        coalition_members = {"A", "B"}

    members = create_network()

    coalition = analyze_network_coalition(
        members,
        coalition_members,
        threshold=coalition_threshold,
    )

    collusion_params = CollusionParameters()
    collusion_payoffs = calculate_collusion_payoffs(
        collusion_params
    )

    advantage = (
        max(
            0.0,
            collusion_payoffs["collude"]
            - collusion_payoffs["honest"],
        )
        if (
            coalition["reaches_threshold"]
            and len(set(coalition_members)) >= 2
        )
        else 0.0
    )

    payoff_params = ContextualPayoffParameters()
    feedback_params = FeedbackParameters()
    replicator_config = ReplicatorConfig(
        learning_rate=0.1
    )

    shares = {
        "A": 0.3,
        "D": 0.4,
        "N": 0.3,
    }

    history = []

    for round_number in range(rounds + 1):
        state = calculate_population_state(
            shares,
            feedback_params,
        )

        payoffs = calculate_contextual_payoffs(
            state,
            payoff_params,
        )

        # Liên kết payoff theo giả định thử nghiệm.
        payoffs["D"] += collusion_weight * advantage

        history.append({
            "round": round_number,
            "share_A": shares["A"],
            "share_D": shares["D"],
            "share_N": shares["N"],
            "turnout_proxy": state.turnout,
            "coalition_share": coalition["coalition_share"],
            "coalition_power": coalition["coalition_power"],
            "collusion_advantage": advantage,
            "payoff_A": payoffs["A"],
            "payoff_D": payoffs["D"],
            "payoff_N": payoffs["N"],
        })

        if round_number < rounds:
            shares = replicator_step(
                shares,
                payoffs,
                replicator_config,
            )

    return history


if __name__ == "__main__":
    results = run_network_coupled_simulation(
        rounds=30,
        coalition_members={"A", "B"},
    )

    print("=== NETWORK COUPLED SIMULATION ===")

    for row in results:
        print(
            f"Round {row['round']:02d}"
            f" | A={row['share_A']:.4f}"
            f" | D={row['share_D']:.4f}"
            f" | N={row['share_N']:.4f}"
            f" | CoalitionShare={row['coalition_share']:.4f}"
            f" | CollusionAdv={row['collusion_advantage']:.4f}"
        )

    print("NETWORK COUPLED SIMULATION PASS")
