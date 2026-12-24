import csv
import unittest
from pathlib import Path

from factory.ota import looks_worse
from factory.regression import (OLD, exact_fixed, exact_sequential, failure_times, fixed_test,
                        sequential_test, t1_limit, t2_limit)
from experiments.w07_regression import CURVE, TESTS, VERSIONS, curve_rows

RESULTS = Path(__file__).parent.parent / "results"


def published(name):
    with open(RESULTS / name, newline="") as f:
        return list(csv.DictReader(f))


class RegressionTest(unittest.TestCase):
    def test_t1_is_w5_stop_rule(self):
        for n in TESTS:
            limit = t1_limit(n)
            self.assertFalse(looks_worse(n, limit, OLD))
            self.assertTrue(looks_worse(n, limit + 1, OLD))
        self.assertEqual([t1_limit(n) for n in (1000, 10_000)], [4, 18])

    def test_t2_limits(self):
        # With no failures, e^(-0.002 n) < 5% first holds at 1,498 tests.
        self.assertEqual([t2_limit(n) for n in (1000, 1497, 1498, 3000, 10_000)], [-1, -1, 0, 1, 12])

    def test_fixed_test_counts_up_to_the_last_test(self):
        self.assertTrue(fixed_test([5, 10, 11], 10, 2).released)
        self.assertFalse(fixed_test([5, 10], 10, 1).released)

    def test_sequential_by_hand(self):
        # Worked through in EXPERIMENTS.md, E26.
        self.assertEqual(sequential_test([])[:2], (True, 2982))
        self.assertEqual(sequential_test(list(range(1, 20)))[:2], (False, 7))
        self.assertEqual(sequential_test([1])[:2], (True, 1 + 3674))
        self.assertEqual(sequential_test([], longest=2981), (False, 2981, False))

    def test_sequential_matches_step_by_step(self):
        from factory.regression import BLOCK_AT, FAIL, PASS, RELEASE_AT
        for rate in (.0005, .0015, .005):
            for seed in range(40):
                times = failure_times(rate, seed)
                failed, evidence = set(times), 0.
                for n in range(1, 100_001):
                    evidence += FAIL if n in failed else PASS
                    if evidence >= BLOCK_AT or evidence <= RELEASE_AT:
                        break
                got = sequential_test(times)
                self.assertEqual(got.released, evidence <= RELEASE_AT)
                self.assertLessEqual(abs(got.tests - n), 1)   # rounding at the boundary

    def test_exact_fixed_by_hand(self):
        self.assertAlmostEqual(exact_fixed(.5, 3, 1), .5)
        self.assertEqual(exact_fixed(.001, 1000, -1), 0)

    def test_exact_sequential_sums_to_one_test_when_certain(self):
        released, mean, undecided = exact_sequential(.999999)
        self.assertAlmostEqual(released, 0)
        self.assertAlmostEqual(mean, 7, places=3)
        self.assertAlmostEqual(undecided, 0)

    def test_simulation_agrees_with_formulas(self):
        for r in published("w7_curve.csv"):
            with self.subTest(rule=r["rule"], tests=r["tests"], version=r["version"]):
                p = float(r["exact_released_pct"]) / 100
                margin = 100 * 4 * (p * (1 - p) / int(r["flows"])) ** .5 + .05
                self.assertAlmostEqual(float(r["released_pct"]), 100 * p, delta=margin)
                self.assertAlmostEqual(int(r["mean_tests"]) / int(r["exact_mean_tests"]), 1, delta=.04)

    def test_rollout_matches_w5(self):
        w5 = {r["version"]: r["mean_change"] for r in published("w5_trials.csv") if r["trial"] == "30x120"}
        w7 = {r["version"]: r["gated_change"] for r in published("w7_rollout.csv")}
        self.assertEqual({v: w7[v] for v in w5}, w5)

    def test_invalid(self):
        for rate in (0, 1):
            with self.assertRaises(ValueError):
                failure_times(rate, 0)

    def test_published_curve_reproduces(self):
        want = [r for r in published("w7_curve.csv") if r["version"] == "better"]
        got = [{k: str(v) for k, v in zip(CURVE, row)} for row in curve_rows("better")]
        self.assertEqual(got, want)
        self.assertEqual(len(published("w7_curve.csv")), len(VERSIONS) * (2 * len(TESTS) + 1))


if __name__ == "__main__":
    unittest.main()
