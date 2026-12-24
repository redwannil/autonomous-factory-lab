import csv
import unittest
from pathlib import Path

from experiments.w01_staffing import shift_row
from factory.reliability import percentile, simulate, simulate_shift


class FleetTest(unittest.TestCase):
    def test_no_failure(self):
        self.assertEqual(simulate(3, 1, 0, 20), (60, 0, 0))

    def test_fifo(self):
        self.assertEqual(simulate(3, 1, 1, 1), (0, 3, 10))

    def test_resume_after_ten_minutes(self):
        self.assertEqual(simulate(1, 1, 1, 12), (0, 2, 0))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            simulate(staff=0)

    def test_three_robots_by_hand(self):
        # Worked through in EXPERIMENTS.md, E03.
        s = simulate_shift(3, 1, 1, 12)
        self.assertEqual(s.waits, [0, 10, 20, 19])
        self.assertEqual((s.mean_wait, percentile(s.waits, 95)), (12.25, 20))
        self.assertEqual((s.waiting, s.in_repair, s.recovering), (2, 1, 0))

    def test_repair_finishing_at_close_is_not_backlog(self):
        s = simulate_shift(1, 1, 1, 11)
        self.assertEqual((s.waiting, s.in_repair), (0, 0))

    def test_percentile_nearest_rank(self):
        self.assertEqual(percentile(range(1, 101), 95), 95)
        self.assertEqual(percentile([], 95), 0)

    def test_full_recovery_costs_only_recovery_time(self):
        # Fails at 1, 4, 7, 10; the last recovery ends exactly at closing.
        s = simulate_shift(1, 1, 1, 12, recovery=1, recovery_minutes=2)
        self.assertEqual((s.failures, s.waits, s.recovering), (4, [], 0))

    def test_failed_recovery_delays_human_request(self):
        # Fails at 1, recovery fails at 3, repaired at 13, fails again at 14.
        s = simulate_shift(1, 1, 1, 14, recovery=1e-12, recovery_minutes=2)
        self.assertEqual((s.failures, s.waits), (2, [0, 0]))
        self.assertEqual((s.waiting, s.in_repair, s.recovering), (0, 0, 1))

    def test_invalid_recovery(self):
        with self.assertRaises(ValueError):
            simulate_shift(recovery=1.1)

    def test_published_shifts_reproduce(self):
        path = Path(__file__).parent.parent / "results" / "shifts.csv"
        with open(path, newline="") as f:
            published = list(csv.reader(f))[1:]
        self.assertEqual(len(published), 450)
        for row in published[::30]:  # seed 0 of every scenario
            with self.subTest(scenario=row[:4]):
                case = tuple(int(v) for v in row[:4])
                self.assertEqual([str(v) for v in shift_row(case)], row)
