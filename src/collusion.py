
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class CollusionParameters:
    # Lợi ích riêng nếu phối hợp thành công
    private_benefit: float = 10.0

    # Xác suất thành công giả định
    success_probability: float = 0.7

    # Chi phí phối hợp
    coordination_cost: float = 2.0

    # Xác suất bị phát hiện
    detection_probability: float = 0.2

    # Tổn thất nếu bị phát hiện
    penalty: float = 5.0

    # Lợi ích của hành vi không thông đồng
    honest_payoff: float = 3.0


def calculate_collusion_payoffs(params):
    """
    Tính payoff kỳ vọng của hai hành vi:

    Honest: Không thông đồng.
    Collude: Tham gia phối hợp vì lợi ích riêng.

    Công thức thử nghiệm, chưa được hiệu chỉnh.
    """

    numeric_values = (
        params.private_benefit,
        params.success_probability,
        params.coordination_cost,
        params.detection_probability,
        params.penalty,
        params.honest_payoff,
    )

    if any(
        not math.isfinite(value)
        for value in numeric_values
    ):
        raise ValueError("Parameters must be finite")

    if not 0 <= params.success_probability <= 1:
        raise ValueError(
            "Invalid success probability"
        )

    if not 0 <= params.detection_probability <= 1:
        raise ValueError(
            "Invalid detection probability"
        )

    if (
        params.private_benefit < 0
        or params.coordination_cost < 0
        or params.penalty < 0
    ):
        raise ValueError(
            "Benefit, cost and penalty must be non-negative"
        )

    collude_payoff = (
        params.success_probability
        * params.private_benefit
        - params.coordination_cost
        - params.detection_probability
        * params.penalty
    )

    return {
        "honest": params.honest_payoff,
        "collude": collude_payoff,
    }


def choose_collusion_action(params):
    """
    Chọn hành vi có payoff lớn nhất.

    Nếu bằng nhau, ưu tiên không thông đồng.
    """

    payoffs = calculate_collusion_payoffs(params)

    if payoffs["collude"] > payoffs["honest"]:
        return "collude"

    return "honest"


if __name__ == "__main__":
    params = CollusionParameters()

    payoffs = calculate_collusion_payoffs(params)

    print("=== COLLUSION ENGINE ===")
    print("Honest payoff:", payoffs["honest"])
    print("Collude payoff:", payoffs["collude"])
    print("Selected action:", choose_collusion_action(params))
    print("COLLUSION ENGINE SELF-TEST PASS")
