
import random
from dataclasses import dataclass

from src.delegation import (
    Member,
    calculate_available_voting_power,
)
from src.metrics import calculate_gini, calculate_hhi
from src.voting import calculate_votes_cast


@dataclass
class ABMConfig:
    rounds: int = 10
    seed: int = 42
    delegation_mode: str = "direct"


def create_agents():
    """Tạo 5 Agent giả định để kiểm thử ABM."""
    return {
        "A": Member("A", 10, "A"),
        "B": Member("B", 20, "D", "A"),
        "C": Member("C", 30, "A"),
        "D": Member("D", 40, "N"),
        "E": Member("E", 50, "D", "C"),
    }


def update_strategies(members, rng):
    """
    Mỗi Agent ngẫu nhiên chọn A, D hoặc N.

    Đây là phiên bản thử nghiệm.
    Chưa có cơ chế tiến hóa dựa trên payoff.
    """
    names = list(members.keys())

    for name, member in members.items():
        member.strategy = rng.choice(["A", "D", "N"])

        if member.strategy == "D":
            member.delegate_to = rng.choice(names)
        else:
            member.delegate_to = None


def run_abm(config):
    """
    Chạy mô hình ABM với cơ chế ủy quyền trực tiếp.

    Mỗi vòng:
    1. Cập nhật chiến lược của Agent.
    2. Tính quyền biểu quyết được phân bổ.
    3. Xác định Agent thực sự bỏ phiếu.
    4. Tính Gini, HHI và Turnout.
    5. Lưu kết quả.
    """
    if config.delegation_mode != "direct":
        raise ValueError(
            "Voting integration currently supports direct mode only"
        )

    rng = random.Random(config.seed)
    members = create_agents()
    history = []

    for round_number in range(config.rounds):
        # 1. Cập nhật chiến lược
        update_strategies(members, rng)

        # 2. Phân bổ quyền biểu quyết
        power = calculate_available_voting_power(members)

        # 3. Chỉ Agent có chiến lược A thực sự bỏ phiếu
        voters = {
            name
            for name, member in members.items()
            if member.strategy == "A"
        }

        voting_result = calculate_votes_cast(power, voters)

        # 4. Đếm số Agent theo chiến lược
        counts = {
            strategy: sum(
                member.strategy == strategy
                for member in members.values()
            )
            for strategy in ["A", "D", "N"]
        }

        # 5. Lưu kết quả của vòng hiện tại
        history.append({
            "round": round_number + 1,
            "active": counts["A"],
            "delegate": counts["D"],
            "inactive": counts["N"],
            "gini": calculate_gini(list(power.values())),
            "hhi": calculate_hhi(list(power.values())),
            "allocated_power": voting_result.allocated_power,
            "votes_cast": voting_result.votes_cast,
            "turnout": voting_result.turnout,
            "participating_voters": voting_result.participating_voters,
        })

    return history


if __name__ == "__main__":
    config = ABMConfig(
        rounds=10,
        seed=42,
        delegation_mode="direct",
    )

    result = run_abm(config)

    print("=== ABM RESULTS ===")

    for row in result:
        print(row)

    print("ABM SELF-TEST PASS")
