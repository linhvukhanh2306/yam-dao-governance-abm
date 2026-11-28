
from dataclasses import dataclass
from typing import Dict, Set


@dataclass
class VotingResult:
    allocated_power: float
    votes_cast: float
    turnout: float
    participating_voters: int


def calculate_votes_cast(
    power: Dict[str, float],
    voters: Set[str],
) -> VotingResult:
    """
    Tính quyền biểu quyết được sử dụng.

    power:
        Quyền biểu quyết đã được phân bổ cho mỗi ví.

    voters:
        Tập địa chỉ thực sự tham gia bỏ phiếu.
    """

    allocated = sum(power.values())

    cast = sum(
        amount
        for address, amount in power.items()
        if address in voters
    )

    turnout = (
        cast / allocated
        if allocated > 0
        else 0.0
    )

    participating = sum(
        1 for address in voters
        if address in power and power[address] > 0
    )

    return VotingResult(
        allocated_power=allocated,
        votes_cast=cast,
        turnout=turnout,
        participating_voters=participating,
    )


if __name__ == "__main__":
    power = {
        "A": 0,
        "B": 150,
        "C": 30,
    }

    # Chỉ C thực sự bỏ phiếu.
    voters = {"C"}

    result = calculate_votes_cast(power, voters)

    print("=== VOTING ENGINE TEST ===")
    print("Allocated power:", result.allocated_power)
    print("Votes cast:", result.votes_cast)
    print("Turnout:", result.turnout)
    print("Participating voters:", result.participating_voters)

    assert result.allocated_power == 180
    assert result.votes_cast == 30
    assert result.turnout == 30 / 180
    assert result.participating_voters == 1

    print("VOTING ENGINE SELF-TEST PASS")
