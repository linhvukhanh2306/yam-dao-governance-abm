
import pytest

from src.delegation import (
    Member,
    calculate_voting_power,
)
from src.metrics import calculate_gini, calculate_hhi


def test_equal_voting_power():
    members = {
        "A": Member("A", 10, "A"),
        "B": Member("B", 10, "A"),
        "C": Member("C", 10, "A"),
    }

    result = calculate_voting_power(members)

    assert result == {"A": 10, "B": 10, "C": 10}
    assert calculate_gini(list(result.values())) == pytest.approx(0)
    assert calculate_hhi(list(result.values())) == pytest.approx(1/3)


def test_transitive_delegation():
    members = {
        "A": Member("A", 10, "D", "B"),
        "B": Member("B", 20, "D", "C"),
        "C": Member("C", 30, "A"),
    }

    result = calculate_voting_power(members)

    assert result["C"] == 60
    assert sum(result.values()) == 60


def test_delegation_cycle():
    members = {
        "A": Member("A", 10, "D", "B"),
        "B": Member("B", 20, "D", "A"),
    }

    result = calculate_voting_power(members)

    assert sum(result.values()) == 0


def test_non_participation():
    members = {
        "A": Member("A", 10, "A"),
        "B": Member("B", 20, "N"),
    }

    result = calculate_voting_power(members)

    assert sum(result.values()) == 10


def test_invalid_hhi_without_votes():
    assert calculate_hhi([0, 0, 0]) is None


def test_invalid_negative_values():
    with pytest.raises(ValueError):
        calculate_gini([10, -5, 20])
