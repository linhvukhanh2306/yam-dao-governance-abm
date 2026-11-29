
import numpy as np

from dataclasses import replace

from src.replicator_dynamics import (
    EvolutionConfig,
    replicator_rhs,
)

from src.ess_analysis import (
    find_equilibria,
    analyze_equilibrium,
)


def high_collusion_config():
    base = EvolutionConfig()

    return replace(
        base,
        collusion=replace(
            base.collusion,
            private_benefit=50.0,
        ),
    )


def test_baseline_equilibrium_count():
    assert len(find_equilibria()) == 3


def test_high_collusion_equilibrium_count():
    assert len(
        find_equilibria(high_collusion_config())
    ) == 5


def test_equilibrium_population_sum():
    for x in find_equilibria(high_collusion_config()):
        assert np.isclose(x.sum(), 1.0)


def test_equilibrium_non_negative():
    for x in find_equilibria(high_collusion_config()):
        assert np.all(x >= 0)


def test_equilibrium_derivative():
    config = high_collusion_config()

    for x in find_equilibria(config):
        assert np.allclose(
            replicator_rhs(0, x, config),
            0,
            atol=1e-8,
        )


def test_active_strict_ess():
    result = analyze_equilibrium(
        [1, 0, 0],
        EvolutionConfig(),
    )

    assert result["ess_status"] == "strict_ESS"
    assert result["nash"]


def test_collusion_baseline_not_ess():
    result = analyze_equilibrium(
        [0, 0, 1],
        EvolutionConfig(),
    )

    assert result["ess_status"] == "not_ESS"


def test_high_collusion_strict_ess():
    result = analyze_equilibrium(
        [0, 0, 1],
        high_collusion_config(),
    )

    assert result["ess_status"] == "strict_ESS"


def test_delegation_not_ess():
    result = analyze_equilibrium(
        [0, 1, 0],
        EvolutionConfig(),
    )

    assert result["nash"]
    assert result["ess_status"] == "not_ESS"
    assert result["stability"] == "inconclusive"


def test_mixed_equilibrium_unstable():
    config = high_collusion_config()

    mixed = [
        x for x in find_equilibria(config)
        if np.count_nonzero(x > 1e-8) > 1
    ]

    assert len(mixed) == 2

    for x in mixed:
        result = analyze_equilibrium(x, config)
        assert result["stability"] == "unstable"
