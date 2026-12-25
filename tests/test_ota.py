import csv
import unittest
from pathlib import Path

from factory.ota import looks_worse, poisson_tail, simulate_ota
from experiments.w05_ota import cases, shift_row
from factory.reliability import simulate_shift

RESULTS = Path(__file__).parent.parent / "results"
SMALL = dict(new_failure=1, trial=(1,), observe=3, robots=2, staff=1, failure=0, minutes=40)


def small(strategy, **changes):
    """Two robots; the update order is moved from minute 120 to 2."""
    from factory import ota
    start, ota.START = ota.START, 2
    try:
        return simulate_ota(strategy, **{**SMALL, **changes})
    finally:
        ota.START = start


class OtaTest(unittest.TestCase):
    def test_no_update_is_w1(self):
        for staff in (8, 10, 12):
            for seed in (0, 42):
                with self.subTest(staff=staff, seed=seed):
                    ours = simulate_ota("none", staff=staff, seed=seed)
                    w1 = simulate_shift(staff=staff, seed=seed)
                    self.assertEqual(
                        (ours.attempts, ours.failures, ours.waits, ours.waiting, ours.in_repair),
                        (w1.attempts, w1.failures, w1.waits, w1.waiting, w1.in_repair))
                    self.assertEqual((ours.exposed, ours.stop_batch), (0, 0))

    def test_stop_and_roll_back_by_hand(self):
        # Worked through in EXPERIMENTS.md, E18.
        s = small("C")
        self.assertEqual((s.successes, s.failures, s.waits), (49, 1, [0]))
        self.assertEqual((s.exposed, s.stop_batch, s.stop_minute), (1, 1, 15))

    def test_batches_without_checks_by_hand(self):
        s = small("B")
        self.assertEqual((s.successes, s.failures, s.waits), (17, 4, [0, 0, 8, 9]))
        self.assertEqual((s.waiting, s.in_repair, s.exposed, s.stop_batch), (1, 1, 2, 0))

    def test_perfect_update_costs_only_downtime(self):
        s = small("A", new_failure=0)
        self.assertEqual((s.successes, s.failures, s.exposed), (2 * 40 - 2 * 10, 0, 2))

    def test_final_batch_is_also_checked(self):
        # With no trial batch, C first looks after the whole fleet has updated.
        s = small("C", trial=())
        self.assertEqual((s.exposed, s.stop_batch, s.stop_minute), (2, 1, 15))

    def test_stop_rule(self):
        self.assertAlmostEqual(poisson_tail(3, 4), .3528, places=4)
        self.assertEqual([looks_worse(600, n, .001) for n in (3, 4)], [False, True])
        self.assertEqual([looks_worse(6000, n, .001) for n in (12, 13)], [False, True])
        self.assertFalse(looks_worse(0, 0, .001))

    def test_invalid(self):
        for bad in ({"strategy": "D"}, {"staff": 0}, {"new_failure": 2}, {"trial": (100, 10)},
                    {"trial": (1000,)}):
            with self.subTest(bad), self.assertRaises(ValueError):
                simulate_ota(**bad)

    def test_published_shifts_reproduce(self):
        with open(RESULTS / "w5_shifts.csv", newline="") as f:
            published = list(csv.reader(f))[1:]
        expected = cases()
        self.assertEqual([r[:4] for r in published], [[str(v) for v in c] for c in expected])
        for i in range(0, len(expected), 101):   # one shift per scenario, rotating seeds
            row = shift_row(expected[i])
            self.assertEqual([str(v) for v in row], published[i][:len(row)])


if __name__ == "__main__":
    unittest.main()
