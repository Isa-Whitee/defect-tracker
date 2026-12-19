# Defect Tracker

A little Python tool that chews through factory inspection records and tells you:

- **Which line makes the most bad parts** (defect rate per line)
- **Which defects matter most** (a Pareto ranking, where a few causes usually make up most of the problems)
- **How long parts take** (average cycle time, plus the p95 for the slow ones)

The data's all fake. `generate_data.py` makes it from a fixed seed, so you get the same numbers every time.

![Pareto chart of defect types](docs/pareto.png)

## What it spits out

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

So Line C is making four times as many bad parts as Line A, and scratches, dimensional issues and porosity
are about 83% of all defects.

## Getting it running

You just need Python 3.

```bash
git clone https://github.com/Isa-Whitee/defect-tracker.git
cd defect-tracker
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Then:

```bash
python generate_data.py   # makes data/inspections.csv (2000 parts)
python analyze.py         # prints the report
python chart.py           # saves the chart to docs/pareto.png
```

A few options:

```bash
python analyze.py --line C            # just Line C
python analyze.py --csv my_data.csv   # use your own file
python analyze.py --help              # see everything
```

## Tests

```bash
pytest
```

The tests use a tiny eight-part dataset where the answers are worked out by hand.

## Your own data

If you want to use `--csv`, each row is one part with these columns:

| Column | Example | What it is |
|---|---|---|
| `part_id` | `P00049` | Part ID |
| `line` | `A` | Production line |
| `date` | `2026-01-05` | Inspection date |
| `defect_type` | `scratch` | The defect, or `none` if it passed |
| `cycle_time_sec` | `40.0` | Seconds it took to make |

## How the math works

- **Defect rate** is bad parts on a line ÷ all parts on that line.
- **Pareto** sorts defects by count and keeps a running total percent.
- **p95** sorts the times and grabs the one at spot ⌈0.95 × n⌉, so 95% of parts were that fast or faster.
