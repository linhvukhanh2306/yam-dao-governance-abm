
from dataclasses import dataclass
import math

from src.contextual_payoff import DAOState


@dataclass(frozen=True)
class FeedbackParameters:
    # Xác suất giả định quyền ủy quyền được sử dụng
    delegate_participation: float = 0.8

    # HHI ngoại sinh dùng để kiểm thử.
    # Chưa tính từ mạng lưới on-chain.
    concentration: float = 0.5


def calculate_population_state(shares, params=None):
    """
    Chuyển tỷ lệ chiến lược thành trạng thái DAO.

    Đây là mô hình phản hồi đơn giản,
    chưa phải phép đo thực nghiệm.

    Giả định:
    - Active sử dụng toàn bộ quyền biểu quyết.
    - Delegate có tỷ lệ thực hiện biểu quyết q.
    - Inactive không bỏ phiếu.
    - Mỗi Agent có trọng số biểu quyết như nhau.
    """

    if params is None:
        params = FeedbackParameters()

    if set(shares) != {"A", "D", "N"}:
        raise ValueError("Invalid strategy shares")

    if any(
        not math.isfinite(value) or value < 0
        for value in shares.values()
    ):
        raise ValueError("Invalid share values")

    if not math.isclose(
        sum(shares.values()),
        1.0,
        abs_tol=1e-9,
    ):
        raise ValueError("Shares must sum to 1")

    if not (
        0 <= params.delegate_participation <= 1
        and math.isfinite(params.delegate_participation)
    ):
        raise ValueError(
            "Invalid delegate participation"
        )

    if not (
        0 <= params.concentration <= 1
        and math.isfinite(params.concentration)
    ):
        raise ValueError("Invalid concentration")

    turnout = (
        shares["A"]
        + params.delegate_participation * shares["D"]
    )

    return DAOState(
        turnout=turnout,
        delegation_rate=shares["D"],
        concentration=params.concentration,
    )


if __name__ == "__main__":
    shares = {
        "A": 0.3,
        "D": 0.4,
        "N": 0.3,
    }

    state = calculate_population_state(shares)

    print("=== POPULATION FEEDBACK ===")
    print("Strategy shares:", shares)
    print("Turnout proxy:", state.turnout)
    print("Delegation rate:", state.delegation_rate)
    print("Concentration:", state.concentration)
    print("POPULATION FEEDBACK SELF-TEST PASS")
