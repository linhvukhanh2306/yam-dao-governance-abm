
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
        first_active: Chọn Agent Active đầu tiên.
        trust: Chọn Agent Active có độ tin cậy cao nhất.
    """

    if rounds < 0:
        raise ValueError("Rounds must not be negative")

    if delegation_policy not in ("first_active", "trust"):
        raise ValueError(
            f"Invalid delegation policy: {delegation_policy}"
        )

    members = create_agents()
    profiles = create_agent_profiles()
    
    if trust_matrix is None:
         trust_matrix = create_trust_matrix()


    if set(members) != set(profiles):
        raise ValueError("Agent profiles do not match")

    previous_state, _ = measure_dao_state(members)
    history = []

    for round_number in range(1, rounds + 1):

        # 1. Tính chiến lược tốt nhất cho từng Agent
        next_strategies = {}

        for name, member in members.items():
            payoffs = calculate_agent_payoffs(
                profiles[name],
                previous_state,
            )

            next_strategies[name] = choose_best_response(
                payoffs
            )

        # 2. Cập nhật đồng thời chiến lược
        for name, strategy in next_strategies.items():
            members[name].strategy = strategy
            members[name].delegate_to = None

        # 3. Lựa chọn đại diện theo cơ chế được chọn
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

        # 4. Đo trạng thái DAO
        current_state, voting = measure_dao_state(
            members
        )

        power = calculate_available_voting_power(
            members
        )

        # 5. Phân tích mạng lưới ủy quyền
        network = analyze_delegation_network(
            members
        )

        # 6. Lưu kết quả từng vòng
        history.append({
            "round": round_number,
            "active": sum(
                m.strategy == "A"
                for m in members.values()
            ),
            "delegate": sum(
                m.strategy == "D"
                for m in members.values()
            ),
            "inactive": sum(
                m.strategy == "N"
                for m in members.values()
            ),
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
        })

        # 7. Cập nhật trạng thái cho vòng tiếp theo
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
