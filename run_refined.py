from pathlib import Path

from experiments import get_versions, run_parameter_sweep, save_results
from plot import plot_logical_error_rates


def main():
    config = {
        "distances": [5, 9, 13, 17],
        "physical_error_rates": [
            0.08, 0.09, 0.095, 0.10, 0.105, 0.11, 0.115, 0.12, 0.13
        ],
        "pilot_shots": 2000,
        "target_relative_error": 0.02,
        "confidence": 0.95,
        "seed": 20261222,
    }
    output_dir = Path("results/threshold_refined")

    results = run_parameter_sweep(**config)

    config["rounds"] = "equal to code distance"
    config["noise_model"] = "p_data = p_measurement = p"
    config["versions"] = get_versions()

    save_results(results, config, output_dir)
    plot_logical_error_rates(
        results, output_dir / "logical_vs_physical.png", yscale="linear"
    )


if __name__ == "__main__":
    main()