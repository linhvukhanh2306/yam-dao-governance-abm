
import csv
import math
from pathlib import Path

from src.abm import create_agents
from src.abm_contextual import measure_dao_state
from src.abm_heterogeneous import choose_delegate
from src.coalition import CoalitionConfig, analyze_coalition
from src.collusion import (
    CollusionParameters,
    calculate_collusion_payoffs,
)
from src.delegate_selection import (
    choose_delegate_by_trust,
    create_trust_matrix,
)
from src.delegation import calculate_available_voting_power
from src.evolution import choose_best_response
from src.heterogeneous_payoff import (
    calculate_agent_payoffs,
    create_agent_profiles,
)
from src.network_analysis import analyze_delegation_network


OUTPUT_DIR = Path("data/simulated")


def run_feedback_abm(
    rounds=20,
    coalition_members=None,
    delegation_policy="first_active",
    collusion_weight=0.0,
    threshold=0.5,
    trust_matrix=None,
):
    """
    ABM có phản hồi giữa sức mạnh liên minh
    và quyết định chiến lược của Agent.

    collusion_weight = 0:
        Kịch bản đối chứng, không có phản hồi.

    collusion_weight > 0:
        Lợi thế liên minh có thể làm tăng
        payoff chiến lược D của thành viên liên minh.

    Đây là giả định minh họa, không phải
    cơ chế đã kiểm chứng trên Yam DAO.
    """

    if not isinstance(rounds, int) or rounds < 0:
        raise ValueError("Invalid rounds")

    if (
        not math.isfinite(collusion_weight)
        or collusion_weight < 0
    ):
        raise ValueError("Invalid collusion weight")

    if delegation_policy not in ("first_active", "trust"):
        raise ValueError("Invalid delegation policy")

    if coalition_members is None:
        coalition_members = {"A", "C"}

    coalition_members = set(coalition_members)

    if len(coalition_members) < 2:
        raise ValueError("Coalition needs two or more agents")

    members = create_agents()
    profiles = create_agent_profiles()

    if not coalition_members.issubset(members):
        raise ValueError("Unknown coalition member")

    if set(members) != set(profiles):
        raise ValueError("Agent profiles do not match")

    if trust_matrix is None:
        trust_matrix = create_trust_matrix()

    coalition_config = CoalitionConfig(
        threshold=threshold
    )

    collusion_params = CollusionParameters()

    previous_state, _ = measure_dao_state(members)

    # Vòng đầu chưa có tín hiệu thông đồng
    # từ một vòng mô phỏng trước đó.
    previous_advantage = 0.0

    history = []

    for round_number in range(1, rounds + 1):

        # 1. Tính payoff và lựa chọn chiến lược
        next_strategies = {}

        applied_advantage = previous_advantage

        for name in members:
            payoffs = calculate_agent_payoffs(
                profiles[name],
                previous_state,
            ).copy()

            # Giả định nghiên cứu:
            # Chỉ thành viên liên minh nhận tín hiệu.
            # Phản hồi làm tăng sức hấp dẫn của D.
            if name in coalition_members:
                payoffs["D"] += (
                    collusion_weight
                    * applied_advantage
                )

            next_strategies[name] = choose_best_response(
                payoffs
            )

        # 2. Cập nhật đồng thời chiến lược
        for name, strategy in next_strategies.items():
            members[name].strategy = strategy
            members[name].delegate_to = None

        # 3. Cập nhật quan hệ ủy quyền
        for name, member in members.items():
            if member.strategy != "D":
                continue

            if delegation_policy == "first_active":
                member.delegate_to = choose_delegate(
                    name,
                    members,
                )
            else:
                member.delegate_to = choose_delegate_by_trust(
                    name,
                    members,
                    trust_matrix,
                )

        # 4. Tính lại trạng thái và mạng lưới
        current_state, voting = measure_dao_state(
            members
        )

        network = analyze_delegation_network(
            members
        )

        power = calculate_available_voting_power(
            members
        )

        # 5. Tính lại sức mạnh liên minh
        coalition = analyze_coalition(
            voting_power=power,
            coalition_members=coalition_members,
            config=coalition_config,
        )

        allocated_reaches_threshold = coalition[
            "reaches_threshold"
        ]

        total_power = coalition["total_power"]

        active_power = sum(
            power[name]
            for name, member in members.items()
            if member.strategy == "A"
        )

        active_coalition_power = sum(
            power[name]
            for name in coalition_members
            if members[name].strategy == "A"
        )

        effective_turnout = (
            active_power / total_power
            if total_power > 0 else 0.0
        )

        effective_coalition_share = (
            active_coalition_power / total_power
            if total_power > 0 else 0.0
        )

        reaches_threshold = (
            total_power > 0
            and effective_coalition_share
            >= coalition_config.threshold
        )

        # 6. Xác suất thành công giả định
        effective_probability = (
            collusion_params.success_probability
            if reaches_threshold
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

        collusion_payoffs = calculate_collusion_payoffs(
            effective_params
        )

        # 7. Tín hiệu phản hồi cho vòng kế tiếp
        current_advantage = max(
            0.0,
            collusion_payoffs["collude"]
            - collusion_payoffs["honest"],
        )

        # 8. Lưu đầy đủ trạng thái
        history.append({
            "round": round_number,
            "policy": delegation_policy,
            "collusion_weight": collusion_weight,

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

            "turnout": current_state.turnout,
            "hhi": current_state.concentration,

            "coalition_power": coalition[
                "coalition_power"
            ],
            "coalition_share": coalition[
                "coalition_share"
            ],
            "effective_coalition_share": (
                effective_coalition_share
            ),
            "effective_turnout": effective_turnout,
            "allocated_reaches_threshold": (
                allocated_reaches_threshold
            ),
            "reaches_threshold": reaches_threshold,

            "collusion_advantage": current_advantage,
            "applied_advantage": applied_advantage,

            "top_power_share": network[
                "top_power_share"
            ],

            "strategies": {
                name: member.strategy
                for name, member in members.items()
            },
            "delegation_links": list(network["edges"]),
            "voting_power": power.copy(),
        })

        # 9. Phản hồi sang vòng tiếp theo
        previous_state = current_state
        previous_advantage = current_advantage

    return history


def compare_feedback_scenarios():
    """
    So sánh đối chứng với can thiệp phản hồi.

    Trọng số 8.0 là kịch bản stress giả định,
    nhằm kiểm tra khả năng phản hồi của mô hình.
    """

    scenarios = [
        ("baseline", "first_active", 0.0),
        ("feedback", "first_active", 8.0),
        ("trust_feedback", "trust", 8.0),
    ]

    all_rows = []

    for scenario_name, policy, weight in scenarios:

        history = run_feedback_abm(
            rounds=20,
            coalition_members={"A", "C"},
            delegation_policy=policy,
            collusion_weight=weight,
        )

        print("\nScenario:", scenario_name)

        for row in history:
            print(
                f"Round {row['round']:02d}"
                f" | A={row['active']}"
                f" D={row['delegate']}"
                f" N={row['inactive']}"
                f" | Coalition={row['coalition_share']:.4f}"
                f" | Feedback={row['applied_advantage']:.2f}"
            )

            all_rows.append({
                "scenario": scenario_name,
                "round": row["round"],
                "policy": row["policy"],
                "collusion_weight": row["collusion_weight"],
                "active": row["active"],
                "delegate": row["delegate"],
                "inactive": row["inactive"],
                "turnout": row["turnout"],
                "hhi": row["hhi"],
                "coalition_share": row["coalition_share"],
                "reaches_threshold": row["reaches_threshold"],
                "collusion_advantage": row["collusion_advantage"],
                "applied_advantage": row["applied_advantage"],
                "top_power_share": row["top_power_share"],
            })

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_file = OUTPUT_DIR / "feedback_abm_results.csv"

    with output_file.open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=list(all_rows[0]),
        )
        writer.writeheader()
        writer.writerows(all_rows)

    print("\n=== FEEDBACK ABM SUMMARY ===")
    print("Scenarios:", len(scenarios))
    print("Observations:", len(all_rows))
    print("Saved:", output_file)
    print("FEEDBACK ABM PASS")

    return all_rows


if __name__ == "__main__":
    compare_feedback_scenarios()
