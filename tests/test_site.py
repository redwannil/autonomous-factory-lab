import csv
import unittest
from pathlib import Path
from random import Random

from experiments.w15_site import CHECKS, SEEDS, charging_share, run
from experiments.w16_scenarios import run as run16
from experiments.w17_strategies import run as run17
from factory.ota import simulate_ota
from factory.recovery import simulate_recovery
from factory.reliability import simulate_shift
from factory.site import (BUFFER, BUGS, MORE, NORMAL, OUTAGE, STRATEGIES, Limits, outages,
                          simulate_site, worse_than)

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

    def test_every_state_with_all_scenarios(self):
        everything = NORMAL._replace(**MORE, **BUGS, swing=.3)
        for strategy in STRATEGIES:
            with self.subTest(strategy=strategy):
                s = simulate_site(strategy, .002, everything, seed=5)
                self.assertEqual(sum(s.used.values()), 1000 * 2880)
                self.assertEqual((s.used["working"], sum(s.hourly)), (s.attempts, s.successes))
                self.assertTrue(all(v >= 0 for v in s.used.values()))

    def test_one_scenario_leaves_the_draws_of_others_alone(self):
        # An empty night shift, but nothing fails: no difference at all.
        plain = dict(failure=0, seed=1)
        base = simulate_site(limits=Limits(charging=True), **plain)
        for change in ({"night_staff": 1}, {"parts": 1}, {"old": 9}, {"hazard": .5}, {"variant": .5}):
            self.assertEqual(simulate_site(limits=Limits(charging=True, **change), **plain), base)

    def test_night_crew_by_hand(self):
        # One person who only works days. A robot that always fails: attempts at 1, 12, 23, ... and
        # is repaired at once, until the first night begins at 720.
        s = simulate_site(limits=Limits(night_staff=1), robots=1, staff=1, failure=1, minutes=1500)
        by_day = len(range(1, 720, 11))
        self.assertEqual(s.waits[:by_day], [0] * by_day)
        # The next failure at 727 waits for the morning at 1440; then every 11 minutes again.
        self.assertEqual(1 + 11 * by_day, 727)
        self.assertEqual(s.waits[by_day], 1440 - 727)
        self.assertEqual(s.attempts, by_day + 1 + len(range(1451, 1501, 11)))

    def test_power_cut_by_hand(self):
        # One robot; the cut either holds up a charge or, if it does not charge then, does nothing.
        one = dict(robots=1, failure=0, chargers=1)
        differ = 0
        for seed in range(40):
            usual = simulate_site(limits=Limits(charging=True), seed=seed, **one)
            cut = simulate_site(limits=Limits(charging=True, power_cut=60), seed=seed, **one)
            self.assertLessEqual(abs(usual.attempts - cut.attempts), 60)
            differ += usual.attempts != cut.attempts
        # It charges 20.8% of the time, and a cut of 60 minutes also delays a charge due within it:
        # about (101 + 60) / 485 of all cuts matter, 13 of 40.
        self.assertTrue(6 <= differ <= 21, differ)

    def test_broken_chargers_cost_only_when_scarce(self):
        def lost(chargers):
            runs = [[simulate_site(limits=Limits(charging=True, chargers_out=out), failure=0, seed=s,
                                   chargers=chargers).successes for s in range(3)] for out in (0, .1)]
            return 1 - sum(runs[1]) / sum(runs[0])
        self.assertLess(lost(400), .001)
        self.assertGreater(lost(210), .05)

    def test_w16_formulas(self):
        with open(RESULTS / "w16_checks.csv", newline="") as f:
            self.assertEqual({r["agrees"] for r in csv.DictReader(f)}, {"yes"})
        with open(RESULTS / "w16_shifts.csv", newline="") as f:
            rows = {(r["site"], r["case"], r["seed"]): r["successes"] for r in csv.DictReader(f)}
        for job in (("ample", "all", 3), ("tight", "old robots", 8), ("ample", "update, late bug", 0)):
            self.assertEqual(rows[job[0], job[1], str(job[2])], str(run16(job)[0]))

    def test_side_by_side_rule_by_hand(self):
        # Equal numbers of jobs, 6 of 6 failures on the new version: 1/64, not below 1%. 7 of 7 is.
        self.assertFalse(worse_than((100, 6), (100, 0)))
        self.assertTrue(worse_than((100, 7), (100, 0)))
        # A tenth of the jobs, 3 of 4 failures: 4 x 0.001 x 0.9 + 0.0001 = 0.37%.
        self.assertTrue(worse_than((10, 3), (90, 1)))
        self.assertFalse(worse_than((10, 3), (90, 1), alpha=.0036))
        self.assertFalse(worse_than((0, 0), (100, 9)))

    def test_only_watching_on_finds_a_late_bug(self):
        late = Limits(charging=True, late=5)
        for seed in range(3):
            u6, u7 = (simulate_site(s, .001, late, "R2", seed=seed) for s in ("U6", "U7"))
            self.assertEqual((u6.stop_batch, u7.stop_batch), (0, 4))
            self.assertEqual((u6.on_new, u7.on_new), (1000, 0))
            self.assertGreater(u7.successes, 1.1 * u6.successes)

    def test_nominal_rate_only_matters_to_checks_against_it(self):
        site = Limits(charging=True, aging=.3, old=3)
        for strategy, same in (("U2", False), ("U4", False), ("U6", True)):
            strict, loose = ([simulate_site(strategy, .001, site, seed=s, nominal=n).stop_batch
                              for s in range(4)] for n in (.0001, .01))
            self.assertEqual(strict == loose, same)

    def test_w17_published(self):
        with open(RESULTS / "w17_shifts.csv", newline="") as f:
            rows = {tuple(r.values())[:4]: list(r.values())[4:] for r in csv.DictReader(f)}
        for job in (("normal", "good", "U7", 3), ("all scenarios", "twice", "U4", 11),
                    ("normal", "late bug", "U7", 20)):
            self.assertEqual(rows[(*job[:3], str(job[3]))], [str(v) for v in run17(job)[:-1]])

    def test_invalid(self):
        for arguments in (("other",), ("U3",), ("U1", 2), ("U1", 0, Limits(aging=.3)),
                          ("U1", 0, Limits(offline=1)), ("U2", 0, Limits(), "R3")):
            with self.assertRaises(ValueError):
                simulate_site(*arguments)


if __name__ == "__main__":
    unittest.main()
