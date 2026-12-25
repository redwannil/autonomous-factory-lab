import csv
import unittest
from pathlib import Path

from factory.gap import binomial, exact_side_by_side, side_by_side, side_limit, site_rates
from experiments.w08_gap import FLOWS, GAPS, PLANS, SIM_TESTS, exact_checks, flow_checks
from experiments.w07_regression import VERSIONS

RESULTS = Path(__file__).parent.parent / "results"


def published(name):
    with open(RESULTS / name, newline="") as f:
        return list(csv.DictReader(f))


class GapTest(unittest.TestCase):
    def test_site_rates_by_hand(self):
        self.assertEqual(site_rates(.002), (.001, .002))
        self.assertEqual(site_rates(.002, scale=.5), (.0005, .001))
        self.assertEqual(site_rates(.002, missed=1), (.001, .001))
        self.assertAlmostEqual(site_rates(.005, missed=.5)[1], .003)
        self.assertEqual(site_rates(.0005, missed=1)[1], .0005)   # better versions hide nothing

    def test_side_limit_by_hand(self):
        # All failures on the old side has chance (1/3)^n: 1/9 at 2, 1/27 at 3.
        self.assertEqual([side_limit(n) for n in (0, 2, 3)], [-1, -1, 0])
        # n = 5: P(0) = 1/243, P(<=1) = 11/243 = 4.5%, P(<=2) = 51/243.
        self.assertEqual(side_limit(5), 1)
        self.assertTrue(side_by_side(4, 1))
        self.assertFalse(side_by_side(3, 2))

    def test_exact_side_by_side_matches_double_sum(self):
        old, new, n = .02, .02, 300
        direct = sum(binomial(n, a, old) * binomial(n, b, new)
                     for a in range(40) for b in range(40) if side_by_side(a, b))
        self.assertAlmostEqual(exact_side_by_side(old, new, n), direct, places=6)

    def test_side_by_side_controls_risk_at_any_site_scale(self):
        for scale in (.25, .5, 1, 2, 4):
            self.assertLess(exact_side_by_side(*site_rates(.002, scale), 20_000), .05)

    def test_no_gap_is_w7(self):
        w7 = {r["version"]: r for r in published("w7_curve.csv")
              if (r["rule"], r["tests"]) == ("T2", str(SIM_TESTS))}
        w8 = {r["version"]: r for r in published("w8_release.csv")
              if (r["gap"], r["plan"]) == ("none", "sim")}
        for v in VERSIONS:
            for column in ("released_pct", "exact_released_pct"):
                self.assertEqual(w8[v][column], w7[v][column])

    def test_simulation_agrees_with_formulas(self):
        rows = published("w8_release.csv")
        self.assertEqual(len(rows), len(GAPS) * len(VERSIONS) * len(PLANS))
        for r in rows:
            with self.subTest(gap=r["gap"], version=r["version"], plan=r["plan"]):
                p = float(r["exact_released_pct"]) / 100
                margin = 100 * 4 * (p * (1 - p) / FLOWS) ** .5 + .05
                self.assertAlmostEqual(float(r["released_pct"]), 100 * p, delta=margin)

    def test_published_exact_values_reproduce(self):
        rows = {(r["gap"], r["version"], r["plan"]): float(r["exact_released_pct"])
                for r in published("w8_release.csv")}
        for gap in GAPS:
            checks = exact_checks(gap, "worse")
            for plan in ("sim", "side20000", "side60000", "real3000"):
                self.assertEqual(rows[gap, "worse", plan], round(100 * checks[plan], 2))

    def test_real_robots_ignore_the_gap(self):
        for seed in range(30):
            a, b = flow_checks("none", "worse", seed), flow_checks("missed100", "worse", seed)
            self.assertEqual([v for k, v in a.items() if "real" in k],
                             [v for k, v in b.items() if "real" in k])

    def test_matrix(self):
        rows = {(r["risk"], r["defence"]): r for r in published("w8_matrix.csv")}
        self.assertEqual(len(rows), 8 * 5)
        for r in rows.values():
            self.assertEqual(r["grade"] == "untested", r["reduction_pct"] == "")
        self.assertEqual(rows["worse", "sim"]["grade"], "strong")
        self.assertEqual(rows["missed100, worse", "side60000"]["grade"], "weak")
        # W6, install fault: 1 - (15544 - 12378) / (41188 - 13334)
        self.assertEqual(rows["install fault, worse", "dual"]["reduction_pct"], "88.6")

    def test_invalid(self):
        for arguments in ((0,), (.002, 0), (.002, 1, 1.1), (.002, 1, -.1)):
            with self.assertRaises(ValueError):
                site_rates(*arguments)


if __name__ == "__main__":
    unittest.main()
