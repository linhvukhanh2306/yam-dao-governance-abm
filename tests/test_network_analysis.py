
import pytest

from src.abm import create_agents
from src.delegation import Member
from src.network_analysis import analyze_delegation_network


def test_default_delegation_edges():
    members = create_agents()

    result = analyze_delegation_network(members)

    assert result["edges"] == [
        ("B", "A"),
        ("E", "C"),
    ]


def test_default_voting_power():
    members = create_agents()

    result = analyze_delegation_network(members)

    assert result["voting_power"] == {
        "A": 30.0,
        "B": 0.0,
        "C": 80.0,
        "D": 40.0,
        "E": 0.0,
    }


def test_top_power_holder():
    members = create_agents()

    result = analyze_delegation_network(members)

    assert result["top_delegate"] == "C"
    assert result["top_power_share"] == pytest.approx(
        80 / 150
    )


def test_power_conservation():
    members = create_agents()

    result = analyze_delegation_network(members)

    assert sum(
        result["voting_power"].values()
    ) == pytest.approx(150)

    assert sum(
        result["power_share"].values()
    ) == pytest.approx(1.0)


def test_many_delegate_to_one():
    members = {
        "A": Member("A", 10, "A"),
        "B": Member("B", 20, "D", "A"),
        "C": Member("C", 30, "D", "A"),
        "D": Member("D", 40, "D", "A"),
    }

    result = analyze_delegation_network(members)

    assert result["incoming_delegations"]["A"] == 3
    assert result["voting_power"]["A"] == 100
    assert result["top_power_share"] == 1.0


def test_no_delegation():
    members = {
        "A": Member("A", 10, "A"),
        "B": Member("B", 20, "A"),
    }

    result = analyze_delegation_network(members)

    assert result["edges"] == []
    assert result["incoming_delegations"] == {
        "A": 0,
        "B": 0,
    }


def test_inactive_keeps_power():
    members = {
        "A": Member("A", 100, "N"),
        "B": Member("B", 50, "A"),
    }

    result = analyze_delegation_network(members)

    assert result["voting_power"]["A"] == 100
    assert result["voting_power"]["B"] == 50


def test_empty_network():
    result = analyze_delegation_network({})

    assert result["edges"] == []
    assert result["voting_power"] == {}
    assert result["top_delegate"] is None
    assert result["top_power_share"] == 0.0
