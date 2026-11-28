
import pytest

from src.coalition import (
    CoalitionConfig,
    analyze_coalition,
)


def test_default_coalition():
    power = {
        "A": 40,
        "B": 110,
        "C": 0,
    }

    result = analyze_coalition(
        power,
        {"A", "B"},
    )

    assert result["total_power"] == 150
    assert result["coalition_power"] == 150
    assert result["coalition_share"] == pytest.approx(1.0)
    assert result["reaches_threshold"] is True


def test_single_member_controls_majority():
    power = {"A": 40, "B": 110}

    result = analyze_coalition(
        power,
        {"B"},
    )

    assert result["coalition_share"] == pytest.approx(
        110 / 150
    )
    assert result["reaches_threshold"] is True


def test_coalition_below_threshold():
    power = {"A": 40, "B": 110}

    result = analyze_coalition(
        power,
        {"A"},
    )

    assert result["coalition_share"] == pytest.approx(
        40 / 150
    )
    assert result["reaches_threshold"] is False


def test_custom_threshold():
    power = {"A": 40, "B": 110}

    result = analyze_coalition(
        power,
        {"B"},
        CoalitionConfig(threshold=0.8),
    )

    assert result["reaches_threshold"] is False


def test_exact_threshold():
    power = {"A": 50, "B": 50}

    result = analyze_coalition(
        power,
        {"A"},
        CoalitionConfig(threshold=0.5),
    )

    assert result["reaches_threshold"] is True


def test_empty_coalition():
    power = {"A": 40, "B": 110}

    result = analyze_coalition(
        power,
        set(),
    )

    assert result["coalition_power"] == 0
    assert result["coalition_share"] == 0
    assert result["reaches_threshold"] is False


def test_zero_total_power():
    power = {"A": 0, "B": 0}

    result = analyze_coalition(
        power,
        {"A", "B"},
    )

    assert result["total_power"] == 0
    assert result["coalition_share"] == 0
    assert result["reaches_threshold"] is False


def test_unknown_coalition_member():
    power = {"A": 40, "B": 110}

    with pytest.raises(ValueError):
        analyze_coalition(
            power,
            {"UNKNOWN"},
        )


@pytest.mark.parametrize(
    "threshold",
    [-0.1, 0.0, 1.1],
)
def test_invalid_threshold(threshold):
    power = {"A": 40, "B": 110}

    with pytest.raises(ValueError):
        analyze_coalition(
            power,
            {"A"},
            CoalitionConfig(threshold=threshold),
        )


def test_negative_voting_power():
    power = {"A": -10, "B": 110}

    with pytest.raises(ValueError):
        analyze_coalition(
            power,
            {"A"},
        )
