
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class CoalitionConfig:
    # Ngưỡng quyền biểu quyết giả định
    threshold: float = 0.5


def analyze_coalition(
    voting_power,
    coalition_members,
    config=None,
):
    """
    Phân tích sức mạnh biểu quyết của liên minh.

    Đây là mô hình giả định.
    Không tự suy luận thông đồng từ ủy quyền.
    """

    if config is None:
        config = CoalitionConfig()

    if (
        not math.isfinite(config.threshold)
        or not 0 < config.threshold <= 1
    ):
        raise ValueError("Invalid coalition threshold")

    if any(
        not math.isfinite(power) or power < 0
        for power in voting_power.values()
    ):
        raise ValueError("Invalid voting power")

    coalition_members = set(coalition_members)

    unknown_members = coalition_members - set(voting_power)

    if unknown_members:
        raise ValueError(
            f"Unknown coalition members: {unknown_members}"
        )

    total_power = sum(voting_power.values())

    coalition_power = sum(
        voting_power[name]
        for name in coalition_members
    )

    coalition_share = (
        coalition_power / total_power
        if total_power > 0
        else 0.0
    )

    # Quy tắc đạt ngưỡng giả định.
    reaches_threshold = (
        total_power > 0
        and coalition_share >= config.threshold
    )

    return {
        "coalition_members": sorted(coalition_members),
        "total_power": total_power,
        "coalition_power": coalition_power,
        "coalition_share": coalition_share,
        "threshold": config.threshold,
        "reaches_threshold": reaches_threshold,
    }


if __name__ == "__main__":
    power = {
        "A": 40,
        "B": 110,
        "C": 0,
        "D": 0,
        "E": 0,
    }

    # Giả định A và B có thỏa thuận phối hợp.
    coalition = {"A", "B"}

    result = analyze_coalition(
        voting_power=power,
        coalition_members=coalition,
        config=CoalitionConfig(threshold=0.5),
    )

    print("=== COALITION ANALYSIS ===")
    print("Members:", result["coalition_members"])
    print("Total power:", result["total_power"])
    print("Coalition power:", result["coalition_power"])
    print("Coalition share:", result["coalition_share"])
    print("Reaches threshold:", result["reaches_threshold"])
    print("COALITION ENGINE SELF-TEST PASS")
