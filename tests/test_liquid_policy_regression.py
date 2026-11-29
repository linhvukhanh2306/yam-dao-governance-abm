import random
from math import isclose

from src.delegation import (
    Member,
    calculate_voting_power,
    resolve_voter,
)
from src.liquid_policy import apply_liquid_policy


def test_multilevel_delegation():
    members = {
        "A": Member("A", 10, "D"),
        "B": Member("B", 20, "D"),
        "C": Member("C", 30, "A"),
    }

    preferences = {
        "A": ["B"],
        "B": ["C"],
        "C": [],
    }

    links = apply_liquid_policy(members, preferences)
    power = calculate_voting_power(members)

    assert links == {"A": "B", "B": "C"}
    assert isclose(power["C"], 60.0)
    assert isclose(sum(power.values()), 60.0)


def test_invalid_cycle():
    members = {
        "A": Member("A", 10, "D"),
        "B": Member("B", 20, "D"),
    }

    preferences = {
        "A": ["B"],
        "B": ["A"],
    }

    links = apply_liquid_policy(members, preferences)
    power = calculate_voting_power(members)

    assert links == {}
    assert isclose(sum(power.values()), 0.0)


def test_large_network_without_active():
    n = 100
    names = [f"AG{i:03d}" for i in range(n)]
    leaders = names[::5]

    members = {
        name: Member(name, 100.0, "D")
        for name in names
    }

    preferences = {
        name: [x for x in leaders if x != name]
        for name in names
    }

    links = apply_liquid_policy(members, preferences)
    power = calculate_voting_power(members)

    assert links == {}
    assert isclose(sum(power.values()), 0.0)


def test_random_network_invariants():
    rng = random.Random(20261129)

    for _ in range(200):
        n = rng.randint(3, 12)
        names = [f"AG{i:02d}" for i in range(n)]

        members = {}
        preferences = {}

        for name in names:
            strategy = rng.choice(["A", "D", "N"])
            tokens = float(rng.randint(1, 100))

            members[name] = Member(
                name, tokens, strategy
            )

            candidates = [
                x for x in names if x != name
            ]

            rng.shuffle(candidates)
            preferences[name] = candidates

        links = apply_liquid_policy(
            members, preferences
        )

        power = calculate_voting_power(members)

        assert sum(power.values()) <= (
            sum(m.tokens for m in members.values())
            + 1e-9
        )

        for name, member in members.items():
            voter = resolve_voter(name, members)

            if voter is not None:
                assert voter in members
                assert members[voter].strategy == "A"

        for source, target in links.items():
            assert members[source].strategy == "D"
            assert target in members
            assert target != source