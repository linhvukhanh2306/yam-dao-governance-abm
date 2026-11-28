
import json
from pathlib import Path

from src.replicator_feedback import run_replicator_feedback
from src.scenario_analysis import run_scenario_analysis
from src.collusion_experiments import run_collusion_experiments


OUTPUT_DIR = Path("data/simulated")


def run_integrated_simulation():
    """
    Chạy tổng hợp ba mô hình DAO.

    1. Evolutionary Dynamics
    2. Delegation Scenarios
    3. Collusion Scenarios

    Các mô hình hiện độc lập về mặt giả định.
    Chưa có liên kết nhân quả giữa các mô hình.
    """

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("\n=== 1. EVOLUTION MODEL ===")

    evolution = run_replicator_feedback(
        rounds=30,
    )

    final_evolution = evolution[-1]

    print(
        "Final Active:",
        round(final_evolution["share_A"], 4),
    )
    print(
        "Final Delegate:",
        round(final_evolution["share_D"], 4),
    )
    print(
        "Final Inactive:",
        round(final_evolution["share_N"], 4),
    )

    print("\n=== 2. DELEGATION MODEL ===")

    delegation = run_scenario_analysis(
        rounds=10,
    )

    delegation_summary = {}

    for scenario in sorted(
        set(row["scenario"] for row in delegation)
    ):
        rows = [
            row for row in delegation
            if row["scenario"] == scenario
        ]

        last = rows[-1]

        delegation_summary[scenario] = {
            "turnout": last["turnout"],
            "hhi": last["hhi"],
            "top_power_share": last["top_power_share"],
        }

    print("\n=== 3. COLLUSION MODEL ===")

    collusion = run_collusion_experiments()

    collusion_summary = {
        "total_scenarios": len(collusion),
        "incentive_scenarios": sum(
            bool(row["collusion_incentive"])
            for row in collusion
        ),
    }

    # Kiểm tra điều kiện quan trọng
    total_shares = (
        final_evolution["share_A"]
        + final_evolution["share_D"]
        + final_evolution["share_N"]
    )

    if abs(total_shares - 1.0) > 1e-9:
        raise ValueError(
            "Evolution shares do not sum to 1"
        )

    if len(delegation) != 30:
        raise ValueError(
            "Unexpected delegation observations"
        )

    if len(collusion) != 90:
        raise ValueError(
            "Unexpected collusion scenarios"
        )

    summary = {
        "model_status": "prototype",
        "evolution": {
            "rounds": 30,
            "final_active": final_evolution["share_A"],
            "final_delegate": final_evolution["share_D"],
            "final_inactive": final_evolution["share_N"],
            "final_turnout_proxy": final_evolution[
                "turnout_proxy"
            ],
        },
        "delegation": delegation_summary,
        "collusion": collusion_summary,
        "limitations": [
            "Payoff parameters are illustrative",
            "Population and agent models are not causally coupled",
            "Coalitions are predefined",
            "Results do not establish real-world collusion",
        ],
    }

    output_file = OUTPUT_DIR / "integrated_summary.json"

    with output_file.open(
        "w",
        encoding="utf-8",
    ) as f:
        json.dump(
            summary,
            f,
            indent=4,
            ensure_ascii=False,
        )

    print("\n=== INTEGRATED DAO SIMULATION ===")
    print("Evolution rounds:", len(evolution) - 1)
    print("Delegation observations:", len(delegation))
    print("Collusion scenarios:", len(collusion))
    print("Saved:", output_file)
    print("INTEGRATED SIMULATION PASS")

    return summary


if __name__ == "__main__":
    run_integrated_simulation()
