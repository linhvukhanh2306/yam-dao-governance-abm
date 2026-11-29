
import numpy as np
import networkx as nx
import pandas as pd
import pytest

from src.network_voting_power import (
    initialize_voting_power,
    measure_power_distribution,
)

from src.network_delegation import (
    calculate_effective_power,
)

from src.network_power_simulation import (
    run_power_simulation,
)


def test_uniform_distribution():
    power = initialize_voting_power()
    assert len(power) == 100
    assert np.allclose(power, 100)


def test_yam_distribution():
    power = initialize_voting_power(
        distribution="yam_reference"
    )
    assert len(power) == 100
    assert np.isclose(power.sum(), 10000)


def test_uniform_metrics():
    power = initialize_voting_power()
    metrics = measure_power_distribution(power)

    assert np.isclose(metrics["gini"], 0)
    assert np.isclose(metrics["hhi"], 0.01)
    assert np.isclose(metrics["top1_share"], 0.01)


def test_transitive_delegation():
    graph = nx.DiGraph()
    graph.add_nodes_from(range(3))
    graph.add_edges_from([(0, 1), (1, 2)])

    result = calculate_effective_power(
        graph, [100, 200, 300]
    )

    assert np.allclose(result, [0, 0, 600])


def test_delegation_cycle():
    graph = nx.DiGraph()
    graph.add_edges_from([(0, 1), (1, 0)])

    with pytest.raises(ValueError):
        calculate_effective_power(
            graph, [100, 200]
        )


def test_multiple_delegation_targets():
    graph = nx.DiGraph()
    graph.add_nodes_from(range(3))
    graph.add_edges_from([(0, 1), (0, 2)])

    with pytest.raises(ValueError):
        calculate_effective_power(
            graph, [100, 200, 300]
        )


def test_power_conservation():
    df = run_power_simulation(rounds=20)
    assert np.allclose(df["total_power"], 10000)


def test_metrics_range():
    df = run_power_simulation(rounds=20)

    for column in ["gini", "hhi", "top1_share"]:
        assert df[column].between(
            -1e-10, 1 + 1e-10
        ).all()


def test_observation_count():
    df = run_power_simulation(rounds=20)
    assert len(df) == 21


def test_no_delegation():
    df = run_power_simulation(
        rounds=20,
        delegation_rate=0,
    )

    assert np.allclose(df["hhi"], 0.01)
    assert (df["delegation_edges"] == 0).all()


def test_reproducibility():
    first = run_power_simulation(
        rounds=10, seed=42
    )

    second = run_power_simulation(
        rounds=10, seed=42
    )

    pd.testing.assert_frame_equal(first, second)


def test_invalid_delegation_rate():
    with pytest.raises(ValueError):
        run_power_simulation(
            delegation_rate=1.5
        )
