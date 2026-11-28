
import csv
from pathlib import Path

from src.dynamic_coalition import run_dynamic_coalition
from src.collusion import (
    CollusionParameters,
    calculate_collusion_payoffs,
)


OUTPUT_DIR = Path("data/simulated")


def run_dynamic_collusion(
    rounds=10,
    coalition_members=None,
    threshold=0.5,
    collusion_params=None,
):
    """
    Phân tích lợi ích thông đồng dựa trên
    mạng lưới ủy quyền trong từng vòng ABM.

    So sánh hai chính sách:
    - first_active
    - trust

    Liên minh được định nghĩa trước.
    """

    if coalition_members is None:
        coalition_members = {"A", "C"}

    coalition_members = set(coalition_members)

    if len(coalition_members) < 2:
        raise ValueError(
            "Coalition requires at least two members"
        )

    if collusion_params is None:
        collusion_params = CollusionParameters()

    results = []

    for policy in ("first_active", "trust"):

        network_history = run_dynamic_coalition(
            rounds=rounds,
            coalition_members=coalition_members,
            delegation_policy=policy,
            threshold=threshold,
        )

        for row in network_history:

            # Sức mạnh liên minh được lấy
            # từ mạng lưới ở vòng hiện tại.
            reaches_threshold = row[
                "reaches_threshold"
            ]

            # Quy tắc ngưỡng thử nghiệm:
            # Không đạt ngưỡng thì xác suất
            # thành công giả định bằng 0.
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

            # Đây là động cơ theo mô hình,
            # không phải thông đồng được quan sát.
            collusion_incentive = advantage > 0

            results.append({
                "round": row["round"],
                "policy": policy,
                "coalition": ",".join(
                    row["coalition_members"]
                ),
                "coalition_power": row["coalition_power"],
                "total_power": row["total_power"],
                "coalition_share": row["coalition_share"],
                "threshold": threshold,
                "reaches_threshold": reaches_threshold,
                "effective_probability": (
                    effective_probability
                ),
                "honest_payoff": payoffs["honest"],
                "collude_payoff": payoffs["collude"],
                "payoff_advantage": advantage,
                "collusion_incentive": collusion_incentive,
                "turnout": row["turnout"],
                "hhi": row["hhi"],
            })

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_file = (
        OUTPUT_DIR / "dynamic_collusion_results.csv"
    )

    if results:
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

    print("=== DYNAMIC COLLUSION ANALYSIS ===")

    for policy in ("first_active", "trust"):

        policy_rows = [
            row for row in results
            if row["policy"] == policy
        ]

        if not policy_rows:
            continue

        incentive_count = sum(
            row["collusion_incentive"]
            for row in policy_rows
        )

        print("\nPolicy:", policy)
        print("Rounds:", len(policy_rows))
        print(
            "Coalition Share:",
            round(policy_rows[-1]["coalition_share"], 4),
        )
        print(
            "Collusion Incentive Rounds:",
            incentive_count,
        )
        print(
            "Final Payoff Advantage:",
            round(policy_rows[-1]["payoff_advantage"], 4),
        )

    if results:
        print("\nSaved:", output_file)

    print("DYNAMIC COLLUSION PASS")

    return results


if __name__ == "__main__":
    run_dynamic_collusion(
        rounds=10,
        coalition_members={"A", "C"},
        threshold=0.5,
    )
