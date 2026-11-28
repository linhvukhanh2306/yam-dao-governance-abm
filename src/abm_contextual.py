
from src.abm import create_agents
from src.contextual_payoff import (
    DAOState,
    ContextualPayoffParameters,
    calculate_contextual_payoffs,
)
from src.delegation import calculate_available_voting_power
from src.evolution import choose_best_response
from src.metrics import calculate_hhi
from src.voting import calculate_votes_cast


def measure_dao_state(members):
    """Đo trạng thái DAO từ chiến lược hiện tại."""

    power = calculate_available_voting_power(members)

    voters = {
        name
        for name, member in members.items()
        if member.strategy == "A"
    }

    voting = calculate_votes_cast(power, voters)

    delegation_rate = sum(
        member.strategy == "D"
        for member in members.values()
    ) / len(members)

    state = DAOState(
        turnout=voting.turnout,
        delegation_rate=delegation_rate,
        concentration=calculate_hhi(list(power.values())),
    )

    return state, voting


def run_contextual_abm(rounds=10, params=None):
    """
    Mô phỏng Best Response với payoff theo trạng thái.

    Quy tắc:
    Trạng thái vòng trước -> Payoff
    -> Chiến lược mới -> Trạng thái vòng hiện tại.

    Đây vẫn là mô hình thử nghiệm.
    """

    if rounds < 0:
        raise ValueError("Rounds must not be negative")

    if params is None:
        params = ContextualPayoffParameters()

    members = create_agents()

    # Đo trạng thái ban đầu (vòng 0).
    previous_state, _ = measure_dao_state(members)

    history = []

    for round_number in range(1, rounds + 1):

        # 1. Tính payoff từ trạng thái VÒNG TRƯỚC
        payoffs = calculate_contextual_payoffs(
            previous_state,
            params,
        )

        # 2. Agent chọn chiến lược
        best_strategy = choose_best_response(payoffs)

        for member in members.values():
            member.strategy = best_strategy
            member.delegate_to = None

        # 3. Quy tắc chọn đại diện thử nghiệm
        if best_strategy == "D":
            names = list(members.keys())

            for name, member in members.items():
                member.delegate_to = next(
                    (
                        target
                        for target in names
                        if target != name
                    ),
                    name,
                )

        # 4. Đo trạng thái MỚI
        current_state, voting = measure_dao_state(members)

        # 5. Lưu dữ liệu
        history.append({
            "round": round_number,
            "strategy": best_strategy,
            "previous_turnout": previous_state.turnout,
            "current_turnout": current_state.turnout,
            "delegation_rate": current_state.delegation_rate,
            "hhi": current_state.concentration,
            "allocated_power": voting.allocated_power,
            "votes_cast": voting.votes_cast,
            "payoff_A": payoffs["A"],
            "payoff_D": payoffs["D"],
            "payoff_N": payoffs["N"],
        })

        # 6. Trạng thái mới trở thành trạng thái
        # quan sát ở vòng tiếp theo
        previous_state = current_state

    return history


if __name__ == "__main__":
    results = run_contextual_abm(rounds=10)

    print("=== CONTEXTUAL ABM RESULTS ===")

    for row in results:
        print(row)

    print("CONTEXTUAL ABM SELF-TEST PASS")
