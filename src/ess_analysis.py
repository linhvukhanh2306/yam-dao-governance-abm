
import numpy as np
import pandas as pd

from itertools import combinations
from dataclasses import replace
from pathlib import Path

from src.replicator_dynamics import (
    EvolutionConfig,
    calculate_evolution_payoffs,
    replicator_rhs,
)

STRATEGIES = ("A", "D", "C")
OUTPUT_DIR = Path("data/simulated")
TOL = 1e-8


def find_equilibria(config=None):
    if config is None:
        config = EvolutionConfig()

    intercept = calculate_evolution_payoffs(
        np.zeros(3), config
    )

    slopes = np.array([
        calculate_evolution_payoffs(
            np.eye(3)[i], config
        )[i] - intercept[i]
        for i in range(3)
    ])

    equilibria = []

    for size in range(1, 4):
        for support in combinations(range(3), size):

            matrix = np.zeros((size + 1, size + 1))
            rhs = np.zeros(size + 1)

            for j, i in enumerate(support):
                matrix[j, j] = slopes[i]
                matrix[j, -1] = -1
                rhs[j] = -intercept[i]

            matrix[-1, :size] = 1
            rhs[-1] = 1

            try:
                result = np.linalg.solve(matrix, rhs)
            except np.linalg.LinAlgError:
                raise ValueError(
                    "Degenerate payoff configuration"
                )

            if np.any(result[:size] <= TOL):
                continue

            shares = np.zeros(3)
            shares[list(support)] = result[:size]

            if np.allclose(
                replicator_rhs(0, shares, config),
                0,
                atol=TOL,
            ):
                equilibria.append(shares)

    return equilibria


def analyze_equilibrium(shares, config):
    x = np.asarray(shares, dtype=float)

    payoffs = calculate_evolution_payoffs(x, config)
    mean = np.dot(x, payoffs)

    support = np.where(x > TOL)[0]
    outsiders = np.where(x <= TOL)[0]

    invasion_rates = [
        payoffs[i] - mean
        for i in outsiders
    ]

    is_nash = all(
        rate <= TOL for rate in invasion_rates
    )

    strict_ess = (
        len(support) == 1
        and all(
            rate < -TOL
            for rate in invasion_rates
        )
    )

    # Jacobian on the population simplex.
    eps = 1e-6
    basis = np.array([
        [1.0, 0.0],
        [0.0, 1.0],
        [-1.0, -1.0],
    ])

    jacobian = np.zeros((2, 2))

    for j in range(2):
        delta = eps * basis[:, j]

        forward = replicator_rhs(
            0, x + delta, config
        )[:2]

        backward = replicator_rhs(
            0, x - delta, config
        )[:2]

        jacobian[:, j] = (
            forward - backward
        ) / (2 * eps)

    eigenvalues = np.linalg.eigvals(jacobian)
    max_real = float(np.max(eigenvalues.real))

    if max_real > TOL:
        stability = "unstable"
    elif max_real < -TOL:
        stability = "asymptotically_stable"
    else:
        stability = "inconclusive"

    if strict_ess:
        ess_status = "strict_ESS"

    elif not is_nash or stability == "unstable":
        ess_status = "not_ESS"

    else:
        ess_status = "not_determined"

        if len(support) == 1:
            resident = support[0]

            for mutant in outsiders:
                if abs(payoffs[mutant] - mean) <= TOL:

                    mutant_state = np.eye(3)[mutant]

                    mutant_payoffs = (
                        calculate_evolution_payoffs(
                            mutant_state, config
                        )
                    )

                    if (
                        mutant_payoffs[resident]
                        <= mutant_payoffs[mutant] + TOL
                    ):
                        ess_status = "not_ESS"
                        break

    return {
        "equilibrium": "+".join(
            STRATEGIES[i] for i in support
        ),
        "share_A": x[0],
        "share_D": x[1],
        "share_C": x[2],
        "mean_payoff": mean,
        "nash": is_nash,
        "ess_status": ess_status,
        "stability": stability,
        "max_eigenvalue_real": max_real,
    }


def run_ess_analysis():
    baseline = EvolutionConfig()

    scenarios = {
        "baseline": baseline,

        "high_collusion_benefit": replace(
            baseline,
            collusion=replace(
                baseline.collusion,
                private_benefit=50.0,
            ),
        ),

        "strong_penalty": replace(
            baseline,
            collusion=replace(
                baseline.collusion,
                private_benefit=50.0,
                detection_probability=0.8,
                penalty=15.0,
            ),
        ),
    }

    rows = []

    print("=== ESS ANALYSIS ===")

    for name, config in scenarios.items():

        print(f"\nScenario: {name}")

        equilibria = find_equilibria(config)

        for shares in equilibria:
            result = analyze_equilibrium(
                shares, config
            )

            rows.append({
                "scenario": name,
                **result,
            })

            print(
                result["equilibrium"],
                "| Nash:", result["nash"],
                "| ESS:", result["ess_status"],
                "| Stability:", result["stability"],
            )

    df = pd.DataFrame(rows)

    OUTPUT_DIR.mkdir(
        parents=True, exist_ok=True
    )

    output_file = (
        OUTPUT_DIR / "ess_analysis_results.csv"
    )

    df.to_csv(
        output_file,
        index=False,
        encoding="utf-8-sig",
    )

    print("\nEquilibria:", len(df))
    print("Saved:", output_file)
    print("ESS ANALYSIS PASS")

    return df


if __name__ == "__main__":
    run_ess_analysis()
