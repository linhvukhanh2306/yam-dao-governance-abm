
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


def run_power_simulation(
    agents=100,
    rounds=1000,
    seed=42,
    distribution="uniform",
    delegation_rate=0.4,
):

    if not 0 <= delegation_rate <= 1:
        raise ValueError("Invalid delegation rate")

    rng = np.random.default_rng(seed)

    initial_power = initialize_voting_power(
        agents=agents,
        distribution=distribution,
        seed=seed,
    )

    history = run_dynamic_network(
        agents=agents,
        rounds=rounds,
        seed=seed,
    )

    rows = []

    for row in history.to_dict("records"):

        graph = nx.DiGraph()
        graph.add_nodes_from(range(agents))

        order = rng.permutation(agents)

        count = min(
            int(agents * delegation_rate),
            agents - 1,
        )

        for index in range(count):

            source = int(order[index])

            target = int(
                rng.choice(order[index + 1:])
            )

            graph.add_edge(source, target)

        effective = calculate_effective_power(
            graph,
            initial_power,
        )

        metrics = measure_power_distribution(
            effective
        )

        initial_metrics = (
            measure_power_distribution(initial_power)
        )

        rows.append({
            **row,
            "distribution": distribution,
            "delegation_rate": delegation_rate,
            "delegation_edges": graph.number_of_edges(),
            "initial_gini": initial_metrics["gini"],
            "initial_hhi": initial_metrics["hhi"],
            "initial_top1": initial_metrics["top1_share"],
            "total_power": metrics["total_power"],
            "gini": metrics["gini"],
            "hhi": metrics["hhi"],
            "top1_share": metrics["top1_share"],
        })

    return pd.DataFrame(rows)


def run_experiments():

    results = []

    for distribution in (
        "uniform",
        "yam_reference",
    ):

        for rate in (0.0, 0.4):

            df = run_power_simulation(
                distribution=distribution,
                delegation_rate=rate,
            )

            scenario = f"{distribution}_{rate}"

            df.insert(0, "scenario", scenario)

            results.append(df)

            print("\nScenario:", scenario)
            print("Observations:", len(df))
            print("Mean Gini:", df["gini"].mean())
            print("Mean HHI:", df["hhi"].mean())
            print("Mean Top1:", df["top1_share"].mean())

            assert np.allclose(
                df["total_power"], 10000
            )

    output = pd.concat(
        results,
        ignore_index=True,
    )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    path = OUTPUT_DIR / "network_power_results.csv"

    output.to_csv(
        path,
        index=False,
        encoding="utf-8-sig",
    )

    print("\nTotal observations:", len(output))
    print("Saved:", path)
    print("NETWORK POWER PASS")

    return output


if __name__ == "__main__":
    run_experiments()
