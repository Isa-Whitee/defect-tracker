"""Report defect rate by line, a Pareto ranking of defects, and cycle time.

Run it with:  python3 analyze.py
Input:        data/inspections.csv (make it with generate_data.py)
"""

import csv
import math
from collections import Counter
from pathlib import Path

CSV_PATH = Path("data") / "inspections.csv"


def load_rows(path):
    """Read the CSV into a list of dictionaries, one per part."""
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    for row in rows:
        row["cycle_time_sec"] = float(row["cycle_time_sec"])
    return rows


def defect_rate_by_line(rows):
    """Return {line: percent of parts on that line that were defective}."""
    totals = Counter(row["line"] for row in rows)
    defects = Counter(row["line"] for row in rows if row["defect_type"] != "none")
    return {line: 100 * defects[line] / totals[line] for line in sorted(totals)}


def pareto(rows):
    """Return (defect_type, count, cumulative percent), most common first."""
    counts = Counter(row["defect_type"] for row in rows if row["defect_type"] != "none")
    total = sum(counts.values())
    ranking = []
    running = 0
    for defect_type, count in counts.most_common():
        running += count
        ranking.append((defect_type, count, 100 * running / total))
    return ranking


def percentile(values, pct):
    """Nearest-rank percentile: the smallest value with pct% of data at or below it."""
    ordered = sorted(values)
    rank = math.ceil(pct / 100 * len(ordered))
    return ordered[rank - 1]


def cycle_time_stats(rows):
    """Return (average, p95) cycle time in seconds."""
    times = [row["cycle_time_sec"] for row in rows]
    return sum(times) / len(times), percentile(times, 95)


def main():
    rows = load_rows(CSV_PATH)
    print(f"Parts inspected: {len(rows)}\n")

    print("Defect rate by line")
    for line, rate in defect_rate_by_line(rows).items():
        print(f"  Line {line}: {rate:5.1f}%")

    print("\nPareto ranking of defect types")
    for defect_type, count, cumulative in pareto(rows):
        print(f"  {defect_type:<14}{count:>4}   cumulative {cumulative:5.1f}%")

    average, p95 = cycle_time_stats(rows)
    print("\nCycle time")
    print(f"  Average: {average:.1f} s")
    print(f"  p95:     {p95:.1f} s")


if __name__ == "__main__":
    main()
