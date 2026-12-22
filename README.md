# Repetition Code Threshold and Quantum Error Correction

## Overview

In this project, I'm exploring quantum error correction through numerical simulations of the bit-flip repetition code. I'm using [Stim](https://github.com/quantumlib/Stim) to construct and simulate quantum error-correction circuits, and [PyMatching](https://github.com/oscarhiggott/PyMatching) to decode the resulting detection events using minimum-weight perfect matching (MWPM).

The main question I'm investigating is:

**How does the logical error rate change with code distance and physical error probability?**

I started with the repetition code as a relatively simple way to understand the main ideas behind fault-tolerant quantum computation. My longer-term goal is to extend this work to surface codes and eventually investigate the performance of sliding-window decoding.

## 1. Repetition code

I implemented a generalised repetition-code memory circuit for odd code distances $d$.

The circuit contains:
- $d$ data qubits.
- $d-1$ ancilla qubits.
- Repeated stabiliser measurements of neighbouring data qubits.
- Detectors constructed from changes in consecutive syndrome measurements.
- A logical observable obtained from the final data-qubit measurements.

The stabilisers are:

$$
Z_0Z_1,\quad Z_1Z_2,\quad \ldots,\quad Z_{d-2}Z_{d-1}.
$$

I use a phenomenological noise model with two parameters:

- `p_data`: probability of an X error on a data qubit.
- `p_measurement`: probability of a measurement error.

This allows me to investigate how data and measurement errors affect the logical error rate.

## 2. Decoding

I use Stim to generate detection events and construct a detector error model. PyMatching then builds a matching decoder from this model.

For each experiment, I:
1. Construct the repetition-code memory circuit.
2. Generate noisy measurement samples using Stim.
3. Extract detection events and logical observables.
4. Decode the detection events using PyMatching.
5. Compare the decoder predictions with the actual logical observables.
6. Estimate the logical error probability.

I'm using PyMatching's MWPM implementation rather than implementing the matching algorithm myself.

## 3. Monte Carlo experiments

I developed a Monte Carlo framework to investigate logical error rates across different physical error probabilities and code distances.

The framework includes:

- Logical error-rate estimation.
- Wilson confidence intervals for binomial proportions.
- Adaptive shot selection based on a target relative uncertainty.
- Independent pilot and production experiments.
- Total and per-round logical error-rate calculations.
- Error suppression analysis.
- Saving experiment results and configuration metadata to CSV and JSON files.

The error suppression factor is defined as:

$$
\Lambda(d,p)=\frac{\epsilon_d(p)}{\epsilon_{d+2}(p)},
$$

where $\epsilon_d$ is the logical error probability per round for code distance $d$.

A value greater than one indicates that increasing the code distance improves logical performance.

## 4. Stim benchmark validation

I compared my distance-3 repetition-code simulation against Stim's built-in repetition-code benchmark under a matched noise model.

For one benchmark run, using 200,000 shots for each simulation:

| Simulation | Logical error rate |
|---|---:|
| My implementation | 0.086835 |
| Stim benchmark | 0.086490 |

The difference was approximately 0.000345.

This provided a useful validation that my circuit construction, detector definitions and decoding pipeline were behaving consistently with Stim's benchmark. The results are stochastic, so the exact values vary between runs.

## 5. Exploratory threshold sweep

I performed an initial parameter sweep using:

- Code distances: $d=3,5,7,9$.
- Physical error probabilities: 0.04 to 0.20.
- Equal data and measurement error probabilities: $p_\text{data}=p_\text{measurement}=p$.
- Number of rounds equal to the code distance.

The following figure shows the total logical error probability per experiment, with 95% Wilson confidence intervals.

![Logical error probability against physical error probability](results/threshold_sweep/logical_vs_physical.png)

At lower physical error probabilities, larger code distances generally perform better. At higher physical error probabilities, this ordering reverses.

In this exploratory dataset, the curves suggest a crossover region between approximately 0.10 and 0.14. I haven't yet performed a sufficiently refined sweep to claim a precise threshold estimate.

The number of rounds equals the code distance, so the space-time shape stays fixed as the code grows. At the threshold, the total logical error rate is then roughly independent of distance, so the curves should cross there. Per-round rates would be misleading for this purpose: dividing by a number of rounds that grows with d makes larger codes look better even at threshold.

## 6. Refined threshold sweep

![Refined sweep near threshold](results/threshold_refined/logical_vs_physical.png)

Distances 5, 9, 13 and 17, rounds = d, about 2% relative uncertainty per point.
The 9/13 and 13/17 curves both cross at p ≈ 0.106, and the 5/9 curves at p ≈ 0.110.
The crossing moves down with distance, so I read this as a finite-size estimate
of about 0.105, not an asymptotic threshold.

## 7. Repository structure

```text
repetition-code-threshold/
│
├── results/
│   ├── commit4_smoke/         # Earlier Monte Carlo smoke-test outputs
│   ├── threshold_sweep/       # Exploratory sweep: data, config and figures
│   └── threshold_refined/     # Refined sweep near threshold: data, config and figure
│
├── tests/
│   ├── __init__.py
│   ├── test_decoder.py        # Decoder tests and Stim benchmark
│   ├── test_experiments.py    # Statistics, seeding and adaptive-sampling tests
│   └── test_rep_code.py       # Repetition-code circuit tests
│
├── .gitignore
├── README.md
├── decoder.py                 # PyMatching decoder and logical-error calculations
├── experiments.py             # Monte Carlo experiments and statistical analysis
├── plot.py                    # Plots total logical error rates from saved results
├── rep_code.py                # Repetition-code circuit construction
├── requirements.txt
├── run_refined.py             # Refined sweep near threshold (d = 5, 9, 13, 17)
└── run_threshold.py           # Exploratory sweep (d = 3, 5, 7, 9)
```

## 8. Running the project

Install the dependencies:

```bash
pip install -r requirements.txt
```

Run the tests:

```bash
python -m pytest -q
```

To run a new threshold sweep:

```bash
python run_threshold.py
```
To run the refined sweep near the threshold (about 1 minute):

```bash
python run_refined.py
```

This saves the results under `results/threshold_refined/`.
This runs the configured Monte Carlo experiments and saves the results under `results/threshold_sweep/`.

To plot the results already saved in the CSV file, without running another experiment:

```bash
python plot.py
```

## 9. Progress and roadmap

### Completed

- [x] Generalised repetition-code memory circuit.
- [x] Noise model, detectors and logical observables.
- [x] Circuit tests.
- [x] PyMatching decoder integration.
- [x] Validation against Stim's built-in benchmark.
- [x] Monte Carlo experiment framework.
- [x] Wilson confidence intervals and adaptive shot selection.
- [x] Per-round logical error-rate calculations.
- [x] Error suppression analysis.
- [x] Initial threshold sweep for distances 3, 5, 7 and 9.
- [x] Exploratory logical error-rate plots.

### Remaining

- [ ] Refine the repetition-code threshold estimate using a denser sweep and larger code distances.
- [ ] Improve the statistical analysis of the error suppression factor.
- [ ] Implement a surface-code memory circuit.
- [ ] Investigate surface-code threshold behaviour.
- [ ] Implement sliding-window decoding.
- [ ] Compare sliding-window decoding against full-syndrome-history decoding.
- [ ] Investigate the trade-off between logical performance and decoding throughput.

## 10. AI assistance

I used ChatGPT as a supplementary learning and development tool throughout this project. I used it to discuss quantum error-correction concepts, understand statistical methods, debug implementation issues, review code and help structure parts of the project.
I also used Claude to review the code. It identified that per-round curves overestimate the threshold, and it drafted the seeding code, run_refined.py and tests/test_experiments.py.
I reviewed and tested the implementation as I developed it, and used the project as an opportunity to understand the underlying physics, mathematics and computational methods rather than simply obtaining working code.