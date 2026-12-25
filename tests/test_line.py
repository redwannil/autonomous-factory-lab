import csv
import unittest
from pathlib import Path

from factory.line import exact_per_hour, limit_per_hour, simulate_line
from experiments.w03_line import PLANS, ROBOTS, cases, shift_row

RESULTS = Path(__file__).parent.parent / "results"


class LineTest(unittest.TestCase):
    def test_two_robots_by_hand(self):
        # Worked through in EXPERIMENTS.md, E10.
        s = simulate_line(2, "none", ((1, 1), (4, 1)), minutes=20, warmup=0)
        self.assertEqual((s.jobs, s.laps), (4, [9, 13, 9, 9]))
        for got, want in zip(s.utilization + s.queues, [.25, .8, .05, .15]):
            self.assertAlmostEqual(got, want)

    def test_warmup_is_excluded(self):
        s = simulate_line(2, "none", ((1, 1), (4, 1)), minutes=20, warmup=11)
        self.assertEqual(s.jobs, 2)

    def test_limit(self):
        self.assertEqual([limit_per_hour(n) for n in (4, 12, 48)], [15, 45, 45])

    def test_exact_formula_by_hand(self):
        # One robot never queues: one job per 16-minute lap.
        self.assertAlmostEqual(exact_per_hour(1), 60 / 16)

    def test_capacity_curve_stays_under_limit(self):
        # The fixed window can cut a lap, so allow one job per robot at its edges.
        for plan, stations in PLANS.items():
            for n in ROBOTS:
                with self.subTest(plan=plan, robots=n):
                    s = simulate_line(n, "none", stations)
                    self.assertLessEqual(s.jobs, limit_per_hour(n, stations) * 18 + n)

    def test_littles_law(self):
        for n in ROBOTS:
            for variation in ("none", "medium", "high"):
                with self.subTest(robots=n, variation=variation):
                    s = simulate_line(n, variation)
                    self.assertAlmostEqual(sum(s.laps) / 1080 / n, 1, delta=.08)

    def test_long_run_matches_exact_formula(self):
        for n in (8, 16, 48):
            with self.subTest(robots=n):
                s = simulate_line(n, "high", minutes=101000, warmup=1000)
                self.assertAlmostEqual(s.jobs / 100000 * 60 / exact_per_hour(n), 1, delta=.02)

    def test_invalid(self):
        for bad in ({"robots": 0}, {"variation": "x"}, {"warmup": 1200}, {"stations": ((0, 1),)}):
            with self.subTest(bad), self.assertRaises(ValueError):
                simulate_line(**bad)

    def test_published_shifts_reproduce(self):
        with open(RESULTS / "w3_shifts.csv", newline="") as f:
            published = list(csv.reader(f))[1:]
        expected = cases()
        self.assertEqual([r[:4] for r in published], [[str(v) for v in c] for c in expected])
        for case, row in list(zip(expected, published))[::7]:
            self.assertEqual([str(v) for v in shift_row(case)], row)


if __name__ == "__main__":
    unittest.main()
