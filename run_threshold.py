import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

from experiments import (
    run_parameter_sweep,
    calculate_error_suppression,
    save_results, get_versions
)
from plot import plot_logical_error_rates

def prepare_threshold_data(results):
    grouped = {}
    for entry in results:
        if entry["status"] != "complete":
            continue
        distance = entry["distance"]
        if distance not in grouped:
            grouped[distance] = []
        if entry["p_logical_round"] is None:
            continue
        if (
                entry["wilson_round_lower"] is None
                or entry["wilson_round_upper"] is None
        ):
            continue
        selected = {
            "p_data": entry["p_data"],
            "p_logical_round": entry["p_logical_round"],
            "wilson_round_lower": entry["wilson_round_lower"],
            "wilson_round_upper": entry["wilson_round_upper"]
        }
        grouped[distance].append(selected)
    for distance in grouped:
        grouped[distance] = sorted(grouped[distance], key=lambda x: x["p_data"])

    return grouped

def plot_threshold_curves(threshold_data, distances):
    curves = {}

    for dist in distances:
        x = []
        y = []
        lower = []
        upper = []

        for entry in threshold_data.get(dist, []):

            x.append(entry["p_data"])
            y.append(entry["p_logical_round"])
            lower.append(entry["wilson_round_lower"])
            upper.append(entry["wilson_round_upper"])

        curves[dist] = (
            np.array(x),
            np.array(y),
            np.array(lower),
            np.array(upper),
        )

    return curves



def main():
    distances = [3, 5, 7, 9]

    physical_error_rates = [
        0.04, 0.06, 0.08, 0.10,
        0.12, 0.14, 0.16, 0.18, 0.20
    ]

    pilot_shots = 10000
    target_relative_error = 0.20
    confidence = 0.95
    seed = 20261222

    output_dir = Path("results/threshold_sweep")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Run the parameter sweep
    results = run_parameter_sweep(
        distances,
        physical_error_rates,
        pilot_shots,
        target_relative_error,
        confidence,
        seed=seed
    )

    # Prepare threshold data
    threshold_data = prepare_threshold_data(results)
    curves = plot_threshold_curves(threshold_data, distances)

    # Plot per-round logical error rates
    fig, ax = plt.subplots()

    for dist in distances:
        x, y, lower, upper = curves[dist]

        delta_lower = y - lower
        delta_upper = upper - y
        yerr = [delta_lower, delta_upper]

        ax.errorbar(
            x, y,
            yerr=yerr,
            marker="o",
            label=f"Distance d={dist}"
        )

    ax.set_yscale("log")
    ax.set_xlabel("Physical error probability (p_data = p_measurement)")
    ax.set_ylabel("Logical error probability per round")
    ax.set_title("Repetition-code logical error rate")
    ax.legend()
    ax.grid()

    fig.savefig(
        output_dir / "logical_per_round.png",
        dpi=150,
        bbox_inches="tight"
    )
    plt.show()
    plt.close(fig)

    # Calculate error suppression
    suppression = calculate_error_suppression(results)

    comparisons = {
        3: (3, 5),
        5: (5, 7),
        7: (7, 9),
    }

    fig, axes = plt.subplots(3, 1, figsize=(8, 10), sharex=True)

    for ax, (distance, pair) in zip(axes, comparisons.items()):
        entries = [
            entry for entry in suppression
            if entry["distance"] == distance
        ]
        entries.sort(key=lambda entry: entry["p_data"])

        x = [entry["p_data"] for entry in entries]
        y = [entry["lambda"] for entry in entries]

        ax.plot(x, y, marker="o", label=f"d={pair[0]} vs d={pair[1]}")
        ax.axhline(y=1, linestyle="--", color="black")
        ax.set_ylabel("Lambda")
        ax.grid(True)
        ax.legend()

    axes[-1].set_xlabel("Physical error probability")

    fig.suptitle("Error suppression factor vs physical error probability")
    fig.tight_layout()

    fig.savefig(
        output_dir / "error_suppression.png",
        dpi=150,
        bbox_inches="tight"
    )
    plt.show()
    plt.close(fig)

    # Save experiment results and configuration
    config = {
        "distances": distances,
        "physical_error_rates": physical_error_rates,
        "pilot_shots": pilot_shots,
        "target_relative_error": target_relative_error,
        "confidence": confidence,
        "rounds": "equal to code distance",
        "noise_model": "p_data = p_measurement = p",
        "seed": seed,
        "versions": get_versions()
    }

    save_results(
        results,
        config,
        str(output_dir),
        suppression
    )
    plot_logical_error_rates(results, output_dir / "logical_vs_physical.png")


if __name__ == "__main__":
    main()








