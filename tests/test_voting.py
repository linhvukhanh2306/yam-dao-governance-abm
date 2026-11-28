
import pytest

from src.voting import calculate_votes_cast


def test_all_voters_participate():
    power = {"A": 100, "B": 50}

    result = calculate_votes_cast(
        power, {"A", "B"}
    )

    assert result.allocated_power == 150
    assert result.votes_cast == 150
    assert result.turnout == 1.0
    assert result.participating_voters == 2


def test_only_one_voter_participates():
    power = {"A": 100, "B": 50}

    result = calculate_votes_cast(
        power, {"A"}
    )

    assert result.votes_cast == 100
    assert result.turnout == pytest.approx(2 / 3)
    assert result.participating_voters == 1


def test_no_one_participates():
    power = {"A": 100, "B": 50}

    result = calculate_votes_cast(
        power, set()
    )

    assert result.votes_cast == 0
    assert result.turnout == 0
    assert result.allocated_power == 150


def test_delegated_power_not_used():
    # A đã ủy quyền cho B, nhưng B không bỏ phiếu.
    power = {"A": 0, "B": 150, "C": 30}

    result = calculate_votes_cast(
        power, {"C"}
    )

    assert result.allocated_power == 180
    assert result.votes_cast == 30
    assert result.participating_voters == 1


def test_zero_power():
    power = {"A": 0, "B": 0}

    result = calculate_votes_cast(
        power, {"A"}
    )

    assert result.allocated_power == 0
    assert result.votes_cast == 0
    assert result.turnout == 0
    assert result.participating_voters == 0


def test_unknown_voter():
    power = {"A": 100, "B": 50}

    result = calculate_votes_cast(
        power, {"UNKNOWN"}
    )

    assert result.votes_cast == 0
    assert result.participating_voters == 0
