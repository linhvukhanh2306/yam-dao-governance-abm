
import pytest

from src.abm import create_agents
from src.delegate_selection import (
    choose_delegate_by_trust,
    create_trust_matrix,
)


def setup_active_representatives():
    members = create_agents()

    members["A"].strategy = "A"
    members["B"].strategy = "A"

    return members


def test_agent_c_chooses_a():
    members = setup_active_representatives()
    trust = create_trust_matrix()

    result = choose_delegate_by_trust(
        "C", members, trust
    )

    assert result == "A"


def test_agent_d_chooses_b():
    members = setup_active_representatives()
    trust = create_trust_matrix()

    result = choose_delegate_by_trust(
        "D", members, trust
    )

    assert result == "B"


def test_agent_e_chooses_b():
    members = setup_active_representatives()
    trust = create_trust_matrix()

    result = choose_delegate_by_trust(
        "E", members, trust
    )

    assert result == "B"


def test_no_active_representative():
    members = create_agents()

    for member in members.values():
        member.strategy = "N"

    result = choose_delegate_by_trust(
        "C",
        members,
        create_trust_matrix(),
    )

    assert result is None


def test_unknown_representative():
    members = setup_active_representatives()

    trust = {
        "C": {"UNKNOWN": 0.9}
    }

    result = choose_delegate_by_trust(
        "C", members, trust
    )

    assert result is None


def test_cannot_delegate_to_self():
    members = setup_active_representatives()

    trust = {
        "C": {"C": 1.0, "A": 0.8}
    }

    result = choose_delegate_by_trust(
        "C", members, trust
    )

    assert result == "A"


def test_highest_trust_wins():
    members = setup_active_representatives()

    trust = {
        "C": {"A": 0.6, "B": 0.95}
    }

    result = choose_delegate_by_trust(
        "C", members, trust
    )

    assert result == "B"


def test_invalid_trust_score_is_excluded():
    members = setup_active_representatives()

    trust = {
        "C": {"A": 1.5, "B": 0.7}
    }

    result = choose_delegate_by_trust(
        "C", members, trust
    )

    assert result == "B"


def test_no_preferences():
    members = setup_active_representatives()

    result = choose_delegate_by_trust(
        "C",
        members,
        {},
    )

    assert result is None
