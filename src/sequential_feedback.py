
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
from src.feedback_abm import run_feedback_abm
from src.heterogeneous_payoff import (
    calculate_agent_payoffs,
    create_agent_profiles,
)


def run_sequential_feedback(
    sweeps=30,
    collusion_weight=8.0,
    delegation_policy="first_active",
    coalition_members=None,
update_order=None,
):
    """
    Cập nhật lần lượt một Agent tại mỗi lượt.

    Một sweep = mỗi Agent được cập nhật một lần.

    Payoff liên minh được tính lại sau
    mỗi lượt cập nhật.
    """

    if not isinstance(sweeps, int) or sweeps < 0:
        raise ValueError("Invalid sweeps")

    if collusion_weight < 0:
        raise ValueError("Invalid collusion weight")

    if delegation_policy not in ("first_active", "trust"):
        raise ValueError("Invalid delegation policy")

    if coalition_members is None:
        coalition_members = {"A", "C"}

    coalition_members = set(coalition_members)

    members = create_agents()
    profiles = create_agent_profiles()
    trust_matrix = create_trust_matrix()
    names = (
        list(members)
        if update_order is None
        else list(update_order)
    )

    if (
        len(names) != len(members)
        or len(set(names)) != len(names)
        or set(names) != set(members)
    ):
        raise ValueError(
            "update_order must contain each Agent exactly once"
        )
    if len(coalition_members) < 2:
        raise ValueError("Coalition must have 2+ members")

    if not coalition_members.issubset(members):
        raise ValueError("Unknown coalition member")

    previous_state, _ = measure_dao_state(members)
    previous_advantage = 0.0
    history = []

    coalition_config = CoalitionConfig(threshold=0.5)
    collusion_params = CollusionParameters()

    # Tổng số lượt cập nhật = sweeps * số Agent
    for step in range(sweeps * len(names)):

        # Chỉ một Agent ra quyết định tại mỗi lượt
        name = names[step % len(names)]

        payoffs = calculate_agent_payoffs(
            profiles[name],
            previous_state,
        ).copy()

        if name in coalition_members:
            payoffs["D"] += (
                collusion_weight * previous_advantage
            )

        selected_strategy = choose_best_response(
            payoffs
        )

        members[name].strategy = selected_strategy
        members[name].delegate_to = None

        # Tái lập quan hệ ủy quyền cho tất cả
        # Agent theo trạng thái chiến lược mới.
        for agent in members.values():
            agent.delegate_to = None

        for agent_name, agent in members.items():
            if agent.strategy != "D":
                continue

            if delegation_policy == "first_active":
                agent.delegate_to = choose_delegate(
                    agent_name,
                    members,
                )
            else:
                agent.delegate_to = choose_delegate_by_trust(
                    agent_name,
                    members,
                    trust_matrix,
                )

        current_state, _ = measure_dao_state(members)

        power = calculate_available_voting_power(
            members
        )

        coalition = analyze_coalition(
            voting_power=power,
            coalition_members=coalition_members,
            config=coalition_config,
        )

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

        effective_reaches_threshold = (
            total_power > 0
            and effective_coalition_share
            >= coalition_config.threshold
        )

        effective_probability = (
            collusion_params.success_probability
            if effective_reaches_threshold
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

        current_advantage = max(
            0.0,
            collusion_payoffs["collude"]
            - collusion_payoffs["honest"],
        )

        history.append({
            "step": step + 1,
            "sweep": step // len(names) + 1,
            "updated_agent": name,
            "strategies": {
                n: m.strategy for n, m in members.items()
            },
            "delegation_links": sorted(
                (n, m.delegate_to)
                for n, m in members.items()
                if m.strategy == "D"
                and m.delegate_to is not None
            ),
            "coalition_share": coalition["coalition_share"],
            "effective_coalition_share": (
                effective_coalition_share
            ),
            "effective_turnout": effective_turnout,
            "reaches_threshold": (
                effective_reaches_threshold
            ),
            "collusion_advantage": current_advantage,
            "turnout": current_state.turnout,
        })

        previous_state = current_state
        previous_advantage = current_advantage

    return history


def classify_states(history):
    states = [
        (
            tuple(sorted(row["strategies"].items())),
            tuple(row["delegation_links"]),
        )
        for row in history
    ]

    if len(states) < 10:
        return "INSUFFICIENT"

    tail = states[-10:]

    if len(set(tail)) == 1:
        return "FIXED"

    if (
        len(set(tail)) == 2
        and all(
            tail[i] == tail[i - 2]
            for i in range(2, len(tail))
        )
    ):
        return "PERIOD_2"

    return "OTHER"


if __name__ == "__main__":
    print("=== UPDATE MODE COMPARISON ===")

    for weight in (0.0, 2.0, 8.0):
        print("\nCollusion weight:", weight)

        synchronous = run_feedback_abm(
            rounds=30,
            coalition_members={"A", "C"},
            delegation_policy="first_active",
            collusion_weight=weight,
        )

        sequential = run_sequential_feedback(
            sweeps=30,
            coalition_members={"A", "C"},
            collusion_weight=weight,
        )

        # So sánh theo lượt cập nhật riêng lẻ
        # và theo trạng thái cuối mỗi sweep.
        sweep_states = sequential[4::5]

        print(
            "Synchronous:",
            classify_states(synchronous),
        )
        print(
            "Sequential (steps):",
            classify_states(sequential),
        )
        print(
            "Sequential (sweeps):",
            classify_states(sweep_states),
        )

        print(
            "Sequential final strategies:",
            sequential[-1]["strategies"],
        )
        print(
            "Sequential final coalition share:",
            round(sequential[-1]["coalition_share"], 4),
        )

    print("\nSEQUENTIAL FEEDBACK PASS")
