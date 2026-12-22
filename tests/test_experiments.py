import unittest
from unittest.mock import patch

import experiments
from experiments import (
    calculate_per_round_error_rate,
    calculate_required_shots,
    calculate_wilson_interval,
    run_adaptive_experiment,
    run_experiment,
)


class TestStatistics(unittest.TestCase):
    def test_wilson_known_values(self):
        lower, upper = calculate_wilson_interval(10, 100)
        self.assertAlmostEqual(lower, 0.0552, places=4)
        self.assertAlmostEqual(upper, 0.1744, places=4)

    def test_wilson_zero_errors(self):
        lower, upper = calculate_wilson_interval(0, 100)
        self.assertAlmostEqual(lower, 0.0, places=12)
        self.assertAlmostEqual(upper, 0.0370, places=4)

    def test_per_round_round_trip(self):
        p_round, rounds = 0.01, 9
        p_total = (1 - (1 - 2 * p_round) ** rounds) / 2
        self.assertAlmostEqual(
            calculate_per_round_error_rate(p_total, rounds), p_round, places=12
        )

    def test_per_round_rejects_above_half(self):
        with self.assertRaises(ValueError):
            calculate_per_round_error_rate(0.51, 9)

    def test_required_shots(self):
        self.assertEqual(calculate_required_shots(0.2, 0.2), 385)
        self.assertGreater(calculate_required_shots(0.503, 0.2), 0)
        for bad_p in (0, 1):
            with self.assertRaises(ValueError):
                calculate_required_shots(bad_p, 0.2)
        with self.assertRaises(ValueError):
            calculate_required_shots(0.2, 0)


class TestExperiments(unittest.TestCase):
    def test_above_half_gives_none_not_clipped(self):
        with patch.object(experiments, "count_logical_errors", return_value=600):
            result = run_experiment(3, 3, 0.1, 0.1, 1000)
        self.assertEqual(result["p_logical_total"], 0.6)
        self.assertIsNone(result["p_logical_round"])
        self.assertIsNone(result["wilson_round_lower"])
        self.assertIsNone(result["wilson_round_upper"])

    def test_pilot_above_half_does_not_crash(self):
        with patch.object(experiments, "count_logical_errors", return_value=60):
            result = run_adaptive_experiment(3, 3, 0.2, 0.2, 100, 0.2)
        self.assertEqual(result["pilot_p_estimate"], 0.6)
        self.assertEqual(result["status"], "complete")

    def test_same_seed_same_result(self):
        a = run_adaptive_experiment(5, 5, 0.1, 0.1, 1000, 0.1, seed=1)
        b = run_adaptive_experiment(5, 5, 0.1, 0.1, 1000, 0.1, seed=1)
        self.assertEqual(a, b)

    def test_confidence_is_used(self):
        a = run_experiment(3, 3, 0.1, 0.1, 1000, confidence=0.95, seed=1)
        b = run_experiment(3, 3, 0.1, 0.1, 1000, confidence=0.99, seed=1)
        self.assertLess(b["wilson_lower"], a["wilson_lower"])
        self.assertGreater(b["wilson_upper"], a["wilson_upper"])


if __name__ == "__main__":
    unittest.main()