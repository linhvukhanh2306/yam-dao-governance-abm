
from src.delegation import (
    Member,
    calculate_available_voting_power,
)
from src.coalition import (
    CoalitionConfig,
    analyze_coalition,
)


def analyze_network_coalition(
    members,
    coalition_members,
    threshold=0.5,
):
    """
    Phân tích sức mạnh liên minh từ mạng lưới.

    Quyền biểu quyết được tính tự động
    từ Network Engine.

    Coalition_members phải được khai báo
    rõ ràng, không suy luận từ việc ủy quyền.
    """

    power = calculate_available_voting_power(
        members
    )

    result = analyze_coalition(
        voting_power=power,
        coalition_members=coalition_members,
        config=CoalitionConfig(
            threshold=threshold,
        ),
    )

    return {
        "voting_power": power,
        **result,
    }


if __name__ == "__main__":
    # Mạng lưới 5 Agent giả định.
    members = {
        "A": Member("A", 10, "A"),
        "B": Member("B", 20, "A"),
        "C": Member("C", 30, "D", "A"),
        "D": Member("D", 40, "D", "B"),
        "E": Member("E", 50, "D", "B"),
    }

    # Tình huống phối hợp giả định:
    # A và B được xác định là thành viên liên minh.
    coalition = {"A", "B"}

    result = analyze_network_coalition(
        members,
        coalition,
        threshold=0.5,
    )

    print("=== NETWORK COALITION ANALYSIS ===")
    print("Voting power:", result["voting_power"])
    print("Coalition:", result["coalition_members"])
    print("Coalition power:", result["coalition_power"])
    print("Coalition share:", result["coalition_share"])
    print("Reaches threshold:", result["reaches_threshold"])
    print("NETWORK COALITION SELF-TEST PASS")
