"""Generate a synthetic manufacturing inspection dataset.

Every row is one inspected part. The numbers are made up, but they are
shaped to look like a real plant: each line has its own defect rate and
speed, a few defect types cause most of the problems, and a defective
part takes a little longer to make.

Run it with:  python3 generate_data.py
Output:       data/inspections.csv
"""

import csv
import random
from datetime import date, timedelta
from pathlib import Path

SEED = 42
NUM_PARTS = 2000
START_DATE = date(2026, 1, 5)
NUM_DAYS = 30
OUTPUT_PATH = Path("data") / "inspections.csv"

# Each line has its own chance of making a defective part and its own
# typical cycle time (mean and spread, in seconds).
LINES = {
    "A": {"defect_rate": 0.03, "mean_sec": 42.0, "sd_sec": 4.0},
    "B": {"defect_rate": 0.06, "mean_sec": 47.0, "sd_sec": 6.0},
    "C": {"defect_rate": 0.10, "mean_sec": 55.0, "sd_sec": 9.0},
}

# When a part is defective, these weights decide which defect it has.
# A few types dominate, which is what a Pareto chart should reveal.
DEFECT_WEIGHTS = {
    "scratch": 40,
    "dimensional": 25,
    "porosity": 15,
    "burr": 10,
    "crack": 6,
    "discoloration": 4,
}

COLUMNS = ["part_id", "line", "date", "defect_type", "cycle_time_sec"]


def make_row(rng, part_number):
    """Build one inspection record as a dictionary."""
    line = rng.choice(list(LINES))
    settings = LINES[line]

    day = START_DATE + timedelta(days=rng.randrange(NUM_DAYS))

    if rng.random() < settings["defect_rate"]:
        defect_type = rng.choices(
            list(DEFECT_WEIGHTS), weights=list(DEFECT_WEIGHTS.values())
        )[0]
    else:
        defect_type = "none"

    cycle_time = rng.gauss(settings["mean_sec"], settings["sd_sec"])
    if defect_type != "none":
        cycle_time *= 1.15
    cycle_time = max(cycle_time, 20.0)

    return {
        "part_id": f"P{part_number:05d}",
        "line": line,
        "date": day.isoformat(),
        "defect_type": defect_type,
        "cycle_time_sec": round(cycle_time, 1),
    }


def main():
    rng = random.Random(SEED)
    rows = [make_row(rng, n) for n in range(1, NUM_PARTS + 1)]
    rows.sort(key=lambda row: (row["date"], row["part_id"]))

    OUTPUT_PATH.parent.mkdir(exist_ok=True)
    with open(OUTPUT_PATH, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} rows to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
