from networkx.algorithms.threshold import threshold_graph
import numpy as np
from experiments import run_parameter_sweep, calculate_error_suppression, save_results
import matplotlib.pyplot as plt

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

def plot_threshold_curves(threshold_data):
    curves = {}

    for dist in range(3, 10, 2):
        x = []
        y = []
        lower = []
        upper = []

        for entry in threshold_data[dist]:
            if (
                    entry["p_logical_round"] is None
                    or entry["wilson_round_lower"] is None
                    or entry["wilson_round_upper"] is None
            ):
                continue

            x.append(entry["p_data"])
            y.append(entry["p_logical_round"])
            lower.append(entry["wilson_round_lower"])
            upper.append(entry["wilson_round_upper"])

        curves[dist] = (x, y, lower, upper)

    return curves


distances = [3, 5, 7, 9]

physical_error_rates = [
    0.04, 0.06, 0.08, 0.10,
    0.12, 0.14, 0.16, 0.18, 0.20
]

pilot_shots = 10000
target_relative_error = 0.20
confidence = 0.95

results = run_parameter_sweep(
    distances,
    physical_error_rates,
    pilot_shots,
    target_relative_error
)
threshold_data = prepare_threshold_data(results)
curves = plot_threshold_curves(threshold_data)

for dist in range(3, 10, 2):
    x, y, lower, upper = curves[dist]
    x = np.array(x)
    y = np.array(y)
    delta_lower = y - lower
    delta_upper = upper - y
    yerr = [delta_lower, delta_upper]
    plt.errorbar(x, y, yerr=yerr, marker='o', label=f"Distance d={dist}")
plt.yscale("log")
plt.xlabel("Physical error probability (p_data = p_measurement)")
plt.ylabel("logical_per_round")
plt.title("Threshold of repetition code for a fixed noise model")
plt.legend()
plt.grid()
plt.show()

suppression = calculate_error_suppression(results)
L35 = []
L57 = []
L79 = []
for entry in suppression:
    if entry["distance"] == 3:
        L35.append(entry)

    elif entry["distance"] == 5:
        L57.append(entry)

    elif entry["distance"] == 7:
        L79.append(entry)

L35.sort(key=lambda x: x["p_data"])
L57.sort(key=lambda x: x["p_data"])
L79.sort(key=lambda x: x["p_data"])

x35 = [entry["p_data"] for entry in L35]
y35 = [entry["lambda"] for entry in L35]

x57 = [entry["p_data"] for entry in L57]
y57 = [entry["lambda"] for entry in L57]

x79 = [entry["p_data"] for entry in L79]
y79 = [entry["lambda"] for entry in L79]

fig, axes = plt.subplots(3, 1, figsize=(8, 10), sharex=True)

axes[0].plot(x35, y35, marker="o", label="d=3 vs d=5")
axes[1].plot(x57, y57, marker="o", label="d=5 vs d=7")
axes[2].plot(x79, y79, marker="o", label="d=7 vs d=9")

for ax in axes:
    ax.axhline(y=1, linestyle="--", color="black")
    ax.set_ylabel("Lambda")
    ax.grid(True)
    ax.legend()

axes[2].set_xlabel("Physical error probability")

fig.suptitle("Error suppression factor vs physical error probability")
plt.tight_layout()
plt.show()
'''for entry in suppression:
    print(entry)'''

config = {
    "distances": distances,
    "physical_error_rates": physical_error_rates,
    "pilot_shots": pilot_shots,
    "target_relative_error": target_relative_error,
    "confidence": confidence,
    "rounds": "equal to code distance",
    "noise_model": "p_data = p_measurement = p"
}

save_results(
    results,
    config,
    "results/threshold_sweep",
    suppression
)







