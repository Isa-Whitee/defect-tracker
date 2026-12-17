# Defect and Cycle-Time Tracker

A small Python tool that reads manufacturing inspection records and reports:

- **Defect rate per production line**: which line makes the most defective parts
- **Pareto ranking of defect types**: which few causes account for most defects
- **Average and 95th-percentile (p95) cycle time**: typical speed and the slow tail

All data is synthetic. `generate_data.py` creates it from a fixed random seed, so no real company data is used and every run gives the same results.

![Pareto chart of defect types](docs/pareto.png)

## Sample output

```
$ python analyze.py
Parts inspected: 2000

Defect rate by line
  Line A:   2.5%
  Line B:   6.1%
  Line C:  10.3%

Pareto ranking of defect types
  scratch         49   cumulative  38.0%
  dimensional     37   cumulative  66.7%
  porosity        21   cumulative  82.9%
  burr            10   cumulative  90.7%
  crack            8   cumulative  96.9%
  discoloration    4   cumulative 100.0%

Cycle time
  Average: 48.6 s
  p95:     65.1 s
```

In this dataset, Line C has four times the defect rate of Line A, and the top three defect types (scratch, dimensional, porosity) make up about 83% of all defects.

## Setup

Requires Python 3. Tested with Python 3.15 on macOS.

```bash
git clone https://github.com/Isa-Whitee/defect-tracker.git
cd defect-tracker
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python generate_data.py   # writes data/inspections.csv (2000 parts)
python analyze.py         # prints the report above
python chart.py           # saves the Pareto chart to docs/pareto.png
```

### Options

```bash
python analyze.py --line C            # report on Line C only
python analyze.py --csv my_data.csv   # read a different inspection file
python analyze.py --help              # list all options
```

For example, `--line C` shows that Line C alone has a 10.3% defect rate and a p95 cycle time of 70.9 s, compared with 65.1 s for the whole plant.

## Tests

```bash
pytest
```

The tests in `tests/test_analyze.py` run each calculation on an eight-part dataset whose expected answers are worked out by hand in the comments. They also check the line filter and the command-line options.

## Project layout

| File | Purpose |
|---|---|
| `generate_data.py` | Creates the synthetic inspection CSV |
| `analyze.py` | Calculates and prints defect rates, the Pareto ranking and cycle-time stats, with `--line` and `--csv` options |
| `chart.py` | Draws the Pareto chart with matplotlib |
| `tests/test_analyze.py` | pytest tests for the calculations |
| `requirements.txt` | Pinned library versions (matplotlib, pytest) |

## Data format

Each row of `data/inspections.csv` is one inspected part:

| Column | Example | Meaning |
|---|---|---|
| `part_id` | `P00049` | Unique part ID |
| `line` | `A` | Production line (A, B or C) |
| `date` | `2026-01-05` | Inspection date |
| `defect_type` | `scratch` | Defect found, or `none` if the part passed |
| `cycle_time_sec` | `40.0` | Seconds to produce the part |

## How the numbers are calculated

- **Defect rate** = defective parts on a line / all parts on that line × 100.
- **Pareto ranking** sorts defect types by count and adds a running (cumulative) percent of all defects.
- **p95** uses the nearest-rank method: sort the times and take the value at position ⌈0.95 × n⌉, so 95% of parts finished at or under it.
