
from src.abm_heterogeneous import run_heterogeneous_abm
from src.coalition import CoalitionConfig, analyze_coalition


def run_dynamic_coalition(
    rounds=10,
    coalition_members=None,
    delegation_policy="trust",
    trust_matrix=None,
    threshold=0.5,
):
    """
    Tính sức mạnh liên minh ở từng vòng ABM.

    Liên minh được khai báo trước.
    Quyền biểu quyết lấy từ mạng lưới từng vòng.

    Chưa mô phỏng quá trình hình thành liên minh.
    """

    if coalition_members is None:
        coalition_members = {"A", "C"}

    if len(set(coalition_members)) < 2:
        raise ValueError(
            "Collusion coalition must have at least 2 members"
        )

    history = run_heterogeneous_abm(
        rounds=rounds,
        delegation_policy=delegation_policy,
        trust_matrix=trust_matrix,
    )

    results = []

    for row in history:
        # Lấy quyền biểu quyết của vòng hiện tại
        power = row["voting_power_by_agent"]

        # Phân tích liên minh tại chính vòng đó
        coalition = analyze_coalition(
            voting_power=power,
            coalition_members=coalition_members,
            config=CoalitionConfig(
                threshold=threshold,
            ),
        )

        results.append({
            "round": row["round"],
            "delegation_policy": delegation_policy,
            "coalition_members": coalition[
                "coalition_members"
            ],
            "coalition_power": coalition[
                "coalition_power"
            ],
            "total_power": coalition["total_power"],
            "coalition_share": coalition[
                "coalition_share"
            ],
            "reaches_threshold": coalition[
                "reaches_threshold"
            ],
            "turnout": row["turnout"],
            "hhi": row["hhi"],
            "delegation_links": row[
                "delegation_links"
            ],
            "voting_power_by_agent": power.copy(),
        })

    return results


if __name__ == "__main__":
    for policy in ("first_active", "trust"):
        print("\n=== POLICY:", policy, "===")

        results = run_dynamic_coalition(
            rounds=10,
            coalition_members={"A", "C"},
            delegation_policy=policy,
            threshold=0.5,
        )

        for row in results:
            print(
                f"Round {row['round']:02d}"
                f" | CoalitionPower={row['coalition_power']:.1f}"
                f" | CoalitionShare={row['coalition_share']:.4f}"
                f" | Threshold={row['reaches_threshold']}"
            )

    print("\nDYNAMIC COALITION PASS")
