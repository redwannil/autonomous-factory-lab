import csv
import unittest
from pathlib import Path
from random import Random

from experiments.w15_site import CHECKS, SEEDS, charging_share, run
from factory.ota import simulate_ota
from factory.recovery import simulate_recovery
from factory.reliability import simulate_shift
from factory.site import BUFFER, NORMAL, OUTAGE, STRATEGIES, Limits, outages, simulate_site

RESULTS = Path(__file__).parent.parent / "results"
SHIFT = dict(staff=10, minutes=1200)


class SiteTest(unittest.TestCase):
    def test_everything_off_is_w1(self):
        for seed in range(5):
            ours, w1 = simulate_site(seed=seed, **SHIFT), simulate_shift(seed=seed)
            self.assertEqual(tuple(ours)[:5], tuple(w1)[:5])

    def test_updates_are_w5(self):
        for rate in (.0005, .002, .005):
            for seed in range(3):
                for ours, w5 in (("U1", simulate_ota("A", rate, seed=seed)),
                                 ("U2", simulate_ota("C", rate, (30, 100), 120, seed=seed))):
                    with self.subTest(rate=rate, seed=seed, strategy=ours):
                        self.assertEqual(tuple(simulate_site(ours, rate, seed=seed, **SHIFT))[:8],
                                         tuple(w5))

    def test_failed_updates_are_w6(self):
        faults = Limits(install_fail=.05, rollback_fail=.05)
        for design in ("R1", "R2"):
            for rate in (.0005, .005):
                for seed in range(3):
                    with self.subTest(design=design, rate=rate, seed=seed):
                        ours = simulate_site("U2", rate, faults, design, seed=seed, **SHIFT)
                        w6 = simulate_recovery(design, rate, .05, .05, seed=seed)
                        self.assertEqual((*tuple(ours)[:9], ours.on_new), (*tuple(w6)[:9], w6.on_new))

    def test_every_robot_minute_has_one_state(self):
        for strategy in STRATEGIES:
            for design in ("R1", "R2"):
                with self.subTest(strategy=strategy, design=design):
                    s = simulate_site(strategy, .002, NORMAL, design, seed=3, chargers=205)
                    self.assertEqual(sum(s.used.values()), 1000 * 2880)
                    self.assertEqual(s.used["working"], s.attempts)
                    self.assertEqual(sum(s.hourly), s.successes)
                    self.assertTrue(all(v >= 0 for v in s.used.values()))
                    self.assertLessEqual(s.used["charging"], 205 * 2880)
                    self.assertLessEqual(s.used["in_repair"], 12 * 2880)

    def test_updating_on_the_charger_costs_no_work(self):
        plain = simulate_site(limits=Limits(charging=True), failure=0, new_failure=0, seed=1)
        for strategy in ("U3", "U4", "U5"):
            s = simulate_site(strategy, 0, Limits(charging=True), failure=0, seed=1)
            self.assertEqual((s.on_new, s.used["updating"]), (1000, 0))
            # Only robots told in their last ten minutes on the charger stay a little longer.
            self.assertLess(plain.successes - s.successes, 1000)

    def test_good_version_reaches_every_robot(self):
        # The last check comes before the last robot has charged; the rest must still follow.
        for strategy in ("U3", "U4", "U5"):
            for seed in range(4):
                s = simulate_site(strategy, 0, Limits(charging=True, offline=.05), failure=0, seed=seed)
                self.assertEqual(s.on_new, 1000)

    def test_bad_version_is_removed(self):
        for strategy in ("U2", "U4", "U5"):
            s = simulate_site(strategy, .02, Limits(charging=True), seed=2)
            self.assertEqual((s.stop_batch, s.on_new), (1, 0))
            self.assertLessEqual(s.exposed, 30)
        self.assertEqual(simulate_site("U3", .02, Limits(charging=True), seed=2).stop_batch, 0)

    def test_lost_links_by_hand(self):
        # A robot works on for 15 minutes of each outage, also when one follows another.
        for seed in range(30):
            starts = outages(Random(f"link-{seed}-0"), .3, 3000)
            dark = [any(s <= t < s + OUTAGE for s in starts) for t in range(3001)]
            idle = run_length = 0
            for t in range(1, 3000):
                run_length = run_length + 1 if dark[t] else 0
                idle += run_length > BUFFER
            s = simulate_site(limits=Limits(offline=.3), failure=0, robots=1, minutes=3000, seed=seed)
            self.assertEqual(s.used["offline"], idle)

    def test_every_job_in_conflict(self):
        s = simulate_site(limits=Limits(conflicts=1), robots=3, minutes=100)
        self.assertEqual((s.attempts, s.used["conflict"]), (0, 300))

    def test_w15_formulas(self):
        # Without spread in capacity: 5 + 96 minutes of charging for 384 of work, W2's cycle.
        self.assertAlmostEqual(charging_share(0), 100 * 101 / 485, delta=.05)
        with open(RESULTS / "w15_checks.csv", newline="") as f:
            rows = {r["limit"]: r for r in csv.DictReader(f)}
        self.assertEqual({r["agrees"] for r in rows.values()}, {"yes"})
        self.assertEqual(list(rows), list(CHECKS))
        for name in ("conflicts", "failed installs"):
            mean = sum(run((name, s)) for s in SEEDS) / len(SEEDS)
            self.assertEqual(rows[name]["simulated_pct"], str(round(mean, 4)))

    def test_invalid(self):
        for arguments in (("other",), ("U3",), ("U1", 2), ("U1", 0, Limits(aging=.3)),
                          ("U1", 0, Limits(offline=1)), ("U2", 0, Limits(), "R3")):
            with self.assertRaises(ValueError):
                simulate_site(*arguments)


if __name__ == "__main__":
    unittest.main()
