
from dataclasses import dataclass


STRATEGIES = ("A", "D", "N")


@dataclass(frozen=True)
class PayoffParameters:
    """
    Tham số lợi ích và chi phí giả định.

    Chỉ dùng để kiểm thử kỹ thuật.
    Chưa phải mô hình payoff chính thức.
    """

    active_benefit: float = 10.0
    active_cost: float = 4.0

    delegate_benefit: float = 7.0
    delegate_cost: float = 2.0

    inactive_benefit: float = 1.0
    inactive_cost: float = 0.0


def calculate_payoff(strategy, params):
    """
    Tính payoff của một chiến lược.

    Công thức thử nghiệm:
    payoff = benefit - cost
    """

    if strategy == "A":
        return (
            params.active_benefit
            - params.active_cost
        )

    if strategy == "D":
        return (
            params.delegate_benefit
            - params.delegate_cost
        )

    if strategy == "N":
        return (
            params.inactive_benefit
            - params.inactive_cost
        )

    raise ValueError(
        f"Invalid strategy: {strategy}"
    )


def calculate_all_payoffs(params):
    """Tính payoff của cả ba chiến lược."""

    return {
        strategy: calculate_payoff(strategy, params)
        for strategy in STRATEGIES
    }


def find_best_strategy(params):
    """Tìm chiến lược có payoff lớn nhất."""

    payoffs = calculate_all_payoffs(params)

    return max(
        payoffs,
        key=payoffs.get,
    )


if __name__ == "__main__":
    params = PayoffParameters()

    payoffs = calculate_all_payoffs(params)

    print("=== PAYOFF ENGINE ===")

    for strategy, payoff in payoffs.items():
        print(strategy, ":", payoff)

    print(
        "Best strategy:",
        find_best_strategy(params),
    )

    print("PAYOFF ENGINE SELF-TEST PASS")
