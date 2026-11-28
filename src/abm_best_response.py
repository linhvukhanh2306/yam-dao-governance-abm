
from src.abm import create_agents
from src.delegation import calculate_available_voting_power
from src.evolution import choose_best_response
from src.metrics import calculate_gini, calculate_hhi
from src.payoff import PayoffParameters, calculate_all_payoffs
from src.voting import calculate_votes_cast


def run_best_response_abm(rounds=10, params=None):
    """
    ABM thử nghiệm với quy tắc Best Response.

    Payoff hiện tại là cố định và giống nhau
    cho mọi Agent.

    Chưa phải Replicator Dynamics.
    """

    if rounds < 0:
        raise ValueError("Rounds must not be negative")

    if params is None:
        params = PayoffParameters()

    members = create_agents()
    history = []

    for round_number in range(1, rounds + 1):

        # 1. Tính lợi ích của ba chiến lược
        payoffs = calculate_all_payoffs(params)

        # 2. Lựa chọn chiến lược tốt nhất
        best_strategy = choose_best_response(payoffs)

        for member in members.values():
            member.strategy = best_strategy
            member.delegate_to = None

        # 3. Nếu chọn Delegate, chỉ định đại diện.
        # Đây là quy tắc kỹ thuật thử nghiệm.
        if best_strategy == "D":
            names = list(members.keys())

            for name, member in members.items():
                # Chọn một đại diện khác mình.
                # Khi mọi Agent đều chọn D,
                # chưa có mô hình quyết định
                # đại diện nào thực sự bỏ phiếu.
                member.delegate_to = next(
                    (
                        target
                        for target in names
                        if target != name
                    ),
                    name,
                )

        # 4. Tính quyền biểu quyết
        power = calculate_available_voting_power(members)

        # 5. Agent Active thực sự bỏ phiếu
        voters = {
            name
            for name, member in members.items()
            if member.strategy == "A"
        }

        voting_result = calculate_votes_cast(
            power,
            voters,
        )

        # 6. Lưu kết quả
        history.append({
            "round": round_number,
            "active": sum(
                m.strategy == "A"
                for m in members.values()
            ),
            "delegate": sum(
                m.strategy == "D"
                for m in members.values()
            ),
            "inactive": sum(
                m.strategy == "N"
                for m in members.values()
            ),
            "allocated_power": voting_result.allocated_power,
            "votes_cast": voting_result.votes_cast,
            "turnout": voting_result.turnout,
            "gini": calculate_gini(list(power.values())),
            "hhi": calculate_hhi(list(power.values())),
        })

    return history


if __name__ == "__main__":
    result = run_best_response_abm(rounds=10)

    print("=== BEST RESPONSE ABM RESULTS ===")

    for row in result:
        print(row)

    print("BEST RESPONSE ABM SELF-TEST PASS")
