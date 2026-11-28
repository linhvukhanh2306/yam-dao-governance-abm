
from dataclasses import dataclass
from typing import Optional
from src.metrics import calculate_gini, calculate_hhi
@dataclass
class Member:
    name: str
    tokens: float
    strategy: str
    delegate_to: Optional[str] = None

def resolve_voter(member_id, members):
    """
    Tìm người cuối cùng thực sự biểu quyết.
    Trả về None nếu không có phiếu hợp lệ.
    """
    visited = set()
    current = member_id

    while True:
        if current in visited:
            return None  # Phát hiện vòng lặp ủy quyền

        visited.add(current)
        member = members[current]

        if member.strategy == "A":
            return current

        if member.strategy == "N":
            return None

        if member.strategy != "D":
            raise ValueError("Chiến lược không hợp lệ")

        target = member.delegate_to

        if target not in members:
            return None

        current = target

def calculate_voting_power(members):
    power = {name: 0.0 for name in members}

    for name, member in members.items():
        voter = resolve_voter(name, members)

        if voter is not None:
            power[voter] += member.tokens

    return power

if __name__ == "__main__":
    members = {
        "A": Member("A", 10, "D", "D"),
        "B": Member("B", 20, "D", "D"),
        "C": Member("C", 30, "D", "D"),
        "D": Member("D", 40, "D", "E"),
        "E": Member("E", 50, "A"),
        "F": Member("F", 25, "N"),
    }

    result = calculate_voting_power(members)
    initial_power = [m.tokens for m in members.values()]
    effective_power = list(result.values())

    print("\nCHI SO TAP TRUNG QUYEN LUC")
    print(f"Gini ban dau: {calculate_gini(initial_power):.4f}")
    print(f"Gini sau uy quyen: {calculate_gini(effective_power):.4f}")
    print(f"HHI sau uy quyen: {calculate_hhi(effective_power):.4f}")

    total_tokens = sum(m.tokens for m in members.values())
    valid_votes = sum(result.values())

    print("QUYEN BIEU QUYET HIEU DUNG:")
    for name, value in result.items():
        print(f"{name}: {value:g}")

    print(f"Tong quyen ban dau: {total_tokens:g}")
    print(f"Tong phieu hop le: {valid_votes:g}")

    assert total_tokens == 175
    assert valid_votes == 150
    assert result["E"] == 150

    print("SELF-TEST PASS")