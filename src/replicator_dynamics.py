
import numpy as np
import pandas as pd

from dataclasses import dataclass, replace
from pathlib import Path
from scipy.integrate import solve_ivp

from src.contextual_payoff import ContextualPayoffParameters
from src.collusion import (
    CollusionParameters,
    calculate_collusion_payoffs,
)


STRATEGIES = ("A", "D", "C")
OUTPUT_DIR = Path("data/simulated")


@dataclass(frozen=True)
class EvolutionConfig:
    contextual: ContextualPayoffParameters = (
        ContextualPayoffParameters()
    )
    collusion: CollusionParameters = CollusionParameters()


def calculate_evolution_payoffs(shares, config=None):
    """Tinh payoff cua ba chien luoc A, D, C."""

    if config is None:
        config = EvolutionConfig()

    x_a, x_d, x_c = shares

    contextual = config.contextual
    collusion = config.collusion

    payoff_a = (
        contextual.active_base
        + contextual.turnout_weight * x_a
    )

    payoff_d = (
        contextual.delegate_base
        + contextual.delegation_weight * x_d
    )

    success_probability = (
        collusion.success_probability
        * np.clip(x_c, 0.0, 1.0)
    )

    effective_params = replace(
        collusion,
        success_probability=success_probability,
    )

    payoff_c = calculate_collusion_payoffs(
        effective_params
    )["collude"]

    return np.array([
        payoff_a,
        payoff_d,
        payoff_c,
    ])


def replicator_rhs(t, shares, config):
    """He phuong trinh Replicator Dynamics."""

    payoffs = calculate_evolution_payoffs(
        shares,
        config,
    )

    mean_payoff = np.dot(shares, payoffs)

    return shares * (payoffs - mean_payoff)


def run_evolution(
    initial_shares=(0.3, 0.4, 0.3),
    duration=100,
    observations=1001,
    config=None,
):
    """Giai he phuong trinh bang SciPy."""

    if config is None:
        config = EvolutionConfig()

    shares = np.asarray(initial_shares, dtype=float)

    if shares.shape != (3,):
        raise ValueError("Expected three strategies")

    if not np.all(np.isfinite(shares)):
        raise ValueError("Shares must be finite")

    if np.any(shares < 0):
        raise ValueError("Shares must be non-negative")

    if not np.isclose(
        shares.sum(), 1.0, atol=1e-9, rtol=0
    ):
        raise ValueError("Shares must sum to 1")

    if not np.isfinite(duration) or duration <= 0:
        raise ValueError("Duration must be positive")

    if not isinstance(observations, int) or observations < 2:
        raise ValueError("At least two observations required")

    time_points = np.linspace(
        0,
        duration,
        observations,
    )

    solution = solve_ivp(
        fun=replicator_rhs,
        t_span=(0, duration),
        y0=shares,
        t_eval=time_points,
        args=(config,),
        method="RK45",
        rtol=1e-9,
        atol=1e-11,
    )

    if not solution.success:
        raise RuntimeError(solution.message)

    if not np.all(np.isfinite(solution.y)):
        raise RuntimeError("Non-finite solution")

    if np.min(solution.y) < -1e-8:
        raise RuntimeError("Negative strategy shares")

    if not np.allclose(
        solution.y.sum(axis=0), 1.0,
        atol=1e-8, rtol=0
    ):
        raise RuntimeError("Population conservation failed")

    history = []

    for index, t in enumerate(solution.t):

        current = solution.y[:, index]

        payoffs = calculate_evolution_payoffs(
            current,
            config,
        )

        history.append({
            "time": t,
            "share_A": current[0],
            "share_D": current[1],
            "share_C": current[2],
            "payoff_A": payoffs[0],
            "payoff_D": payoffs[1],
            "payoff_C": payoffs[2],
            "mean_payoff": np.dot(current, payoffs),
        })

    return pd.DataFrame(history)


def run_experiments():
    """So sanh ba kich ban nghien cuu."""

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

    results = []

    print("=== EVOLUTIONARY GAME EXPERIMENTS ===")

    for name, config in scenarios.items():

        df = run_evolution(config=config)

        df.insert(0, "scenario", name)

        results.append(df)

        final = df.iloc[-1]

        print(f"\nScenario: {name}")

        for strategy in STRATEGIES:
            print(
                f"{strategy}: "
                f"{final[f'share_{strategy}']:.6f}"
            )

        dominant = max(
            STRATEGIES,
            key=lambda s: final[f"share_{s}"],
        )

        print("Dominant strategy:", dominant)

    output = pd.concat(
        results,
        ignore_index=True,
    )

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_file = (
        OUTPUT_DIR
        / "replicator_dynamics_results.csv"
    )

    output.to_csv(
        output_file,
        index=False,
        encoding="utf-8-sig",
    )

    print("\nObservations:", len(output))
    print("Saved:", output_file)
    print("REPLICATOR DYNAMICS PASS")

    return output


if __name__ == "__main__":
    run_experiments()
