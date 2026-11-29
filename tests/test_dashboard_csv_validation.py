from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest


CSV_PATH = (
    "outputs/experiments/"
    "yam_multiseed_robustness.csv"
)


def run_dashboard_with_data(tmp_path, rows):
    source = Path("app.py").read_text(
        encoding="utf-8-sig"
    )

    assert source.count(CSV_PATH) == 1

    csv_file = tmp_path / "experiment.csv"
    pd.DataFrame(rows).to_csv(
        csv_file,
        index=False,
    )

    app_file = tmp_path / "app.py"
    app_file.write_text(
        source.replace(
            CSV_PATH,
            csv_file.as_posix(),
            1,
        ),
        encoding="utf-8",
    )

    return AppTest.from_file(
        str(app_file),
        default_timeout=30,
    ).run()


def sample_rows():
    return [
        {
            "seed": 1,
            "scenario": "UNIFORM",
            "initial_gini": 0.0,
            "turnout": 1.0,
            "hhi": 0.4132,
            "top1": 0.64,
            "active": 37,
            "delegate": 63,
        },
        {
            "seed": 1,
            "scenario": "YAM_REFERENCE",
            "initial_gini": 0.93,
            "turnout": 1.0,
            "hhi": 0.46,
            "top1": 0.62,
            "active": 37,
            "delegate": 63,
        },
    ]


def assert_invalid_hhi_warning(app):
    assert not app.exception, [
        str(error) for error in app.exception
    ]

    assert len(app.tabs) == 5

    warnings = [
        str(item.value)
        for item in app.warning
    ]

    assert any(
        "Invalid experiment data" in message
        and "hhi" in message
        for message in warnings
    ), warnings


def test_dashboard_rejects_invalid_hhi(tmp_path):
    rows = sample_rows()
    rows[1]["hhi"] = "invalid"

    app = run_dashboard_with_data(
        tmp_path,
        rows,
    )

    assert_invalid_hhi_warning(app)


def test_dashboard_rejects_missing_hhi(tmp_path):
    rows = sample_rows()

    for row in rows:
        del row["hhi"]

    app = run_dashboard_with_data(
        tmp_path,
        rows,
    )

    assert_invalid_hhi_warning(app)
