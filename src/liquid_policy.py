
from src.delegation import (
    Member,
    calculate_voting_power,
)


def apply_liquid_policy(members, preferences):
    """
    Xay dung mang luoi Liquid Delegation nhieu cap.

    Nguyen tac:
    - Chon dai dien theo thu tu uu tien.
    - Moi duong phai ket thuc tai Agent Active.
    - Khong cho phep vong lap.
    - Khong ghi nho ket qua that bai tam thoi.
    - Xu ly Agent theo thu tu ten de tai lap ket qua.
    """

    # Xoa cac quan he uy quyen cu.
    for member in members.values():
        member.delegate_to = None

    # Precompute nodes that can reach an Active agent.
    # Only Delegate agents can forward voting power.
    reverse_edges = {name: [] for name in members}

    for source, member in members.items():
        if member.strategy != "D":
            continue

        for target in preferences.get(source, []):
            if target in members and target != source:
                reverse_edges[target].append(source)

    reachable = {
        name for name, member in members.items()
        if member.strategy == "A"
    }

    stack = list(reachable)

    while stack:
        target = stack.pop()

        for source in reverse_edges[target]:
            if source not in reachable:
                reachable.add(source)
                stack.append(source)

    # Keep the existing preference-based search.
    accepted = {}

    def find_path(name, visiting):
        """
        Tim mot duong hop le den Agent Active.

        Chi tra ve danh sach canh de xet.
        Khong thay doi mang luoi khi dang tim.
        """

        if name in visiting:
            return None

        if name not in members:
            return None

        member = members[name]

        # No valid delegation path can end at Active.
        if name not in reachable:
            return None

        if member.strategy == "A":
            return []

        if member.strategy == "N":
            return None

        if member.strategy != "D":
            raise ValueError(
                f"Invalid strategy: {member.strategy}"
            )

        next_visiting = visiting | {name}

        # Neu da co dai dien duoc chap nhan,
        # giu nguyen lua chon do.
        if name in accepted:
            target = accepted[name]

            remaining_path = find_path(
                target,
                next_visiting,
            )

            if remaining_path is None:
                return None

            return [(name, target)] + remaining_path

        # Thu tung dai dien theo danh sach uu tien.
        for target in preferences.get(name, []):
            if target not in members:
                continue

            if target == name:
                continue

            remaining_path = find_path(
                target,
                next_visiting,
            )

            if remaining_path is not None:
                return (
                    [(name, target)]
                    + remaining_path
                )

        return None

    # Sap xep ten de ket qua khong phu thuoc
    # thu tu chen Agent vao dictionary.
    for name in sorted(members):
        member = members[name]

        if member.strategy != "D":
            continue

        if name in accepted:
            continue

        path = find_path(name, set())

        if path is None:
            continue

        # Chi chap nhan cac canh sau khi
        # toan bo duong di da duoc xac minh.
        for source, target in path:
            if source not in accepted:
                accepted[source] = target

    # Cap nhat ket qua vao cac Agent.
    for source, target in accepted.items():
        members[source].delegate_to = target

    return {
        name: members[name].delegate_to
        for name in sorted(members)
        if members[name].delegate_to is not None
    }


if __name__ == "__main__":
    members = {
        "A": Member("A", 10, "A"),
        "B": Member("B", 20, "A"),
        "C": Member("C", 30, "D"),
        "D": Member("D", 40, "D"),
        "E": Member("E", 50, "D"),
    }

    preferences = {
        "C": ["A", "B"],
        "D": ["B", "A"],
        "E": ["D", "B"],
    }

    links = apply_liquid_policy(
        members,
        preferences,
    )

    power = calculate_voting_power(members)

    print("=== LIQUID DELEGATION POLICY ===")
    print("Links:", links)
    print("Voting power:", power)
    print("Total votes:", sum(power.values()))

    assert links == {
        "C": "A",
        "D": "B",
        "E": "D",
    }

    assert power["A"] == 40
    assert power["B"] == 110
    assert sum(power.values()) == 150

    print("LIQUID POLICY PASS")
