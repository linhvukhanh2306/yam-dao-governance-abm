
import csv
from pathlib import Path

from src.collusion import CollusionParameters
from src.collusion_network import (
    NetworkCollusionConfig,
    evaluate_network_collusion,
)
from src.delegation import Member


OUTPUT_DIR = Path("data/simulated")


def create_test_network():
    """Mạng lưới DAO giả định để thử nghiệm."""
    return {
        "A": Member("A", 10, "A"),
        "B": Member("B", 20, "A"),
        "C": Member("C", 30, "D", "A"),
        "D": Member("D", 40, "D", "B"),
        "E": Member("E", 50, "D", "B"),
    }


def run_collusion_experiments():
    members = create_test_network()

    coalitions = {
        "single_A": {"A"},
        "single_B": {"B"},
        "coalition_AB": {"A", "B"},
    }

    penalties = [0, 5, 10, 20, 30]
    coordination_costs = [1, 2, 4]
    thresholds = [0.5, 0.75]

    results = []

    for coalition_name, coalition_members in coalitions.items():
        for penalty in penalties:
            for cost in coordination_costs:
                for threshold in thresholds:

                    params = CollusionParameters(
                        private_benefit=10,
                        success_probability=0.7,
                        coordination_cost=cost,
                        detection_probability=0.2,
                        penalty=penalty,
                        honest_payoff=3,
                    )

                    result = evaluate_network_collusion(
                        members,
                        coalition_members,
                        collusion_params=params,
                        config=NetworkCollusionConfig(
                            threshold=threshold,
                        ),
                    )

                    # Một cá nhân đơn lẻ không được
                    # ghi nhận là liên minh thông đồng.
                    is_multi_agent_coalition = (
                        len(coalition_members) >= 2
                    )

                    results.append({
                        "coalition": coalition_name,
                        "coalition_size": len(coalition_members),
                        "coalition_share": result["coalition_share"],
                        "threshold": threshold,
                        "penalty": penalty,
                        "coordination_cost": cost,
                        "effective_probability": result[
                            "effective_success_probability"
                        ],
                        "honest_payoff": result["honest_payoff"],
                        "collude_payoff": result["collude_payoff"],
                        "payoff_advantage": (
                            result["collude_payoff"]
                            - result["honest_payoff"]
                        ),
                        "reaches_threshold": result[
                            "reaches_threshold"
                        ],
                        "selected_action": result["selected_action"],
                        "is_multi_agent_coalition": (
                            is_multi_agent_coalition
                        ),
                        "collusion_incentive": (
                            is_multi_agent_coalition
                            and result["selected_action"] == "collude"
                        ),
                    })

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT_DIR / "collusion_experiments.csv"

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

    print("=== COLLUSION EXPERIMENTS ===")
    print("Total scenarios:", len(results))

    for coalition_name in coalitions:
        rows = [
            row for row in results
            if row["coalition"] == coalition_name
        ]

        incentive_count = sum(
            row["collusion_incentive"]
            for row in rows
        )

        print(
            coalition_name,
            "| Scenarios:", len(rows),
            "| Collusion incentives:", incentive_count,
        )

    print("Saved:", output_file)
    print("COLLUSION EXPERIMENTS PASS")

    return results


if __name__ == "__main__":
    run_collusion_experiments()
