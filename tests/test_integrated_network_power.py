
import numpy as np
import networkx as nx
import pandas as pd

from src.integrated_network_power import (
    build_delegation_graph,
    run_integrated_simulation,
)


def test_delegation_acyclic():
    graph = build_delegation_graph(
        ["A", "D", "D", "C"],
        [(0, 1), (1, 2), (2, 3)],
        np.random.default_rng(42),
    )

    assert nx.is_directed_acyclic_graph(graph)


def test_only_delegators_create_edges():
    strategies = ["A", "D", "D", "C"]

    graph = build_delegation_graph(
        strategies,
        [(0, 1), (1, 2), (2, 3)],
        np.random.default_rng(42),
    )

    assert all(
        strategies[node] == "D"
        for node, target in graph.edges()
    )


def test_delegation_uses_network_edges():
    edges = [(0, 1), (1, 2), (2, 3)]

    graph = build_delegation_graph(
        ["A", "D", "D", "C"],
        edges,
        np.random.default_rng(42),
    )

    interaction = nx.Graph(edges)

    assert all(
        interaction.has_edge(u, v)
        for u, v in graph.edges()
    )


def test_power_conservation():
    df = run_integrated_simulation(rounds=20)

    assert np.allclose(
        df["total_power"], 10000
    )


def test_strategy_power_conservation():
    df = run_integrated_simulation(rounds=20)

    assert np.allclose(
        df[["power_A", "power_D", "power_C"]]
        .sum(axis=1),
        1.0,
    )


def test_observation_count():
    df = run_integrated_simulation(rounds=20)
    assert len(df) == 21


def test_metrics_range():
    df = run_integrated_simulation(rounds=20)

    for column in ["gini", "hhi", "top1_share"]:
        assert df[column].between(
            -1e-10, 1 + 1e-10
        ).all()


def test_yam_reference():
    df = run_integrated_simulation(
        rounds=20,
        distribution="yam_reference",
    )

    assert np.allclose(
        df["total_power"], 10000
    )

    assert (df["initial_gini"] > 0).all()


def test_reproducibility():
    first = run_integrated_simulation(
        rounds=10, seed=42
    )

    second = run_integrated_simulation(
        rounds=10, seed=42
    )

    pd.testing.assert_frame_equal(first, second)


def test_no_delegators():
    graph = build_delegation_graph(
        ["A", "A", "C"],
        [(0, 1), (1, 2)],
        np.random.default_rng(42),
    )

    assert graph.number_of_edges() == 0
