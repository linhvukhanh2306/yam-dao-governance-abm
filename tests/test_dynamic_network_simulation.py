
import numpy as np
import pandas as pd

from src.dynamic_network_simulation import (
    run_dynamic_network,
)


def test_observation_count():
    df = run_dynamic_network(rounds=10)
    assert len(df) == 11


def test_agent_count():
    df = run_dynamic_network(rounds=10)
    assert (df["nodes"] == 100).all()


def test_population_conservation():
    df = run_dynamic_network(rounds=10)

    shares = df[
        ["share_A", "share_D", "share_C"]
    ]

    assert np.allclose(
        shares.sum(axis=1), 1
    )


def test_non_negative_shares():
    df = run_dynamic_network(rounds=10)

    assert (
        df[["share_A", "share_D", "share_C"]]
        >= 0
    ).all().all()


def test_edge_conservation():
    df = run_dynamic_network(rounds=50)

    assert df["edges"].nunique() == 1


def test_density_range():
    df = run_dynamic_network(rounds=10)

    assert df["density"].between(0, 1).all()


def test_clustering_range():
    df = run_dynamic_network(rounds=10)

    assert df["clustering"].between(0, 1).all()


def test_reproducibility():
    first = run_dynamic_network(
        rounds=10, seed=42
    )

    second = run_dynamic_network(
        rounds=10, seed=42
    )

    pd.testing.assert_frame_equal(
        first, second
    )
