
from dataclasses import dataclass

from src.collusion import (
    CollusionParameters,
    calculate_collusion_payoffs,
)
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


@dataclass(frozen=True)
class CoupledConfig:
    rounds: int = 30
    learning_rate: float = 0.1

    # Sức mạnh biểu quyết của một liên minh
    # giả định, được cung cấp từ bên ngoài.
    coalition_share: float = 0.6

    # Ngưỡng quyền biểu quyết giả định
    coalition_threshold: float = 0.5

    # Mức ảnh hưởng của động cơ thông đồng
    # lên payoff của Delegate trong mô hình.
    collusion_weight: float = 0.1


def run_coupled_simulation(
    config=None,
    initial_shares=None,
    payoff_params=None,
    feedback_params=None,
    collusion_params=None,
):
    if config is None:
        config = CoupledConfig()

    if config.rounds < 0:
        raise ValueError("Rounds must not be negative")

    if not 0 <= config.coalition_share <= 1:
        raise ValueError("Invalid coalition share")

    if not 0 < config.coalition_threshold <= 1:
        raise ValueError("Invalid coalition threshold")

    if config.collusion_weight < 0:
        raise ValueError("Invalid collusion weight")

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

    if collusion_params is None:
        collusion_params = CollusionParameters()

    shares = initial_shares.copy()
    history = []

    replicator_config = ReplicatorConfig(
        learning_rate=config.learning_rate,
    )

    for round_number in range(config.rounds + 1):

        # 1. Trạng thái DAO tại vòng hiện tại
        state = calculate_population_state(
            shares,
            feedback_params,
        )

        # 2. Payoff cơ bản của A, D, N
        payoffs = calculate_contextual_payoffs(
            state,
            payoff_params,
        )

        # 3. Xác định động cơ thông đồng giả định
        collusion_result = calculate_collusion_payoffs(
            collusion_params
        )

        reaches_threshold = (
            config.coalition_share
            >= config.coalition_threshold
        )

        # Nếu chưa đạt ngưỡng, không ghi nhận
        # lợi thế thông đồng trong vòng này.
        collusion_advantage = (
            max(
                0.0,
                collusion_result["collude"]
                - collusion_result["honest"],
            )
            if reaches_threshold
            else 0.0
        )

        # 4. Giả định thực nghiệm:
        # Lợi thế thông đồng làm tăng payoff D.
        # Đây KHÔNG phải quan hệ đã được
        # kiểm chứng trên dữ liệu Yam DAO.
        payoffs["D"] += (
            config.collusion_weight
            * collusion_advantage
        )

        # 5. Lưu kết quả
        history.append({
            "round": round_number,
            "share_A": shares["A"],
            "share_D": shares["D"],
            "share_N": shares["N"],
            "turnout_proxy": state.turnout,
            "delegation_rate": state.delegation_rate,
            "payoff_A": payoffs["A"],
            "payoff_D": payoffs["D"],
            "payoff_N": payoffs["N"],
            "coalition_share": config.coalition_share,
            "reaches_threshold": reaches_threshold,
            "collusion_advantage": collusion_advantage,
        })

        # 6. Cập nhật cho vòng kế tiếp
        if round_number < config.rounds:
            shares = replicator_step(
                shares,
                payoffs,
                replicator_config,
            )

    return history


if __name__ == "__main__":
    results = run_coupled_simulation()

    print("=== COUPLED DAO SIMULATION ===")

    for row in results:
        print(
            f"Round {row['round']:02d}"
            f" | A={row['share_A']:.4f}"
            f" | D={row['share_D']:.4f}"
            f" | N={row['share_N']:.4f}"
            f" | Turnout={row['turnout_proxy']:.4f}"
            f" | CollusionAdv={row['collusion_advantage']:.4f}"
        )

    print("COUPLED SIMULATION PASS")
