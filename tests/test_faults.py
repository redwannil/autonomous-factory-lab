import unittest
from random import Random
from statistics import mean

from factory.charging import charge_after, charge_minutes, simulate_charging
from factory.site import (AREAS, REAL_RATE, STATES, Bug, Evidence, Extra, Faults, Floor, Limits, Plan, simulate_site)


class FaultTest(unittest.TestCase):
    def runs(self, faults, seeds=6, **settings):
        return [simulate_site(failure=REAL_RATE, faults=faults, staff=300, seed=s,
                              **{"limits": Limits()} | settings) for s in range(seeds)]

    def test_clusters_keep_the_failure_rate(self):
        for cluster in (1, 2, 5):
            got = [x.failures / x.attempts for x in self.runs(Faults(cluster=cluster), 10)]
            self.assertAlmostEqual(mean(got) / REAL_RATE, 1, delta=.05)

    def test_mean_repair(self):
        for faults in (Faults(cluster=1), Faults(cluster=1, varied=False), Faults(respond=0)):
            expected = faults.respond + faults.small * (1 - faults.hardware) + faults.long * faults.hardware
            got = [x.used["in_repair"] / (x.failures - x.in_repair / 2) for x in self.runs(faults, 10)]
            self.assertAlmostEqual(mean(got) / expected, 1, delta=.08)

    def test_every_robot_minute_is_counted_once(self):
        limits = Limits(True, .3, .02, .005, .01, .01, .001, .001, 1, .05, 60, .5, .1, 1.2, .01)
        x = simulate_site("U1", REAL_RATE, limits, failure=REAL_RATE, faults=Faults(), seed=4)
        self.assertEqual(sum(x.used.values()), 1000 * 2880)
        self.assertEqual(set(x.used), set(STATES))
        self.assertEqual(x, simulate_site("U1", REAL_RATE, limits, failure=REAL_RATE, faults=Faults(), seed=4))

    def test_short_gaps_cost_nothing_with_work_in_hand(self):
        none = simulate_site(failure=REAL_RATE, faults=Faults(), limits=Limits(), seed=1)
        gaps = simulate_site(failure=REAL_RATE, faults=Faults(), limits=Limits(offline=.01), seed=1)
        self.assertEqual(none.successes, gaps.successes)
        bare = simulate_site(failure=REAL_RATE, faults=Faults(), limits=Limits(offline=.01), seed=1, buffer=0)
        self.assertLess(bare.successes, none.successes)

    def test_floor(self):
        floor = Floor(((0, 1), (2, .5), (10, .1)))
        for standing, left in ((0, 1), (1, .75), (2, .5), (6, .3), (10, .1), (99, .1)):
            self.assertAlmostEqual(floor.left(standing), left)

        def shift(floor, **settings):
            return simulate_site(failure=REAL_RATE, faults=Faults(), limits=Limits(charging=True), staff=13,
                                 seed=2, floor=floor, **settings)
        plain = shift(None)
        self.assertEqual(plain, shift(Floor(((0, 1), (99, 1)))))               # nobody is held up
        held, towed = shift(floor), shift(floor._replace(tow=True))
        self.assertLess(held.successes, towed.successes)
        self.assertLess(towed.successes, plain.successes)
        for x in (held, towed):
            self.assertEqual(sum(x.used.values()), 1000 * 2880)
            self.assertGreater(x.used["idle"], 0)
        # Nobody else works while one robot stands: the output is that of areas without any
        self.assertLess(shift(Floor(((0, 1), (1, 0)))).successes, .8 * plain.successes)

    def test_leaving_the_charger_early(self):
        def shift(leave, chargers=240, **settings):
            return simulate_site(limits=Limits(charging=True), failure=0., new_failure=0., chargers=chargers,
                                 leave=leave, seed=4, **settings)
        full, most = shift(1), shift(.8)
        for x in (full, most):
            self.assertEqual(sum(x.used.values()), 1000 * 2880)
        # Share of time at work without queues, with a mean run of 384 or 288 minutes
        for x, run, plug in ((full, 384, 105), (most, 288, 65)):
            self.assertEqual(x.waiting, 0)
            self.assertAlmostEqual(x.used["working"] / 1000 / 2880, run / (run + plug), delta=.01)
        # Too few chargers: the work done is what they can deliver, and what was charged before
        few = shift(.8, 100)
        self.assertAlmostEqual(few.used["working"] / 1000 / 2880, .1 * 288 / 65, delta=.03)
        for leave in (.2, 1.1):
            with self.assertRaises(ValueError):
                shift(leave)
        with self.assertRaises(ValueError):
            simulate_site(leave=.8)

    def test_bad_faults_are_refused(self):
        for wrong in (Faults(cluster=.5), Faults(hardware=2), Faults(small=0), Faults(gap=0)):
            with self.assertRaises(ValueError):
                simulate_site(faults=wrong)
        self.assertGreater(AREAS, 1)

    def test_tapered_charging(self):
        self.assertAlmostEqual(charge_minutes(.2, .8), 60)
        self.assertAlmostEqual(charge_minutes(.2, 1), 100)
        self.assertAlmostEqual(charge_after(.2, charge_minutes(.2, .95)), .95)
        # One robot: 384 minutes of work, 5 + 100 on the charger, and again
        x = simulate_charging(chargers=1, robots=1, minutes=960, spread=0, tapered=True)
        self.assertAlmostEqual(x.work, 384 + (960 - 384 - 105 - 0) - max(0, 960 - 384 - 105 - 384))

    def test_evidence_by_hand(self):
        # Equal groups, every failure on the new version (docs/references/fulltext-updates.md, 2.1)
        e = Evidence()
        e.start()                                # weight 1/2
        levels = []
        for _ in range(11):
            e.failure(True, .5)
            levels.append(e.level)
        self.assertAlmostEqual(2 * levels[8], 74.7, places=1)
        self.assertAlmostEqual(2 * levels[9], 128.4, places=1)
        self.assertEqual([v >= 100 for v in levels], [False] * 10 + [True])

    def test_evidence_seldom_reaches_the_limit_by_chance(self):
        hits = 0
        for seed in range(400):
            rng, e = Random(seed), Evidence()
            for i in range(300):
                if i % 30 == 0:
                    e.start()
                share = rng.uniform(.1, .95)
                e.failure(rng.random() < share, share)
                if e.level >= 20:                # alpha 5%
                    hits += 1
                    break
        self.assertLess(hits / 400, .05)

    def test_plan_keeps_robots_back_and_stops_a_bad_version(self):
        limits = Limits(charging=True)

        def update(bug=None, **plan):
            return simulate_site("U8", REAL_RATE, limits, "R2", failure=REAL_RATE, faults=Faults(), bug=bug,
                                 plan=Plan(**plan), staff=13, seed=3)
        good = update()
        self.assertEqual((good.stop_batch, good.on_new), (0, 970))
        self.assertEqual(update(held=100).on_new, 900)
        bad = update(Bug(10))
        self.assertGreater(bad.stop_batch, 0)
        self.assertEqual(bad.on_new, 0)
        self.assertLess(bad.exposed, 500)

    def test_bug_starts_late_and_only_on_some(self):
        def failures(bug):
            return sum(simulate_site("U1", REAL_RATE, Limits(), "R2", failure=REAL_RATE, faults=Faults(),
                                     bug=bug, staff=300, seed=s).failures for s in range(4))
        plain = failures(None)
        # At work from about minute 125 of 2,880; from 24 hours after that, half as long
        self.assertAlmostEqual(failures(Bug(3)) / plain, 1 + 2 * 2755 / 2880, delta=.15)
        self.assertAlmostEqual(failures(Bug(3, 1440)) / plain, 1 + 2 * 1315 / 2880, delta=.15)
        self.assertAlmostEqual(failures(Bug(3, 0, .5)) / plain, 1 + 2755 / 2880, delta=.15)
        for wrong in (dict(bug=Bug(.5)), dict(plan=Plan()), dict(bug=Bug(2, 0, 0.))):
            with self.assertRaises(ValueError):
                simulate_site("U1", limits=Limits(charging=True), **wrong)

    def test_extra_crew(self):
        limits, visits = Limits(charging=True), []

        def shift(extra, staff=6, seed=1, visits=None):
            return simulate_site(failure=REAL_RATE, faults=Faults(), limits=limits, staff=staff, extra=extra,
                                 seed=seed, visits=visits)
        few, helped, many = shift(None), shift(Extra(6, 1, 1, 2880), visits=visits), shift(None, 12)
        self.assertEqual(sum(helped.used.values()), 1000 * 2880)
        self.assertGreaterEqual(min(helped.waits), 0)
        self.assertEqual(len(visits), 1)
        # Called at the first robot that waits, they do as well as if they had always been there
        self.assertLess(mean(helped.waits), mean(few.waits) / 10)
        self.assertAlmostEqual(helped.successes / many.successes, 1, delta=.002)
        self.assertEqual(shift(None, 30), shift(Extra(5, 60, 900), 30))          # never called
        leaving = shift(Extra(6, 30, 40, 120), visits=(again := []))             # they come and go
        self.assertGreater(len(again), 1)
        self.assertTrue(all(b - a <= 120 for a, b in again))
        self.assertEqual(sum(leaving.used.values()), 1000 * 2880)
        self.assertGreater(leaving.successes, few.successes)
        with self.assertRaises(ValueError):
            simulate_site(extra=Extra(0))


if __name__ == "__main__":
    unittest.main()
