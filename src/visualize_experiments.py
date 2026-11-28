
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


DATA_DIR = Path("data/simulated")
OUTPUT_DIR = Path("outputs/figures")


def visualize_experiments():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    rounds_file = DATA_DIR / "abm_rounds.csv"
    summary_file = DATA_DIR / "abm_summary.csv"

    rounds = pd.read_csv(rounds_file)
    summary = pd.read_csv(summary_file)

    # Biểu đồ 1: Turnout trung bình theo vòng
    turnout_by_round = (
        rounds.groupby("round")["turnout"]
        .agg(["mean", "std"])
        .fillna(0)
    )

    fig, ax = plt.subplots(figsize=(10, 5))

    ax.plot(
        turnout_by_round.index,
        turnout_by_round["mean"],
        linewidth=2,
        label="Mean turnout",
    )

    ax.fill_between(
        turnout_by_round.index,
        (
            turnout_by_round["mean"]
            - turnout_by_round["std"]
        ).clip(lower=0),
        (
            turnout_by_round["mean"]
            + turnout_by_round["std"]
        ).clip(upper=1),
        alpha=0.2,
        label="Mean +/- 1 SD",
    )

    ax.set_title("Voter Turnout Across ABM Rounds")
    ax.set_xlabel("Simulation Round")
    ax.set_ylabel("Turnout")
    ax.set_ylim(0, 1)
    ax.grid(alpha=0.3)
    ax.legend()

    fig.tight_layout()
    fig.savefig(
        OUTPUT_DIR / "turnout_over_time.png",
        dpi=200,
    )
    plt.close(fig)

    # Biểu đồ 2: Phân phối Turnout trung bình
    fig, ax = plt.subplots(figsize=(9, 5))

    ax.hist(
        summary["mean_turnout"],
        bins=10,
        edgecolor="black",
    )

    ax.set_title("Distribution of Mean Turnout")
    ax.set_xlabel("Mean Turnout per Run")
    ax.set_ylabel("Number of Runs")
    ax.grid(axis="y", alpha=0.3)

    fig.tight_layout()
    fig.savefig(
        OUTPUT_DIR / "turnout_distribution.png",
        dpi=200,
    )
    plt.close(fig)

    # Biểu đồ 3: Gini và HHI trung bình theo vòng
    concentration = (
        rounds.groupby("round")[["gini", "hhi"]]
        .mean()
    )

    fig, ax = plt.subplots(figsize=(10, 5))

    ax.plot(
        concentration.index,
        concentration["gini"],
        label="Gini",
        linewidth=2,
    )

    ax.plot(
        concentration.index,
        concentration["hhi"],
        label="HHI",
        linewidth=2,
    )

    ax.set_title("Voting Power Concentration")
    ax.set_xlabel("Simulation Round")
    ax.set_ylabel("Concentration Index")
    ax.set_ylim(0, 1)
    ax.grid(alpha=0.3)
    ax.legend()

    fig.tight_layout()
    fig.savefig(
        OUTPUT_DIR / "concentration_over_time.png",
        dpi=200,
    )
    plt.close(fig)

    print("=== VISUALIZATION COMPLETE ===")
    print("Total observations:", len(rounds))
    print("Total runs:", len(summary))
    print("Saved:", OUTPUT_DIR / "turnout_over_time.png")
    print("Saved:", OUTPUT_DIR / "turnout_distribution.png")
    print("Saved:", OUTPUT_DIR / "concentration_over_time.png")


if __name__ == "__main__":
    visualize_experiments()
