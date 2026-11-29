
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd

from src.replicator_dynamics import (
    EvolutionConfig,
    calculate_evolution_payoffs,
)


OUTPUT_DIR = Path("data/simulated")
STRATEGIES = ("A", "D", "C")


def run_dynamic_network(
    agents=100,
    rounds=1000,
    seed=42,
    config=None,
    record_states=False,
):
    if agents < 3:
        raise ValueError("At least 3 agents required")

    if rounds < 0:
        raise ValueError("Invalid rounds")

    if config is None:
        config = EvolutionConfig()

    rng = np.random.default_rng(seed)

    graph = nx.watts_strogatz_graph(
        n=agents,
        k=4 if agents >= 5 else 2,
        p=0.1,
        seed=seed,
    )

    strategies = rng.choice(
        STRATEGIES,
        size=agents,
        p=[0.3, 0.4, 0.3],
    )

    history = []

    for step in range(rounds + 1):

        shares = np.array([
            np.mean(strategies == strategy)
            for strategy in STRATEGIES
        ])

        payoffs = calculate_evolution_payoffs(
            shares,
            config,
        )

        history.append({
            "round": step,
            "agents": agents,
            "share_A": shares[0],
            "share_D": shares[1],
            "share_C": shares[2],
            "payoff_A": payoffs[0],
            "payoff_D": payoffs[1],
            "payoff_C": payoffs[2],
            "nodes": graph.number_of_nodes(),
            "edges": graph.number_of_edges(),
            "density": nx.density(graph),
            "clustering": nx.average_clustering(graph),
            "components": nx.number_connected_components(
                graph
            ),
        })

        if record_states:
            history[-1]["agent_strategies"] = (
                strategies.tolist()
            )

            history[-1]["network_edges"] = [
                (int(u), int(v))
                for u, v in graph.edges()
            ]

        if step == rounds:
            break
        

        # Synchronous strategy update.
        next_strategies = strategies.copy()

        for node in graph.nodes():

            neighbors = list(graph.neighbors(node))

            if not neighbors:
                continue

            peer = rng.choice(neighbors)

            current_index = STRATEGIES.index(
                strategies[node]
            )

            peer_index = STRATEGIES.index(
                strategies[peer]
            )

            difference = (
                payoffs[peer_index]
                - payoffs[current_index]
            )

            probability = 1 / (
                1 + np.exp(
                    -np.clip(difference, -60, 60)
                )
            )

            if rng.random() < probability:
                next_strategies[node] = strategies[peer]

        strategies = next_strategies

        # Random network rewiring.
        # Independent of voting power and strategy.
        if rng.random() < 0.1:

            edges = list(graph.edges())

            if edges:
                u, v = edges[
                    rng.integers(len(edges))
                ]

                candidates = [
                    node for node in graph.nodes()
                    if node != u
                    and not graph.has_edge(u, node)
                ]

                if candidates:
                    target = rng.choice(candidates)

                    graph.remove_edge(u, v)
                    graph.add_edge(u, target)

    return pd.DataFrame(history)


def run_experiment():

    results = run_dynamic_network(
        agents=100,
        rounds=1000,
        seed=42,
    )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    output = (
        OUTPUT_DIR
        / "dynamic_network_results.csv"
    )

    results.to_csv(
        output,
        index=False,
        encoding="utf-8-sig",
    )

    print("=== DYNAMIC NETWORK SIMULATION ===")
    print("Agents:", 100)
    print("Rounds:", 1000)
    print("Observations:", len(results))

    print("\nInitial:")
    print(results.iloc[0].to_dict())

    print("\nFinal:")
    print(results.iloc[-1].to_dict())

    print("\nSaved:", output)
    print("DYNAMIC NETWORK PASS")

    return results


if __name__ == "__main__":
    run_experiment()
