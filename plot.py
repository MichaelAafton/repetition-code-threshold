
import csv
from pathlib import Path

import matplotlib.pyplot as plt


def load_results(csv_path):
    results = []

    with open(csv_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            if row["status"] != "complete":
                continue

            results.append({
                "distance": int(row["distance"]),
                "p_data": float(row["p_data"]),
                "p_logical_total": float(row["p_logical_total"]),
                "wilson_lower": float(row["wilson_lower"]),
                "wilson_upper": float(row["wilson_upper"]),
            })

    return results


def plot_logical_error_rates(results, output_path, yscale="log"):
    results = [row for row in results
               if row.get("status", "complete") == "complete"]
    fig, ax = plt.subplots(figsize=(8, 6))
    distances = sorted({row["distance"] for row in results})

    for distance in distances:
        entries = [
            row for row in results
            if row["distance"] == distance
        ]
        entries.sort(key=lambda row: row["p_data"])

        x = [row["p_data"] for row in entries]
        y = [row["p_logical_total"] for row in entries]

        lower = [
            row["p_logical_total"] - row["wilson_lower"]
            for row in entries
        ]
        upper = [
            row["wilson_upper"] - row["p_logical_total"]
            for row in entries
        ]

        ax.errorbar(
            x,
            y,
            yerr=[lower, upper],
            marker="o",
            capsize=3,
            label=f"d = {distance}",
        )

    ax.set_yscale(yscale)
    ax.set_xlabel("Physical error probability (p_data = p_measurement)")
    ax.set_ylabel("Logical error probability per experiment")
    ax.set_title("Repetition-code logical error rate")
    ax.legend(title="Code distance")
    ax.grid(True, which="both", alpha=0.3)

    fig.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.show()
    plt.close(fig)


def main():
    results_path = Path("results/threshold_sweep/experiment_results.csv")
    output_path = Path("results/threshold_sweep/logical_vs_physical.png")

    results = load_results(results_path)

    if not results:
        raise ValueError("No completed experiment results found.")

    plot_logical_error_rates(results, output_path)


if __name__ == "__main__":
    main()
