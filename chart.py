"""Draw a Pareto chart of defect types and save it as docs/pareto.png.

Run it with:  python3 chart.py
Input:        data/inspections.csv (make it with generate_data.py)
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from analyze import CSV_PATH, load_rows, pareto

OUTPUT_PATH = Path("docs") / "pareto.png"


def draw_pareto(ranking, output_path):
    """Bars for defect counts, a line for cumulative percent, saved as a PNG."""
    names = [defect_type for defect_type, count, cumulative in ranking]
    counts = [count for defect_type, count, cumulative in ranking]
    cumulative = [cumulative for defect_type, count, cumulative in ranking]

    fig, ax_counts = plt.subplots(figsize=(8, 5))
    ax_counts.bar(names, counts, color="#4C78A8")
    ax_counts.set_ylabel("Defect count")
    ax_counts.set_xlabel("Defect type")

    ax_percent = ax_counts.twinx()
    ax_percent.plot(names, cumulative, color="#E45756", marker="o")
    ax_percent.axhline(80, color="gray", linestyle="--", linewidth=1)
    ax_percent.set_ylim(0, 105)
    ax_percent.set_ylabel("Cumulative percent")

    ax_counts.set_title("Pareto chart of defect types (synthetic data)")
    fig.tight_layout()

    output_path.parent.mkdir(exist_ok=True)
    fig.savefig(output_path, dpi=150)
    plt.close(fig)


def main():
    rows = load_rows(CSV_PATH)
    draw_pareto(pareto(rows), OUTPUT_PATH)
    print(f"Saved chart to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
