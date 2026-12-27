import unittest
from statistics import mean

from factory.charging import charge_after, charge_minutes, simulate_charging
from factory.site import AREAS, REAL_RATE, STATES, Faults, Limits, simulate_site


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


if __name__ == "__main__":
    unittest.main()
