
import pytest

from src.delegation import (
    Member,
    calculate_direct_voting_power,
)


def test_direct_does_not_forward_received_votes():
    """A -> B -> C: quyền của A dừng ở B."""
    members = {
        "A": Member("A", 10, "D", "B"),
        "B": Member("B", 20, "D", "C"),
        "C": Member("C", 30, "A"),
    }

    result = calculate_direct_voting_power(members)

    assert result["A"] == 0
    assert result["B"] == 10
    assert result["C"] == 50


def test_self_delegation():
    """A -> A vẫn giữ quyền cho A."""
    members = {
        "A": Member("A", 100, "D", "A"),
    }

    result = calculate_direct_voting_power(members)

    assert result["A"] == 100


def test_multiple_delegators():
    """Hai ví cùng ủy quyền cho một đại diện."""
    members = {
        "A": Member("A", 10, "D", "C"),
        "B": Member("B", 20, "D", "C"),
        "C": Member("C", 30, "A"),
    }

    result = calculate_direct_voting_power(members)

    assert result["C"] == 60
    assert sum(result.values()) == 60


def test_non_participation():
    """Ví N không tạo phiếu hợp lệ trong mô hình."""
    members = {
        "A": Member("A", 10, "A"),
        "B": Member("B", 20, "N"),
    }

    result = calculate_direct_voting_power(members)

    assert result["A"] == 10
    assert result["B"] == 0


def test_invalid_delegate():
    """Không phân bổ quyền tới địa chỉ không tồn tại."""
    members = {
        "A": Member("A", 10, "D", "UNKNOWN"),
    }

    result = calculate_direct_voting_power(members)

    assert sum(result.values()) == 0


def test_invalid_strategy():
    """Chiến lược không hợp lệ phải báo lỗi."""
    members = {
        "A": Member("A", 10, "INVALID"),
    }

    with pytest.raises(ValueError):
        calculate_direct_voting_power(members)
