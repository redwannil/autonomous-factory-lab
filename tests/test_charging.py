import csv
import unittest
from pathlib import Path

from factory.charging import DOCKING, FULL_CHARGE, RUNTIME, simulate_charging
from experiments.w02_charging import shift_row


class ChargingTest(unittest.TestCase):
    def test_two_robots_by_hand(self):
        # Worked through in EXPERIMENTS.md, E06.
        s = simulate_charging("A", 1, 2, 600, spread=0)
        self.assertEqual([round(w, 6) for w in s.waits], [0, 101])
        self.assertEqual((s.longest_queue, s.waiting), (1, 0))
        self.assertAlmostEqual(s.work, 897)
        self.assertAlmostEqual(s.closing_charge, 1 - (115 + 14) / 480 / 2)

    def test_short_charge_by_hand(self):
        # Work 384, charge 53, work 192, charge from 629: 6 minutes to closing, 1 charging.
        s = simulate_charging("B", 1, 1, 635, spread=0)
        self.assertAlmostEqual(s.work, 384 + 192)
        self.assertAlmostEqual(s.closing_charge, .2 + 1 / 120)

    def test_stagger_by_hand(self):
        # First visits at 192 (60% left, 53 minutes) and 384, so nobody waits.
        s = simulate_charging("C", 1, 2, 400, spread=0)
        self.assertEqual([round(w, 6) for w in s.waits], [0, 0])
        self.assertAlmostEqual(s.work, 192 + (400 - 245) + 384)

    def test_queue_at_closing(self):
        s = simulate_charging("A", 1, 3, 400, spread=0)
        self.assertEqual((s.longest_queue, s.waiting), (2, 2))

    def test_no_queue_time_balance(self):
        # With a charger each: shift = work + docking + charging, and energy balances.
        for strategy in "ABC":
            with self.subTest(strategy=strategy):
                s = simulate_charging(strategy, 1, 1, 1200, spread=0)
                charged = s.work / RUNTIME + s.closing_charge - 1
                docking = 1200 - s.work - charged * FULL_CHARGE
                self.assertAlmostEqual(docking / DOCKING, len(s.waits))

    def test_seed_is_reproducible(self):
        self.assertEqual(simulate_charging(seed=3), simulate_charging(seed=3))
        self.assertNotEqual(simulate_charging(seed=3), simulate_charging(seed=4))

    def test_invalid(self):
        for bad in ({"strategy": "D"}, {"chargers": 0}, {"spread": 1}):
            with self.subTest(bad), self.assertRaises(ValueError):
                simulate_charging(**bad)

    def test_published_shifts_reproduce(self):
        path = Path(__file__).parent.parent / "results" / "w2_shifts.csv"
        with open(path, newline="") as f:
            published = list(csv.reader(f))[1:]
        self.assertEqual(len(published), 540)
        for row in published:
            case = (row[0], int(row[1]), row[2], int(row[3]))
            self.assertEqual([str(v) for v in shift_row(case)], row)


if __name__ == "__main__":
    unittest.main()
