
import csv
import statistics
from pathlib import Path

from src.abm import ABMConfig, run_abm


OUTPUT_DIR = Path("data/simulated")


def run_experiments(
    repetitions=30,
    rounds=100,
    base_seed=42,
):
    """
    Chạy ABM nhiều lần với các seed khác nhau.

    Mục đích:
    Kiểm tra tính ổn định của mô hình ngẫu nhiên.
    """

    if repetitions <= 0 or rounds <= 0:
        raise ValueError(
            "Repetitions and rounds must be positive"
        )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    all_results = []
    summaries = []

    for run_id in range(repetitions):

        seed = base_seed + run_id

        config = ABMConfig(
            rounds=rounds,
            seed=seed,
            delegation_mode="direct",
        )

        history = run_abm(config)

        for row in history:
            all_results.append({
                "run_id": run_id + 1,
                "seed": seed,
                **row,
            })

        summaries.append({
            "run_id": run_id + 1,
            "seed": seed,
            "mean_turnout": statistics.mean(
                row["turnout"] for row in history
            ),
            "mean_gini": statistics.mean(
                row["gini"] for row in history
            ),
            "mean_hhi": statistics.mean(
                row["hhi"] for row in history
            ),
        })

    # Lưu kết quả từng vòng
    rounds_file = OUTPUT_DIR / "abm_rounds.csv"

    with rounds_file.open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=all_results[0].keys(),
        )
        writer.writeheader()
        writer.writerows(all_results)

    # Lưu kết quả trung bình mỗi lần chạy
    summary_file = OUTPUT_DIR / "abm_summary.csv"

    with summary_file.open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=summaries[0].keys(),
        )
        writer.writeheader()
        writer.writerows(summaries)

    mean_turnout = statistics.mean(
        row["mean_turnout"] for row in summaries
    )

    mean_hhi = statistics.mean(
        row["mean_hhi"] for row in summaries
    )

    mean_gini = statistics.mean(
        row["mean_gini"] for row in summaries
    )

    print("=== ABM EXPERIMENT SUMMARY ===")
    print("Repetitions:", repetitions)
    print("Rounds per run:", rounds)
    print("Total observations:", len(all_results))
    print("Mean turnout:", round(mean_turnout, 4))
    print("Mean Gini:", round(mean_gini, 4))
    print("Mean HHI:", round(mean_hhi, 4))
    print("Saved:", rounds_file)
    print("Saved:", summary_file)

    return all_results, summaries


if __name__ == "__main__":
    run_experiments(
        repetitions=30,
        rounds=100,
        base_seed=42,
    )
