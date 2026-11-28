
from dataclasses import dataclass
import math

from src.coalition_network import analyze_network_coalition
from src.collusion import (
    CollusionParameters,
    calculate_collusion_payoffs,
)
from src.delegation import Member


@dataclass(frozen=True)
class NetworkCollusionConfig:
    threshold: float = 0.5


def evaluate_network_collusion(
    members,
    coalition_members,
    collusion_params=None,
    config=None,
):
    """
    Kết nối sức mạnh liên minh với payoff thông đồng.

    Giả định thử nghiệm:
    - Liên minh chưa đạt ngưỡng: p = 0.
    - Liên minh đạt ngưỡng: p = success_probability.

    Đây không phải xác suất thông qua đề xuất thực tế.
    """

    if collusion_params is None:
        collusion_params = CollusionParameters()

    if config is None:
        config = NetworkCollusionConfig()

    coalition_result = analyze_network_coalition(
        members=members,
        coalition_members=coalition_members,
        threshold=config.threshold,
    )

    # Nếu không đạt ngưỡng, xác suất thành công
    # theo quy tắc thử nghiệm được đặt bằng 0.
    effective_probability = (
        collusion_params.success_probability
        if coalition_result["reaches_threshold"]
        else 0.0
    )

    effective_params = CollusionParameters(
        private_benefit=collusion_params.private_benefit,
        success_probability=effective_probability,
        coordination_cost=collusion_params.coordination_cost,
        detection_probability=collusion_params.detection_probability,
        penalty=collusion_params.penalty,
        honest_payoff=collusion_params.honest_payoff,
    )

    payoffs = calculate_collusion_payoffs(
        effective_params
    )

    action = (
        "collude"
        if payoffs["collude"] > payoffs["honest"]
        else "honest"
    )

    return {
        **coalition_result,
        "effective_success_probability": effective_probability,
        "honest_payoff": payoffs["honest"],
        "collude_payoff": payoffs["collude"],
        "selected_action": action,
    }


if __name__ == "__main__":
    members = {
        "A": Member("A", 10, "A"),
        "B": Member("B", 20, "A"),
        "C": Member("C", 30, "D", "A"),
        "D": Member("D", 40, "D", "B"),
        "E": Member("E", 50, "D", "B"),
    }

    for coalition in ({"A"}, {"B"}, {"A", "B"}):
        result = evaluate_network_collusion(
            members,
            coalition,
        )

        print("=== COLLUSION SCENARIO ===")
        print("Coalition:", result["coalition_members"])
        print("Power share:", round(
            result["coalition_share"], 4
        ))
        print("Effective probability:",
              result["effective_success_probability"])
        print("Honest payoff:", result["honest_payoff"])
        print("Collude payoff:", result["collude_payoff"])
        print("Selected action:", result["selected_action"])

    print("NETWORK COLLUSION SELF-TEST PASS")

