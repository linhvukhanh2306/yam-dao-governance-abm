from pathlib import Path
import numpy as np
import pandas as pd

from src.delegation import Member
from src.heterogeneous_payoff import AgentProfile
from src.liquid_abm import run_liquid_abm


SOURCE = Path("data/real/snapshot/yam.eth/votes.csv")
REFERENCE = Path(
    "data/simulated/yam_experiment/"
    "yam_multiseed_robustness.csv"
)

N = 100
ROUNDS = 30
TOTAL = 10000.0
SEEDS = range(20261129, 20261159)

names = [f"AG{i:03d}" for i in range(N)]
leaders = names[::5]

profiles = {
    name: AgentProfile(
        name,
        1.0 + i % 9,
        0.5 + i % 5 * 0.5,
    )
    for i, name in enumerate(names)
}

preferences = {
    name: [x for x in leaders if x != name]
    for name in names
}


def make_members(tokens):
    return {
        name: Member(
            name,
            float(tokens[i]),
            "A" if i % 5 == 0 else (
                "N" if i % 5 == 4 else "D"
            ),
        )
        for i, name in enumerate(names)
    }


def run_case(seed, scenario, tokens):
    history = run_liquid_abm(
        rounds=ROUNDS,
        members=make_members(tokens),
        profiles=profiles,
        preferences=preferences,
    )

    assert len(history) == ROUNDS

    for row in history:
        assert 0 <= row["turnout"] <= 1
        assert (
            row["votes_cast"]
            <= row["total_tokens"] + 1e-7
        )

    last = history[-1]

    power = np.array(
        list(last["voting_power"].values()),
        dtype=float,
    )

    cast = power.sum()
    x = np.sort(tokens)

    gini = (
        2 * np.dot(np.arange(1, N + 1), x)
        / (N * x.sum())
        - (N + 1) / N
    )

    signatures = [
        (
            tuple(sorted(r["strategies"].items())),
            tuple(sorted(r["delegation_links"].items())),
        )
        for r in history
    ]

    stable_round = next(
        (
            i + 1
            for i in range(len(signatures))
            if all(
                s == signatures[i]
                for s in signatures[i:]
            )
        ),
        None,
    )

    return {
        "seed": seed,
        "scenario": scenario,
        "initial_gini": float(gini),
        "turnout": last["turnout"],
        "hhi": last["hhi"],
        "top1": (
            float(power.max() / cast)
            if cast > 0 else np.nan
        ),
        "active": last["active"],
        "delegate": last["delegate"],
        "zero_rounds": sum(
            r["turnout"] == 0
            for r in history
        ),
        "stable_round": stable_round,
    }


def main():
    print("=== YAM EXPERIMENT REPRODUCTION ===")

    assert SOURCE.exists(), "Snapshot source missing"
    assert REFERENCE.exists(), "Reference CSV missing"

    vp = pd.read_csv(SOURCE)["vp"].to_numpy(float)

    assert len(vp) == 21
    assert np.all(np.isfinite(vp))
    assert np.all(vp > 0)

    uniform = np.full(N, TOTAL / N)
    rows = []

    for index, seed in enumerate(SEEDS, start=1):
        rng = np.random.default_rng(seed)

        sampled = rng.choice(
            vp, N, replace=True
        )

        yam = sampled / sampled.sum() * TOTAL

        rows.append(
            run_case(seed, "UNIFORM", uniform)
        )

        rows.append(
            run_case(seed, "YAM_REFERENCE", yam)
        )

        print(
            f"Seed {index:02d}/30 reproduced",
            flush=True,
        )

    actual = pd.DataFrame(rows)
    expected = pd.read_csv(REFERENCE)

    assert len(actual) == len(expected) == 60
    assert list(actual.columns) == list(expected.columns)

    pd.testing.assert_frame_equal(
        actual.reset_index(drop=True),
        expected.reset_index(drop=True),
        check_exact=False,
        rtol=1e-10,
        atol=1e-10,
        check_dtype=False,
    )

    print("\nRecords verified:", len(actual))
    print("Seeds verified:", 30)
    print("Reference file:", REFERENCE)
    print("ALL 60 RECORDS MATCH")
    print("YAM EXPERIMENT REPRODUCTION PASS")


if __name__ == "__main__":
    main()