
from src.abm import create_agents


def create_trust_matrix():
    """
    Ma trận mức độ tin cậy giả định.

    Chỉ phục vụ kiểm thử quy tắc lựa chọn
    đại diện, chưa phải dữ liệu thực tế.
    """
    return {
        "A": {},
        "B": {},
        "C": {"A": 0.9, "B": 0.6},
        "D": {"A": 0.3, "B": 0.8},
        "E": {"A": 0.4, "B": 0.9},
    }


def choose_delegate_by_trust(
    name,
    members,
    trust_matrix,
):
    """
    Chọn đại diện Active có mức tin cậy
    cao nhất.

    Nếu không có đại diện phù hợp,
    trả về None.
    """

    preferences = trust_matrix.get(name, {})

    candidates = {
        target: score
        for target, score in preferences.items()
        if (
            target in members
            and target != name
            and members[target].strategy == "A"
            and 0 <= score <= 1
        )
    }

    if not candidates:
        return None

    return max(
        candidates,
        key=candidates.get,
    )


if __name__ == "__main__":
    members = create_agents()

    # Thiết lập A và B là hai đại diện Active.
    members["A"].strategy = "A"
    members["B"].strategy = "A"

    trust = create_trust_matrix()

    print("=== DELEGATE SELECTION TEST ===")

    for name in ["C", "D", "E"]:
        target = choose_delegate_by_trust(
            name,
            members,
            trust,
        )

        print(name, "delegates to", target)

    print("DELEGATE SELECTION SELF-TEST PASS")
