
import numpy as np
import pytest

from dataclasses import replace

from src.replicator_dynamics import (
    EvolutionConfig,
    calculate_evolution_payoffs,
    replicator_rhs,
    run_evolution,
)


def test_default_payoffs():
    payoffs = calculate_evolution_payoffs(
        [0.3, 0.4, 0.3]
    )
    assert np.allclose(payoffs, [6.6, 5.4, -0.9])


def test_population_derivative():
    shares = np.array([0.3, 0.4, 0.3])
    result = replicator_rhs(
        0, shares, EvolutionConfig()
    )
    assert np.isclose(result.sum(), 0)


def test_population_conservation():
    df = run_evolution()
    shares = df[["share_A", "share_D", "share_C"]]
    assert np.allclose(shares.sum(axis=1), 1.0)


def test_non_negative_shares():
    df = run_evolution()
    shares = df[["share_A", "share_D", "share_C"]]
    assert (shares.to_numpy() >= -1e-8).all()


def test_baseline():
    df = run_evolution()
    assert df.iloc[-1]["share_A"] > 0.99


def test_high_collusion_benefit():
    base = EvolutionConfig()

    config = replace(
        base,
        collusion=replace(
            base.collusion,
            private_benefit=50.0,
        ),
    )

    df = run_evolution(config=config)
    assert df.iloc[-1]["share_C"] > 0.99


def test_strong_penalty():
    base = EvolutionConfig()

    config = replace(
        base,
        collusion=replace(
            base.collusion,
            private_benefit=50.0,
            detection_probability=0.8,
            penalty=15.0,
        ),
    )

    df = run_evolution(config=config)
    assert df.iloc[-1]["share_A"] > 0.99


def test_invalid_initial_shares():
    with pytest.raises(ValueError):
        run_evolution(
            initial_shares=(0.5, 0.5, 0.5)
        )


def test_pure_strategy_equilibrium():
    config = EvolutionConfig()

    for shares in np.eye(3):
        result = replicator_rhs(0, shares, config)
        assert np.allclose(result, 0)


def test_observation_count():
    df = run_evolution(observations=101)
    assert len(df) == 101
