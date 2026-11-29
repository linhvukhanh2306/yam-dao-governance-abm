
from pathlib import Path

import numpy as np
import pandas as pd

from src.metrics import (
    calculate_gini,
    calculate_hhi,
)


ROOT = Path(__file__).resolve().parents[1]

SOURCE = (
    ROOT / "data/real/snapshot/yam.eth/votes.csv"
)


def initialize_voting_power(
    agents=100,
    distribution="uniform",
    total=10000.0,
    seed=42,
):
    if not isinstance(agents, int) or agents < 1:
        raise ValueError("Invalid agent count")

    if not np.isfinite(total) or total <= 0:
        raise ValueError("Invalid total voting power")

    rng = np.random.default_rng(seed)

    if distribution == "uniform":

        power = np.full(
            agents,
            total / agents,
        )

    elif distribution == "yam_reference":

        df = pd.read_csv(SOURCE)

        reference = df["vp"].to_numpy(
            dtype=float
        )

        if (
            len(reference) == 0
            or not np.isfinite(reference).all()
            or np.any(reference <= 0)
        ):
            raise ValueError(
                "Invalid reference voting power"
            )

        sampled = rng.choice(
            reference,
            size=agents,
            replace=True,
        )

        power = (
            sampled / sampled.sum() * total
        )

    else:
        raise ValueError(
            "Unknown distribution"
        )

    return power


def measure_power_distribution(power):

    values = np.asarray(
        power,
        dtype=float,
    )

    if (
        values.ndim != 1
        or len(values) == 0
        or not np.isfinite(values).all()
        or np.any(values < 0)
    ):
        raise ValueError(
            "Invalid voting power"
        )

    total = float(values.sum())

    return {
        "total_power": total,
        "gini": calculate_gini(values),
        "hhi": calculate_hhi(values),
        "top1_share": (
            float(values.max() / total)
            if total > 0 else None
        ),
    }


if __name__ == "__main__":

    for distribution in (
        "uniform",
        "yam_reference",
    ):

        power = initialize_voting_power(
            agents=100,
            distribution=distribution,
            seed=42,
        )

        metrics = measure_power_distribution(
            power
        )

        assert np.isclose(
            power.sum(), 10000
        )

        print("\nDistribution:", distribution)
        print("Agents:", len(power))

        for key, value in metrics.items():
            print(key, ":", value)

    print("\nVOTING POWER PASS")
