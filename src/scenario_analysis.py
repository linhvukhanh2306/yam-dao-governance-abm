
import csv
from pathlib import Path

from src.abm_heterogeneous import run_heterogeneous_abm


OUTPUT_DIR = Path("data/simulated")


def create_scenarios():
    """
    Ba kịch bản lựa chọn đại diện giả định.
    """
    return {
        "S1_first_active": {
            "delegation_policy": "first_active",
            "trust_matrix": None,
        },
        "S2_trust_default": {
            "delegation_policy": "trust",
            "trust_matrix": None,
        },
        "S3_trust_concentrated": {
            "delegation_policy": "trust",
            "trust_matrix": {
                "C": {"A": 0.2, "B": 0.9},
                "D": {"A": 0.3, "B": 0.8},
                "E": {"A": 0.4, "B": 0.95},
            },
        },
    }


def run_scenario_analysis(rounds=10):
    if rounds <= 0:
        raise ValueError("Rounds must be positive")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    scenarios = create_scenarios()
    results = []

    for scenario_name, config in scenarios.items():
        history = run_heterogeneous_abm(
            rounds=rounds,
            delegation_policy=config["delegation_policy"],
            trust_matrix=config["trust_matrix"],
        )

        for row in history:
            results.append({
                "scenario": scenario_name,
                "round": row["round"],
                "active": row["active"],
                "delegate": row["delegate"],
                "inactive": row["inactive"],
                "allocated_power": row["allocated_power"],
                "votes_cast": row["votes_cast"],
                "turnout": row["turnout"],
                "delegation_rate": row["delegation_rate"],
                "gini": row["gini"],
                "hhi": row["hhi"],
                "top_power_holder": row["top_power_holder"],
                "top_power_share": row["top_power_share"],
                "delegation_edges": row["delegation_edges"],
            })

    output_file = OUTPUT_DIR / "scenario_comparison.csv"

    with output_file.open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=results[0].keys(),
        )
        writer.writeheader()
        writer.writerows(results)

    print("=== SCENARIO ANALYSIS ===")

    for scenario_name in scenarios:
        rows = [
            row for row in results
            if row["scenario"] == scenario_name
        ]

        last = rows[-1]

        print(
            scenario_name,
            "| Turnout:", round(last["turnout"], 4),
            "| HHI:", round(last["hhi"], 4),
            "| Top Share:", round(
                last["top_power_share"], 4
            ),
        )

    print("Total observations:", len(results))
    print("Saved:", output_file)
    print("SCENARIO ANALYSIS PASS")

    return results


if __name__ == "__main__":
    run_scenario_analysis(rounds=10)
