
import numpy as np


def calculate_gini(values):
    """Gini của một phân bổ không âm."""
    x = np.asarray(values, dtype=float)

    if x.ndim != 1 or len(x) == 0:
        raise ValueError("Expected a non-empty 1D array")

    if not np.all(np.isfinite(x)) or np.any(x < 0):
        raise ValueError("Values must be finite and non-negative")

    if x.sum() == 0:
        return 0.0

    x = np.sort(x)
    n = len(x)

    gini = (
        2 * np.sum(np.arange(1, n + 1) * x)
        / (n * x.sum())
        - (n + 1) / n
    )

    return float(gini)


def calculate_hhi(values):
    """HHI của quyền biểu quyết hợp lệ."""
    x = np.asarray(values, dtype=float)

    if x.ndim != 1 or len(x) == 0:
        raise ValueError("Expected a non-empty 1D array")

    if not np.all(np.isfinite(x)) or np.any(x < 0):
        raise ValueError("Values must be finite and non-negative")

    total = x.sum()

    if total == 0:
        return None  # Không có phiếu hợp lệ

    shares = x / total
    return float(np.sum(shares ** 2))
