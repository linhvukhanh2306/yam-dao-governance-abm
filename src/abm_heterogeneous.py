
from src.abm import create_agents
from src.abm_contextual import measure_dao_state
from src.delegation import calculate_available_voting_power
from src.evolution import choose_best_response
from src.heterogeneous_payoff import (
    calculate_agent_payoffs,
    create_agent_profiles,
)
from src.metrics import calculate_gini
from src.network_analysis import analyze_delegation_network
from src.delegate_selection import (
    choose_delegate_by_trust,
    create_trust_matrix,
)


def choose_delegate(name, members):
    """
    Chọn Agent Active đầu tiên làm đại diện.

    Đây là quy tắc thử nghiệm.
    """
    for target, member in members.items():
        if target != name and member.strategy == "A":
            return target

    return None


def run_heterogeneous_abm(
    rounds=10,
    delegation_policy="first_active",
    trust_matrix=None,
):
    """
    Chạy Heterogeneous ABM.

    delegation_policy:
        first_active:
            Chọn Agent Active đầu tiên.

        trust:
            Chọn Agent Active có độ tin cậy cao nhất.
    """

    if rounds < 0:
        raise ValueError("Rounds must not be negative")

    if delegation_policy not in ("first_active", "trust"):
        raise ValueError(
            f"Invalid delegation policy: {delegation_policy}"
        )

    # 1. Khởi tạo Agent và các tham số
    members = create_agents()

    profiles = create_agent_profiles()

    if trust_matrix is None:
        trust_matrix = create_trust_matrix()

    if set(members) != set(profiles):
        raise ValueError("Agent profiles do not match")

    # 2. Xác định trạng thái DAO ban đầu
    previous_state, _ = measure_dao_state(members)

    history = []

    # 3. Bắt đầu vòng lặp mô phỏng
    for round_number in range(1, rounds + 1):

        # 3.1. Tính chiến lược tối ưu cho từng Agent
        next_strategies = {}

        for name, member in members.items():
            payoffs = calculate_agent_payoffs(
                profiles[name],
                previous_state,
            )

            next_strategies[name] = choose_best_response(
                payoffs
            )

        # 3.2. Cập nhật đồng thời chiến lược
        for name, strategy in next_strategies.items():
            members[name].strategy = strategy
            members[name].delegate_to = None

        # 3.3. Xây dựng mạng lưới ủy quyền
        for name, member in members.items():

            if member.strategy != "D":
                continue

            if delegation_policy == "first_active":
                member.delegate_to = choose_delegate(
                    name,
                    members,
                )

            elif delegation_policy == "trust":
                member.delegate_to = choose_delegate_by_trust(
                    name,
                    members,
                    trust_matrix,
                )

        # 3.4. Đo trạng thái DAO sau cập nhật
        current_state, voting = measure_dao_state(
            members
        )

        # 3.5. Tính quyền biểu quyết
        power = calculate_available_voting_power(
            members
        )

        # 3.6. Phân tích mạng lưới
        network = analyze_delegation_network(
            members
        )

        # 3.7. Đếm số Agent theo chiến lược
        active_count = sum(
            member.strategy == "A"
            for member in members.values()
        )

        delegate_count = sum(
            member.strategy == "D"
            for member in members.values()
        )

        inactive_count = sum(
            member.strategy == "N"
            for member in members.values()
        )

        # 3.8. Lưu kết quả và trạng thái mạng lưới
        history.append({
            "round": round_number,

            "active": active_count,
            "delegate": delegate_count,
            "inactive": inactive_count,

            "allocated_power": voting.allocated_power,
            "votes_cast": voting.votes_cast,
            "turnout": current_state.turnout,
            "delegation_rate": current_state.delegation_rate,

            "gini": calculate_gini(list(power.values())),
            "hhi": current_state.concentration,

            "top_power_holder": network["top_delegate"],
            "top_power_share": network["top_power_share"],

            "delegation_edges": len(network["edges"]),

            "incoming_delegations": network[
                "incoming_delegations"
            ].copy(),

            # Danh sách các quan hệ ủy quyền
            "delegation_links": [
                {
                    "from": source,
                    "to": target,
                }
                for source, target in network["edges"]
            ],

            # Quyền biểu quyết của từng Agent
            "voting_power_by_agent": network[
                "voting_power"
            ].copy(),

            # Chiến lược của từng Agent
            "strategies_by_agent": {
                name: member.strategy
                for name, member in members.items()
            },
        })

        # 3.9. Cập nhật trạng thái cho vòng tiếp theo
        previous_state = current_state

    return history


if __name__ == "__main__":

    print("=== FIRST ACTIVE ===")

    first_active = run_heterogeneous_abm(
        rounds=1,
        delegation_policy="first_active",
    )

    print(first_active[0])

    print("\n=== TRUST BASED ===")

    trust_based = run_heterogeneous_abm(
        rounds=1,
        delegation_policy="trust",
    )

    print(trust_based[0])

    print("\nHETEROGENEOUS ABM SELF-TEST PASS")
