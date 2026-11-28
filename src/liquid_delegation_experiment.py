
import csv
from pathlib import Path

from src.abm_heterogeneous import run_heterogeneous_abm
from src.delegation import (
    Member,
    calculate_available_voting_power,
    calculate_voting_power,
)


OUTPUT = Path(
    "data/simulated/liquid_delegation_experiment.csv"
)

TOKENS = {
    "A": 10,
    "B": 20,
    "C": 30,
    "D": 40,
    "E": 50,
}


def build_members(abm_row, scenario):
    """
    Dùng chiến lược từ một vòng Heterogeneous ABM.

    Thay đổi riêng các cạnh ủy quyền để
    so sánh ba cơ chế mạng lưới.
    """

    strategies = abm_row["strategies_by_agent"]

    members = {
        name: Member(
            name=name,
            tokens=tokens,
            strategy=strategies[name],
        )
        for name, tokens in TOKENS.items()
    }

    links = {
        "C": "A",
        "D": "B",
        "E": "B",
    }

    if scenario == "transitive":
        links["E"] = "D"

    elif scenario == "cycle":
        links["D"] = "E"
        links["E"] = "D"

    elif scenario != "direct":
        raise ValueError("Unknown scenario")

    for source, target in links.items():
        if members[source].strategy == "D":
            members[source].delegate_to = target

    return members


def measure_scenario(members):
    allocated = calculate_available_voting_power(
        members
    )

    liquid = calculate_voting_power(
        members
    )

    active_agents = {
        name
        for name, member in members.items()
        if member.strategy == "A"
    }

    total_tokens = sum(
        member.tokens
        for member in members.values()
    )

    direct_votes_cast = sum(
        allocated[name]
        for name in active_agents
    )

    liquid_votes_cast = sum(liquid.values())

    return {
        "direct_votes_cast": direct_votes_cast,
        "liquid_votes_cast": liquid_votes_cast,
        "direct_turnout": (
            direct_votes_cast / total_tokens
            if total_tokens else 0.0
        ),
        "liquid_turnout": (
            liquid_votes_cast / total_tokens
            if total_tokens else 0.0
        ),
        "liquid_power": liquid,
    }


def main():
    history = run_heterogeneous_abm(
        rounds=10,
        delegation_policy="trust",
    )

    rows = []

    for row in history:
        for scenario in (
            "direct",
            "transitive",
            "cycle",
        ):
            members = build_members(row, scenario)

            result = measure_scenario(members)

            rows.append({
                "round": row["round"],
                "scenario": scenario,
                "direct_votes_cast": result[
                    "direct_votes_cast"
                ],
                "liquid_votes_cast": result[
                    "liquid_votes_cast"
                ],
                "direct_turnout": result[
                    "direct_turnout"
                ],
                "liquid_turnout": result[
                    "liquid_turnout"
                ],
            })

    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with OUTPUT.open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=list(rows[0]),
        )
        writer.writeheader()
        writer.writerows(rows)

    print("=== LIQUID DELEGATION EXPERIMENT ===")

    for scenario in ("direct", "transitive", "cycle"):
        sample = next(
            r for r in rows
            if r["scenario"] == scenario
        )

        print(
            f"{scenario:10}"
            f" | DirectVotes={sample['direct_votes_cast']:.1f}"
            f" | LiquidVotes={sample['liquid_votes_cast']:.1f}"
            f" | LiquidTurnout={sample['liquid_turnout']:.4f}"
        )

    # Điều kiện kiểm chứng cho cấu hình 5 Agent.
    expected = {
        "direct": (150.0, 150.0),
        "transitive": (100.0, 150.0),
        "cycle": (60.0, 60.0),
    }

    for scenario, (direct, liquid) in expected.items():
        sample = next(
            r for r in rows
            if r["scenario"] == scenario
        )

        assert abs(
            sample["direct_votes_cast"] - direct
        ) < 1e-9

        assert abs(
            sample["liquid_votes_cast"] - liquid
        ) < 1e-9

    assert len(rows) == 30

    print("Observations:", len(rows))
    print("Saved:", OUTPUT)
    print("LIQUID DELEGATION EXPERIMENT PASS")


if __name__ == "__main__":
    main()
