
from src.liquid_abm import run_liquid_abm
from src.coalition import (
    CoalitionConfig,
    analyze_coalition,
)
from src.collusion import (
    CollusionParameters,
    calculate_collusion_payoffs,
)


def run_liquid_collusion(
    rounds=10,
    coalition_members=None,
    threshold=0.5,
    collusion_params=None,
    preferences=None,
):
    """
    Phan tich Coalition va Collusion tu Liquid ABM.

    Luu y:
    - Quyen bieu quyet la quyen huu hieu.
    - Lien minh duoc chi dinh truoc.
    - Collusion payoff chua tac dong nguoc
      lai den chien luoc cua Agent.
    """

    if coalition_members is None:
        coalition_members = {"A", "C"}

    coalition_members = set(coalition_members)

    if len(coalition_members) < 2:
        raise ValueError(
            "Coalition must contain at least 2 agents"
        )

    if collusion_params is None:
        collusion_params = CollusionParameters()

    history = run_liquid_abm(
        rounds=rounds,
        preferences=preferences,
    )

    results = []

    for row in history:
        power = row["voting_power"]

        coalition = analyze_coalition(
            voting_power=power,
            coalition_members=coalition_members,
            config=CoalitionConfig(
                threshold=threshold,
            ),
        )

        # Neu khong co phieu huu hieu,
        # khong the ghi nhan kha nang chi phoi.
        total_effective_power = sum(power.values())

        reaches_threshold = (
            total_effective_power > 0
            and coalition["reaches_threshold"]
        )

        effective_probability = (
            collusion_params.success_probability
            if reaches_threshold
            else 0.0
        )

        effective_params = CollusionParameters(
            private_benefit=(
                collusion_params.private_benefit
            ),
            success_probability=effective_probability,
            coordination_cost=(
                collusion_params.coordination_cost
            ),
            detection_probability=(
                collusion_params.detection_probability
            ),
            penalty=collusion_params.penalty,
            honest_payoff=collusion_params.honest_payoff,
        )

        payoffs = calculate_collusion_payoffs(
            effective_params
        )

        advantage = (
            payoffs["collude"] - payoffs["honest"]
        )

        results.append({
            "round": row["round"],
            "turnout": row["turnout"],
            "hhi": row["hhi"],
            "coalition_power": coalition[
                "coalition_power"
            ],
            "effective_voting_power": total_effective_power,
            "coalition_share": coalition[
                "coalition_share"
            ],
            "reaches_threshold": reaches_threshold,
            "honest_payoff": payoffs["honest"],
            "collude_payoff": payoffs["collude"],
            "collusion_advantage": advantage,
            "collusion_incentive": advantage > 0,
            "delegation_links": row[
                "delegation_links"
            ],
        })

    return results


if __name__ == "__main__":
    history = run_liquid_collusion(
        rounds=10,
        coalition_members={"A", "C"},
        threshold=0.5,
    )

    print("=== LIQUID COLLUSION ===")

    for row in history:
        print(
            f"Round {row['round']:02d}"
            f" | Turnout={row['turnout']:.4f}"
            f" | HHI={row['hhi']:.4f}"
            f" | CoalitionShare={row['coalition_share']:.4f}"
            f" | Advantage={row['collusion_advantage']:.2f}"
        )

    print("\nLIQUID COLLUSION PASS")
