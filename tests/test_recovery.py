import csv
import unittest
from pathlib import Path
from random import Random

from factory.ota import simulate_ota
from factory.recovery import simulate_recovery
from experiments.w06_recovery import cases, shift_row

RESULTS = Path(__file__).parent.parent / "results"


def one(design, **changes):
    """One robot, one worker, update ordered at minute 2, checked at 15."""
    return simulate_recovery(design, **{**dict(new_failure=0, trial=(), observe=3, robots=1, staff=1,
                                               failure=0, minutes=60, start=2), **changes})


class RecoveryTest(unittest.TestCase):
    def test_without_faults_r1_is_w5(self):
        for rate in (.0005, .002, .005):
            for seed in range(5):
                with self.subTest(rate=rate, seed=seed):
                    w5 = simulate_ota("C", rate, (30, 100), 120, seed=seed)
                    self.assertEqual(tuple(simulate_recovery("R1", rate, seed=seed))[:8], tuple(w5))

    def test_cancelled_installs_match_w5(self):
        # Long queues: some robots are still waiting for repair when the rollback comes.
        for seed in range(20):
            with self.subTest(seed=seed):
                small = dict(robots=60, staff=1, failure=.02, minutes=400, seed=seed)
                w5 = simulate_ota("C", .5, (5, 20), 20, **small)
                ours = simulate_recovery("R1", .5, trial=(5, 20), observe=20, **small)
                self.assertEqual(tuple(ours)[:8], tuple(w5))
                self.assertLessEqual(w5.attempts, 60 * 400)

    def test_failed_install_by_hand(self):
        # Installs 2-12. R1: a human restores it 12-42, works 43-60. R2: back at 17, works 18-60.
        r1, r2 = (one(d, install_fail=1) for d in ("R1", "R2"))
        self.assertEqual((r1.successes, r1.reflashes, r1.human_minutes), (2 + 18, 1, 30))
        self.assertEqual((r2.successes, r2.reflashes, r2.human_minutes), (2 + 43, 0, 0))

    def test_failed_rollback_by_hand(self):
        # Installs 2-12, fails at 13, repaired 13-23, stop at 15. Rollback 23-25 (R1: 23-33)
        # fails, a human restores it in 30 minutes: back at 55 (R1: 63, after closing).
        r1, r2 = (one(d, new_failure=1, rollback_fail=1) for d in ("R1", "R2"))
        self.assertEqual((r2.successes, r2.failures, r2.stop_minute, r2.recovery), (2 + 5, 1, 15, 40))
        self.assertEqual((r2.unrecovered, r2.human_minutes), (0, 40))
        self.assertEqual((r1.successes, r1.unrecovered, r1.in_repair, r1.recovery), (2, 1, 1, 45))

    def test_unconfirmed_robot_reverts_and_returns(self):
        # A seed whose link works at minute 2 and is lost at the check, until 75.
        seed = next(s for s in range(99) if (r := Random(f"link-{s}")).random() >= .5 > r.random())
        r2, r3 = (one(d, offline=.5, minutes=100, seed=seed) for d in ("R2", "R3"))
        # R2 keeps the good version. R3 rolls back 25-27 and installs again 75-85.
        self.assertEqual((r2.successes, r2.self_reverts), (2 + 88, 0))
        self.assertEqual((r3.successes, r3.self_reverts, r3.on_new), (2 + 13 + 48 + 15, 1, 1))

    def test_offline_robot_updates_late(self):
        seed = next(s for s in range(99) if (r := Random(f"link-{s}")).random() < .5 <= r.random())
        s = one("R1", offline=.5, minutes=100, seed=seed)
        self.assertEqual((s.successes, s.on_new), (100 - 10, 1))

    def test_attempts_never_exceed_fleet(self):
        for design in ("R1", "R2", "R3"):
            s = simulate_recovery(design, .3, .3, .3, .5, (5, 20), 20, 60, 2, .02, 400, 7)
            self.assertLessEqual(s.attempts, 60 * 400)
            self.assertEqual(len(s.waits), s.failures + s.reflashes)

    def test_invalid(self):
        for bad in ({"design": "R4"}, {"install_fail": 2}, {"offline": -1}, {"trial": (100, 30)}):
            with self.subTest(bad), self.assertRaises(ValueError):
                simulate_recovery(**bad)

    def test_published_shifts_reproduce(self):
        with open(RESULTS / "w6_shifts.csv", newline="") as f:
            published = list(csv.reader(f))[1:]
        expected = cases()
        self.assertEqual([r[:4] for r in published], [[str(v) for v in c] for c in expected])
        for i in range(0, len(expected), 101):   # one shift per scenario, rotating seeds
            row = shift_row(expected[i])
            self.assertEqual([str(v) for v in row], published[i][:len(row)])


if __name__ == "__main__":
    unittest.main()
