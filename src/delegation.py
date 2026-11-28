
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

def calculate_direct_voting_power(members):
    """
    Mô hình ủy quyền trực tiếp một cấp.

    A: Tự biểu quyết.
    D: Chỉ định người nhận quyền trực tiếp.
    N: Không tạo phiếu hợp lệ trong mô hình.

    Không tự động chuyển tiếp A -> B -> C.
    """

    power = {name: 0.0 for name in members}

    for name, member in members.items():
        if member.strategy == "A":
            power[name] += member.tokens

        elif member.strategy == "N":
            continue

        elif member.strategy == "D":
            target = member.delegate_to

            if target is None or target not in members:
                continue

            # Tự ủy quyền = tự giữ quyền biểu quyết.
            if target == name:
                power[name] += member.tokens

            else:
                # Chuyển quyền của người ủy quyền
                # đến đúng địa chỉ được chỉ định.
                # Không đi tiếp qua đại diện của target.
                power[target] += member.tokens

        else:
            raise ValueError(
                f"Invalid strategy: {member.strategy}"
            )

    return power


def calculate_available_voting_power(members):
    """
    Tính quyền biểu quyết có thể sử dụng theo cơ chế
    ủy quyền trực tiếp một cấp.

    A: Giữ quyền ở chính mình.
    D: Phân bổ quyền cho địa chỉ được chỉ định.
    N: Giữ quyền ở chính mình nhưng chưa bỏ phiếu.

    Hàm không quyết định ai thực sự đi bỏ phiếu.
    """

    power = {name: 0.0 for name in members}

    for name, member in members.items():
        if member.tokens < 0:
            raise ValueError("Token balance cannot be negative")

        if member.strategy in ("A", "N"):
            power[name] += member.tokens

        elif member.strategy == "D":
            target = member.delegate_to

            if target is None or target not in members:
                # Giả định của mô hình: không có đại diện
                # hợp lệ thì quyền vẫn thuộc về chính mình.
                power[name] += member.tokens
            else:
                power[target] += member.tokens

        else:
            raise ValueError(
                f"Invalid strategy: {member.strategy}"
            )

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