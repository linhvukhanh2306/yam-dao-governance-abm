
import networkx as nx
import numpy as np

from src.network_voting_power import (
    measure_power_distribution,
)


def resolve_delegation(graph, node):

    visited = set()
    current = node

    while True:

        if current in visited:
            return None

        visited.add(current)

        targets = list(
            graph.successors(current)
        )

        if len(targets) == 0:
            return current

        if len(targets) > 1:
            raise ValueError(
                "Multiple delegation targets"
            )

        current = targets[0]


def calculate_effective_power(
    graph,
    initial_power,
):

    power = np.asarray(
        initial_power, dtype=float
    )

    if (
        power.ndim != 1
        or not np.isfinite(power).all()
        or np.any(power < 0)
    ):
        raise ValueError("Invalid voting power")

    if not graph.is_directed():
        raise ValueError("Directed graph required")

    if set(graph.nodes()) != set(range(len(power))):
        raise ValueError("Invalid graph nodes")

    if not nx.is_directed_acyclic_graph(graph):
        raise ValueError("Delegation cycle detected")

    effective = np.zeros(len(power))

    for node in graph.nodes():

        target = resolve_delegation(
            graph, node
        )

        if target is None:
            raise ValueError(
                "Unresolved delegation"
            )

        effective[target] += power[node]

    if not np.isclose(
        effective.sum(),
        power.sum(),
        rtol=1e-10,
        atol=1e-8,
    ):
        raise RuntimeError(
            "Voting power conservation failed"
        )

    return effective


if __name__ == "__main__":

    graph = nx.DiGraph()

    graph.add_nodes_from(range(5))

    graph.add_edges_from([
        (0, 1),
        (1, 2),
        (3, 4),
    ])

    initial = np.array([
        100, 200, 300, 400, 500
    ], dtype=float)

    effective = calculate_effective_power(
        graph, initial
    )

    assert np.allclose(
        effective,
        [0, 0, 600, 0, 900],
    )

    print("Initial power:", initial)
    print("Effective power:", effective)

    print("\nInitial metrics:")
    print(measure_power_distribution(initial))

    print("\nEffective metrics:")
    print(measure_power_distribution(effective))

    print("\nDELEGATION PASS")
