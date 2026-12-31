import unittest

from factory.switch import Switch, rate, simulate_switch

QUIET = dict(help=0., broken=0.)


class SwitchTests(unittest.TestCase):
    def test_jobs_come_as_asked_and_nobody_is_late_without_an_update(self):
        x = simulate_switch(seed=1)
        want = 1000 * sum(rate(t, .65, .15) for t in range(1, 2881))
        self.assertAlmostEqual(x.jobs, want, delta=20)
        self.assertEqual((x.done, x.late, x.stopped), (x.jobs, 0, 0))
        self.assertEqual(x, simulate_switch(seed=1))
        self.assertNotEqual(simulate_switch(seed=2, busy=.72).late, simulate_switch(seed=3, busy=.72).late)

    def test_a_stop_by_hand(self):
        x = simulate_switch(Switch(900, **QUIET), seed=1)
        self.assertEqual((x.stopped, x.staff_wait), (25, 0))
        self.assertIn(x.worst_wait, (24, 25, 26))
        # A job s minutes after the stop is done after 25 + s r / c; about c = 82 of 100 robots are there
        r, c = 100 * rate(901, .65, .15), 82
        self.assertAlmostEqual(x.late / (10 * r * 10 / (1 - r / c)), 1, delta=.2)
        self.assertEqual(simulate_switch(Switch(900, prepared=True, **QUIET), seed=1).stopped, 17)

    def test_one_by_one(self):
        gap = simulate_switch(Switch(900, False, gap=10, **QUIET), seed=1)
        self.assertEqual(gap.stopped, 10 * 25 + 9 * 11)
        alone, shared = (simulate_switch(Switch(900, False), shared=s, seed=1) for s in (False, True))
        self.assertGreater(alone.late, 5000)
        self.assertEqual(shared.late, 0)
        self.assertEqual(shared.done, shared.jobs)

    def test_people_are_needed_after_the_stop(self):
        few, many = (simulate_switch(Switch(900, help=.2), staff=n, seed=1) for n in (5, 60))
        self.assertGreater(few.staff_wait, 5 * max(1, many.staff_wait))

    def test_wrong_input_is_refused(self):
        for bad in (dict(fleets=7), dict(staff=0), dict(busy=0), dict(swing=1), dict(switch=Switch(0)),
                    dict(switch=Switch(help=2))):
            with self.assertRaises(ValueError):
                simulate_switch(**bad)


if __name__ == "__main__":
    unittest.main()
