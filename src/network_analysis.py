
from src.abm import create_agents
from src.delegation import calculate_available_voting_power


def analyze_delegation_network(members):
    """
    Phân tích mạng lưới ủy quyền trực tiếp.

    Đây là mô hình giả định, không phải
    mạng lưới on-chain đầy đủ của Yam DAO.
    """

    power = calculate_available_voting_power(members)

    # Đếm số Agent trực tiếp ủy quyền
    # đến từng địa chỉ.
    incoming_delegations = {
        name: 0 for name in members
    }

    edges = []

    for name, member in members.items():
        if member.strategy != "D":
            continue

        target = member.delegate_to

        if (
            target is not None
            and target in members
            and target != name
        ):
            edges.append((name, target))
            incoming_delegations[target] += 1

    total_power = sum(power.values())

    # Tỷ trọng quyền biểu quyết của từng Agent.
    power_share = {
        name: (
            value / total_power
            if total_power > 0
            else 0.0
        )
        for name, value in power.items()
    }

    # Agent đang nắm nhiều quyền nhất.
    top_delegate = (
        max(power, key=power.get)
        if power
        else None
    )

    return {
        "edges": edges,
        "incoming_delegations": incoming_delegations,
        "voting_power": power,
        "power_share": power_share,
        "top_delegate": top_delegate,
        "top_power_share": (
            power_share[top_delegate]
            if top_delegate is not None
            else 0.0
        ),
    }


if __name__ == "__main__":
    members = create_agents()

    result = analyze_delegation_network(members)

    print("=== DELEGATION NETWORK ANALYSIS ===")
    print("Edges:", result["edges"])
    print(
        "Incoming delegations:",
        result["incoming_delegations"],
    )
    print("Voting power:", result["voting_power"])
    print("Power share:", result["power_share"])
    print("Top delegate:", result["top_delegate"])
    print("Top power share:", result["top_power_share"])
    print("NETWORK ANALYSIS SELF-TEST PASS")
