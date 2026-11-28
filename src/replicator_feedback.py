
from src.contextual_payoff import (
    ContextualPayoffParameters,
    calculate_contextual_payoffs,
)
from src.population_feedback import (
    FeedbackParameters,
    calculate_population_state,
)
from src.replicator import (
    ReplicatorConfig,
    replicator_step,
)


def run_replicator_feedback(
    rounds=30,
    initial_shares=None,
    payoff_params=None,
    feedback_params=None,
    learning_rate=0.1,
):
    """
    Replicator Dynamics với phản hồi trạng thái DAO.

    shares(t) -> state(t) -> payoff(t) -> shares(t+1)

    Lưu ý:
    - Đây là mô hình quần thể.
    - Payoff vẫn là công thức minh họa.
    - Concentration hiện là tham số ngoại sinh.
    """

    if not isinstance(rounds, int) or rounds < 0:
        raise ValueError(
            "Rounds must be a non-negative integer"
        )

    if initial_shares is None:
        initial_shares = {
            "A": 0.3,
            "D": 0.4,
            "N": 0.3,
        }

    if payoff_params is None:
        payoff_params = ContextualPayoffParameters()

    if feedback_params is None:
        feedback_params = FeedbackParameters()

    shares = initial_shares.copy()

    config = ReplicatorConfig(
        learning_rate=learning_rate,
    )

    history = []

    for round_number in range(rounds + 1):

        # 1. Đo trạng thái DAO từ tỷ lệ hiện tại
        state = calculate_population_state(
            shares,
            feedback_params,
        )

        # 2. Tính payoff tại trạng thái hiện tại
        payoffs = calculate_contextual_payoffs(
            state,
            payoff_params,
        )

        # 3. Lưu kết quả vòng hiện tại
        history.append({
            "round": round_number,
            "share_A": shares["A"],
            "share_D": shares["D"],
            "share_N": shares["N"],
            "turnout_proxy": state.turnout,
            "delegation_rate": state.delegation_rate,
            "concentration": state.concentration,
            "payoff_A": payoffs["A"],
            "payoff_D": payoffs["D"],
            "payoff_N": payoffs["N"],
        })

        # 4. Cập nhật chiến lược cho vòng kế tiếp
        if round_number < rounds:
            shares = replicator_step(
                shares,
                payoffs,
                config,
            )

    return history


if __name__ == "__main__":
    results = run_replicator_feedback(
        rounds=30,
    )

    print("=== REPLICATOR FEEDBACK RESULTS ===")

    for row in results:
        print(
            f"Round {row['round']:02d}"
            f" | A={row['share_A']:.4f}"
            f" | D={row['share_D']:.4f}"
            f" | N={row['share_N']:.4f}"
            f" | Turnout={row['turnout_proxy']:.4f}"
        )

    print("REPLICATOR FEEDBACK PASS")
