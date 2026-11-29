
from src.abm import create_agents
from src.abm_contextual import measure_dao_state
from src.contextual_payoff import DAOState
from src.delegation import (
    calculate_voting_power,
)
from src.evolution import choose_best_response
from src.heterogeneous_payoff import (
    calculate_agent_payoffs,
    create_agent_profiles,
)
from src.liquid_policy import apply_liquid_policy
from src.metrics import calculate_hhi


DEFAULT_PREFERENCES = {
    "A": ["B", "C"],
    "B": ["A", "C"],
    "C": ["A", "B"],
    "D": ["B", "A"],
    "E": ["D", "B"],
}


def run_liquid_abm(
    rounds=10,
    preferences=None,
    members=None,
    profiles=None,
):
    """
    Agent-Based Model voi Liquid Delegation nhieu cap.

    Moi vong:
    1. Tinh payoff tung Agent.
    2. Cap nhat chien luoc.
    3. Chon dai dien theo Liquid Policy.
    4. Tinh voting power chuyen tiep.
    5. Cap nhat DAO State cho vong sau.

    Day la mo hinh gia dinh, khong phai
    mang luoi Yam DAO thuc te.
    """

    if not isinstance(rounds, int) or rounds < 0:
        raise ValueError("Invalid rounds")

    from copy import deepcopy

    if members is not None and preferences is None:
        raise ValueError(
            "Custom agents require delegation preferences"
        )

    if preferences is None:
        preferences = DEFAULT_PREFERENCES

    members = (
        create_agents()
        if members is None
        else deepcopy(members)
    )

    profiles = (
        create_agent_profiles()
        if profiles is None
        else deepcopy(profiles)
    )

    if not members:
        raise ValueError("Agent population cannot be empty")

    if set(members) != set(profiles):
        raise ValueError("Agent profiles do not match")

    previous_state, _ = measure_dao_state(
        members
    )

    # The reported HHI remains undefined at zero turnout.
    # The payoff state needs a numeric concentration signal.
    # Before any valid HHI exists, use a declared 0.0 baseline.
    if previous_state.concentration is None:
        previous_state = DAOState(
            turnout=previous_state.turnout,
            delegation_rate=previous_state.delegation_rate,
            concentration=0.0,
        )

    total_tokens = sum(
        member.tokens
        for member in members.values()
    )

    history = []

    for round_number in range(1, rounds + 1):

        # 1. Tinh payoff va chon chien luoc
        next_strategies = {}

        for name in members:
            payoffs = calculate_agent_payoffs(
                profiles[name],
                previous_state,
            )

            next_strategies[name] = (
                choose_best_response(payoffs)
            )

        # 2. Cap nhat dong thoi
        for name, strategy in next_strategies.items():
            members[name].strategy = strategy
            members[name].delegate_to = None

        # 3. Tao mang luoi Liquid Delegation
        links = apply_liquid_policy(
            members,
            preferences,
        )

        # 4. Tinh quyen bieu quyet chuyen tiep
        power = calculate_voting_power(
            members
        )

        votes_cast = sum(power.values())

        effective_turnout = (
            votes_cast / total_tokens
            if total_tokens > 0
            else 0.0
        )

        # Correct tiny floating-point boundary errors.
        # Never silently accept a material voting-power overflow.
        from math import isfinite

        if not isfinite(effective_turnout):
            raise ValueError("Non-finite turnout")

        tolerance = 1e-10

        if (
            effective_turnout < -tolerance
            or effective_turnout > 1.0 + tolerance
        ):
            raise ValueError(
                "Turnout outside valid range: "
                f"{effective_turnout!r}"
            )

        effective_turnout = min(
            1.0,
            max(0.0, effective_turnout),
        )

        active_count = sum(
            m.strategy == "A"
            for m in members.values()
        )

        delegate_count = sum(
            m.strategy == "D"
            for m in members.values()
        )

        inactive_count = sum(
            m.strategy == "N"
            for m in members.values()
        )

        delegation_rate = (
            delegate_count / len(members)
            if members
            else 0.0
        )

        # HHI tren quyen bieu quyet huu hieu.
        concentration = calculate_hhi(
            list(power.values())
        )

        # 5. Tao DAO State cho vong tiep theo
        current_state = DAOState(
            turnout=effective_turnout,
            delegation_rate=delegation_rate,
            concentration=(
                concentration
                if concentration is not None
                else previous_state.concentration
            ),
        )

        history.append({
            "round": round_number,
            "active": active_count,
            "delegate": delegate_count,
            "inactive": inactive_count,
            "turnout": effective_turnout,
            "delegation_rate": delegation_rate,
            "hhi": concentration,
            "votes_cast": votes_cast,
            "total_tokens": total_tokens,
            "strategies": {
                name: member.strategy
                for name, member in members.items()
            },
            "delegation_links": links.copy(),
            "voting_power": power.copy(),
        })

        previous_state = current_state

    return history


if __name__ == "__main__":
    results = run_liquid_abm(
        rounds=10,
    )

    print("=== LIQUID DELEGATION ABM ===")

    for row in results:
        print(
            f"Round {row['round']:02d}"
            f" | A={row['active']}"
            f" D={row['delegate']}"
            f" N={row['inactive']}"
            f" | Turnout={row['turnout']:.4f}"
            f" | HHI={row['hhi']:.4f}"
        )

    print("\nFirst round links:")
    print(results[0]["delegation_links"])

    print("\nFirst round voting power:")
    print(results[0]["voting_power"])

    print("\nLIQUID ABM PASS")
