
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd

from src.dynamic_network_simulation import (
    run_dynamic_network,
)

from src.network_voting_power import (
    initialize_voting_power,
    measure_power_distribution,
)

from src.network_delegation import (
    calculate_effective_power,
)

OUTPUT_DIR = Path("data/simulated")


def build_delegation_graph(
    strategies,
    network_edges,
    rng,
):
    agents = len(strategies)

    interaction = nx.Graph()
    interaction.add_nodes_from(range(agents))
    interaction.add_edges_from(network_edges)

    delegation = nx.DiGraph()
    delegation.add_nodes_from(range(agents))

    order = rng.permutation(agents)

    rank = {
        int(node): index
        for index, node in enumerate(order)
    }

    for node in order:
        node = int(node)

        if strategies[node] != "D":
            continue

        candidates = [
            peer
            for peer in interaction.neighbors(node)
            if rank[peer] > rank[node]
        ]

        if candidates:
            target = int(rng.choice(candidates))
            delegation.add_edge(node, target)

    return delegation


def run_integrated_simulation(
    agents=100,
    rounds=1000,
    seed=42,
    distribution="uniform",
    config=None,
):
    rng = np.random.default_rng(seed)

    initial_power = initialize_voting_power(
        agents=agents,
        distribution=distribution,
        seed=seed,
    )

    initial_metrics = measure_power_distribution(
        initial_power
    )

    history = run_dynamic_network(
        agents=agents,
        rounds=rounds,
        seed=seed,
        config=config,
        record_states=True,
    )

    rows = []

    for row in history.to_dict("records"):

        strategies = np.asarray(
            row.pop("agent_strategies")
        )

        network_edges = row.pop(
            "network_edges"
        )

        graph = build_delegation_graph(
            strategies,
            network_edges,
            rng,
        )

        effective = calculate_effective_power(
            graph,
            initial_power,
        )

        metrics = measure_power_distribution(
            effective
        )

        total = effective.sum()

        rows.append({
            **row,
            "distribution": distribution,
            "delegation_edges": graph.number_of_edges(),
            "initial_gini": initial_metrics["gini"],
            "initial_hhi": initial_metrics["hhi"],
            "total_power": total,
            "gini": metrics["gini"],
            "hhi": metrics["hhi"],
            "top1_share": metrics["top1_share"],
            "power_A": effective[strategies == "A"].sum() / total,
            "power_D": effective[strategies == "D"].sum() / total,
            "power_C": effective[strategies == "C"].sum() / total,
        })

    return pd.DataFrame(rows)


def run_experiments():

    results = []

    for distribution in (
        "uniform",
        "yam_reference",
    ):

        df = run_integrated_simulation(
            distribution=distribution
        )

        results.append(df)

        assert np.allclose(
            df["total_power"], 10000
        )

        assert np.allclose(
            df[
                ["power_A", "power_D", "power_C"]
            ].sum(axis=1),
            1.0,
        )

        print("\nDistribution:", distribution)
        print("Observations:", len(df))
        print("Initial HHI:", df["initial_hhi"].iloc[0])
        print("Final HHI:", df["hhi"].iloc[-1])
        print("Mean HHI:", df["hhi"].mean())
        print("Mean Gini:", df["gini"].mean())
        print("Mean Top1:", df["top1_share"].mean())

    output = pd.concat(
        results,
        ignore_index=True,
    )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    path = OUTPUT_DIR / "integrated_network_power.csv"

    output.to_csv(
        path,
        index=False,
        encoding="utf-8-sig",
    )

    print("\nTotal observations:", len(output))
    print("Saved:", path)
    print("INTEGRATED NETWORK POWER PASS")

    return output


if __name__ == "__main__":
    run_experiments()
