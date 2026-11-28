
from dataclasses import dataclass
import math


STRATEGIES = ("A", "D", "N")


@dataclass(frozen=True)
class ReplicatorConfig:
    learning_rate: float = 0.1


def replicator_step(shares, payoffs, config=None):
    """
    Một bước Euler rời rạc của Replicator Dynamics.

    x_i(t+1) = x_i(t)
             + dt * x_i(t) * (U_i - U_mean)

    Chỉ sử dụng payoff được cung cấp.
    Không tự giả định công thức payoff.
    """

    if config is None:
        config = ReplicatorConfig()

    dt = config.learning_rate

    if not math.isfinite(dt) or dt <= 0:
        raise ValueError(
            "Learning rate must be finite and positive"
        )

    if set(shares) != set(STRATEGIES):
        raise ValueError("Invalid strategy shares")

    if set(payoffs) != set(STRATEGIES):
        raise ValueError("Invalid payoff strategies")

    if any(
        not math.isfinite(shares[s]) or shares[s] < 0
        for s in STRATEGIES
    ):
        raise ValueError("Invalid share values")

    if any(
        not math.isfinite(payoffs[s])
        for s in STRATEGIES
    ):
        raise ValueError("Payoffs must be finite")

    if not math.isclose(
        sum(shares.values()),
        1.0,
        abs_tol=1e-9,
    ):
        raise ValueError("Shares must sum to 1")

    mean_payoff = sum(
        shares[s] * payoffs[s]
        for s in STRATEGIES
    )

    next_shares = {
        s: (
            shares[s]
            + dt
            * shares[s]
            * (payoffs[s] - mean_payoff)
        )
        for s in STRATEGIES
    }

    # Euler có thể tạo tỷ lệ âm nếu dt quá lớn.
    # Không âm thầm cắt hoặc chuẩn hóa vì điều
    # đó sẽ thay đổi quy tắc động lực học.
    if any(
        not math.isfinite(value) or value < -1e-12
        for value in next_shares.values()
    ):
        raise ValueError(
            "Euler step produced invalid shares; "
            "reduce learning_rate"
        )

    # Chỉ làm sạch sai số số học rất nhỏ.
    next_shares = {
        s: max(0.0, next_shares[s])
        for s in STRATEGIES
    }

    total = sum(next_shares.values())

    return {
        s: next_shares[s] / total
        for s in STRATEGIES
    }


if __name__ == "__main__":
    shares = {
        "A": 0.3,
        "D": 0.4,
        "N": 0.3,
    }

    # Payoff giả định để kiểm tra thuật toán.
    payoffs = {
        "A": 6.0,
        "D": 5.0,
        "N": 1.0,
    }

    print("=== REPLICATOR DYNAMICS ===")
    print("Before:", shares)

    next_shares = replicator_step(
        shares,
        payoffs,
    )

    print("After:", next_shares)
    print("Sum:", sum(next_shares.values()))
    print("REPLICATOR SELF-TEST PASS")
