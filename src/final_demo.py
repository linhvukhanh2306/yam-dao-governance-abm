from src.liquid_collusion import run_liquid_collusion

import csv
import json
from pathlib import Path

from src.feedback_abm import run_feedback_abm
from src.sequential_feedback import run_sequential_feedback


OUTPUT_DIR = Path("outputs/final_demo")


def state_key(row):
    return (
        tuple(sorted(row["strategies"].items())),
        tuple(sorted(row["delegation_links"])),
    )


def classify_behavior(history):
    if len(history) < 10:
        return "INSUFFICIENT"

    states = [state_key(row) for row in history]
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


def run_case(name, mode, policy, weight):
    if mode == "synchronous":
        history = run_feedback_abm(
            rounds=30,
            coalition_members={"A", "C"},
            delegation_policy=policy,
            collusion_weight=weight,
        )
    else:
        steps = run_sequential_feedback(
            sweeps=30,
            coalition_members={"A", "C"},
            delegation_policy=policy,
            collusion_weight=weight,
        )

        # Chỉ lấy trạng thái sau khi cả 5 Agent
        # đã được cập nhật một lượt.
        history = steps[4::5]

    if len(history) != 30:
        raise RuntimeError("Unexpected history length")

    final = history[-1]

    return {
        "name": name,
        "mode": mode,
        "policy": policy,
        "weight": weight,
        "behavior": classify_behavior(history),
        "final_turnout": final["effective_turnout"],
        "final_coalition_share": final[
            "effective_coalition_share"
        ],
        "zero_turnout_periods": sum(
            row["effective_turnout"] == 0
            for row in history
        ),
        "final_strategies": final["strategies"],
        "history": history,
    }


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    cases = [
        (
            "baseline_trust",
            "sequential",
            "trust",
            0.0,
        ),
        (
            "voter_apathy",
            "sequential",
            "trust",
            2.0,
        ),
        (
            "coalition_cycle",
            "synchronous",
            "first_active",
            2.0,
        ),
    ]

    summaries = []
    rows = []

    print("\n=== DAO GOVERNANCE FINAL DEMO ===")

    for name, mode, policy, weight in cases:
        result = run_case(
            name=name,
            mode=mode,
            policy=policy,
            weight=weight,
        )

        summaries.append({
            key: value
            for key, value in result.items()
            if key != "history"
        })

        print("\nScenario:", name)
        print("Update mode:", mode)
        print("Delegation policy:", policy)
        print("Collusion weight:", weight)
        print("Behavior:", result["behavior"])
        print(
            "Final effective turnout:",
            round(result["final_turnout"], 4),
        )
        print(
            "Final effective coalition share:",
            round(result["final_coalition_share"], 4),
        )
        print(
            "Zero-turnout periods:",
            result["zero_turnout_periods"],
        )
        print(
            "Final strategies:",
            result["final_strategies"],
        )

        for period, row in enumerate(
            result["history"], start=1
        ):
            rows.append({
                "scenario": name,
                "period": period,
                "mode": mode,
                "policy": policy,
                "weight": weight,
                "effective_turnout": row[
                    "effective_turnout"
                ],
                "effective_coalition_share": row[
                    "effective_coalition_share"
                ],
                "allocated_coalition_share": row[
                    "coalition_share"
                ],
                "collusion_advantage": row[
                    "collusion_advantage"
                ],
                "strategies": json.dumps(
                    row["strategies"],
                    ensure_ascii=False,
                ),
            })

    csv_path = OUTPUT_DIR / "demo_history.csv"

    with csv_path.open(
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

    json_path = OUTPUT_DIR / "demo_summary.json"

    with json_path.open(
        "w",
        encoding="utf-8",
    ) as f:
        json.dump(
            {
                "model": "DAO governance ABM prototype",
                "agent_count": 5,
                "coalition_members": ["A", "C"],
                "periods_per_scenario": 30,
                "scenarios": summaries,
                "limitations": [
                    "Synthetic five-agent model",
                    "Illustrative payoff parameters",
                    "Predefined coalition membership",
                    "No empirically identified collusion",
                    "Fixed update order within each run",
                    "Not a live blockchain deployment",
                ],
            },
            f,
            indent=4,
            ensure_ascii=False,
        )

    assert len(rows) == 90


    # Liquid Delegation demonstration
    print("\n=== LIQUID DELEGATION DEMO ===")

    liquid_history = run_liquid_collusion(
        rounds=10,
        coalition_members={"A", "C"},
        threshold=0.5,
    )

    for row in liquid_history:
        print(
            f"Round {row['round']:02d}"
            f" | Turnout={row['turnout']:.4f}"
            f" | HHI={row['hhi']:.4f}"
            f" | Coalition={row['coalition_share']:.4f}"
            f" | CollusionAdv={row['collusion_advantage']:.2f}"
        )

    print("LIQUID DEMO PASS")

    print("\n=== DEMO OUTPUT ===")
    print("Total scenarios:", len(summaries))
    print("Total observations:", len(rows))
    print("CSV:", csv_path)
    print("JSON:", json_path)
    print("FINAL DAO DEMO PASS")


if __name__ == "__main__":
    main()
