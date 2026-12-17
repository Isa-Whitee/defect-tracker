"""Tests for analyze.py, using a tiny dataset that can be checked by hand."""

import pytest

from analyze import (
    cycle_time_stats,
    defect_rate_by_line,
    filter_by_line,
    load_rows,
    parse_args,
    pareto,
    percentile,
)


def make_rows():
    """Eight parts on three lines. Expected answers are worked out below."""
    data = [
        ("P1", "A", "none", 10.0),
        ("P2", "A", "scratch", 20.0),
        ("P3", "B", "none", 30.0),
        ("P4", "B", "none", 40.0),
        ("P5", "B", "none", 50.0),
        ("P6", "B", "scratch", 60.0),
        ("P7", "C", "burr", 70.0),
        ("P8", "C", "none", 80.0),
    ]
    return [
        {"part_id": p, "line": line, "date": "2026-01-05",
         "defect_type": defect, "cycle_time_sec": t}
        for p, line, defect, t in data
    ]


def test_defect_rate_by_line():
    # A: 1 of 2 defective. B: 1 of 4. C: 1 of 2.
    assert defect_rate_by_line(make_rows()) == {"A": 50.0, "B": 25.0, "C": 50.0}


def test_pareto_orders_by_count_and_adds_up_to_100():
    # 3 defects: scratch 2 (2/3 = 66.7%), then burr 1 (3/3 = 100%).
    ranking = pareto(make_rows())
    assert [name for name, count, cum in ranking] == ["scratch", "burr"]
    assert [count for name, count, cum in ranking] == [2, 1]
    assert ranking[0][2] == pytest.approx(66.667, abs=0.001)
    assert ranking[-1][2] == pytest.approx(100.0)


def test_percentile_nearest_rank():
    # 95% of 20 values = 19, so p95 is the 19th smallest.
    assert percentile(list(range(1, 21)), 95) == 19
    # Input order should not matter: [5, 1, 3] sorts to [1, 3, 5].
    assert percentile([5, 1, 3], 50) == 3


def test_cycle_time_stats():
    # Times 10..80: average 45. 95% of 8 = 7.6, round up to 8, so p95 = 80.
    average, p95 = cycle_time_stats(make_rows())
    assert average == pytest.approx(45.0)
    assert p95 == 80.0


def test_load_rows_converts_cycle_time_to_number(tmp_path):
    csv_file = tmp_path / "mini.csv"
    csv_file.write_text(
        "part_id,line,date,defect_type,cycle_time_sec\n"
        "P1,A,2026-01-05,none,41.5\n"
    )
    rows = load_rows(csv_file)
    assert len(rows) == 1
    assert rows[0]["cycle_time_sec"] == 41.5


def test_filter_by_line_keeps_only_that_line():
    # Line B is P3, P4, P5 and P6.
    rows = filter_by_line(make_rows(), "B")
    assert [row["part_id"] for row in rows] == ["P3", "P4", "P5", "P6"]


def test_parse_args_defaults_and_options():
    defaults = parse_args([])
    assert defaults.line is None
    assert defaults.csv.name == "inspections.csv"

    chosen = parse_args(["--line", "C", "--csv", "other.csv"])
    assert chosen.line == "C"
    assert chosen.csv.name == "other.csv"
