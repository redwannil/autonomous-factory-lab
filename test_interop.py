import csv
import unittest
from pathlib import Path

from fleet import RULES, make_jobs, simulate_fleet
from interop import MODES, own_first, own_then_lend, simulate_interop, vendor_jobs
from interop_experiments import KEY, SEEDS, cases, run

RESULTS = Path(__file__).parent / "results"


def line_distance(cell, goal):
    return abs(cell - goal)


class InteropTest(unittest.TestCase):
    def test_everything_shared_is_w9(self):
        for rule in RULES:
            for robots, load in ((20, .95), (50, .8)):
                with self.subTest(rule=rule, robots=robots):
                    ours, log, _ = simulate_interop("shared", robots, load, seed=2, rule=rule, ticks=3000)
                    w9 = simulate_fleet(rule, robots, load=load, seed=2, release=True, ticks=3000)
                    self.assertEqual(ours, w9)
                    self.assertEqual([w for _, w in log], w9.waits)

    def test_shared_matches_published_w9(self):
        with open(RESULTS / "w9_load_summary.csv", newline="") as f:
            w9 = {r["load"]: r["median"] for r in csv.DictReader(f)
                  if (r["rule"], r["traffic"], r["metric"]) == ("pair", "release", "mean_wait_s")}
        with open(RESULTS / "w10_jobs_summary.csv", newline="") as f:
            rows = [r for r in csv.DictReader(f)
                    if (r["mode"], r["rule"], r["metric"]) == ("shared", "pair", "mean_wait_s")]
        self.assertEqual(len(rows), 9)
        for r in rows:
            self.assertEqual(r["median"], w9[r["load"]])

    def test_help_that_takes_no_time_equals_shared_traffic(self):
        a, b = (simulate_interop("separate", 40, .8, seed=1, ticks=3000, **options)[0]
                for options in ({}, {"shared_traffic": False, "help_ticks": 0}))
        self.assertEqual(a, b)

    def test_vendor_jobs(self):
        jobs = vendor_jobs(20, .8, .7, 0)
        self.assertEqual([j[:3] for j in jobs], make_jobs(20, .8, 0))
        self.assertAlmostEqual(sum(j[3] == 0 for j in jobs) / len(jobs), .7, delta=.04)
        self.assertEqual({j[3] for j in vendor_jobs(5, .8, 1, 0)}, {0})

    def test_dispatch_by_hand(self):
        # Job for vendor 1 at cell 9, then one for vendor 0 at cell 3. Robots: 0 at 8, 1 at 0.
        waiting, idle = [(0, 9, 5, 1), (0, 3, 5, 0)], {0: 8, 1: 0}
        for dispatch in (own_first, own_then_lend):
            self.assertEqual(dispatch("pair", waiting, idle, line_distance, None), (1, 0))   # 5 < 9
            self.assertEqual(dispatch("nearest", waiting, idle, line_distance, None), (0, 1))
        # Only robot 0 is free: it does its own job first, then lends.
        self.assertEqual(own_then_lend("pair", waiting, {0: 8}, line_distance, None), (1, 0))
        self.assertIsNone(own_first("pair", waiting[:1], {0: 8}, line_distance, None))
        self.assertEqual(own_then_lend("pair", waiting[:1], {0: 8}, line_distance, None), (0, 0))

    def test_separate_never_lends_and_everything_is_logged(self):
        for mode in MODES:
            fleet, log, lent = simulate_interop(mode, 20, .8, .7, seed=3, warmup=0, ticks=3000)
            self.assertEqual(len(log), len(vendor_jobs(20, .8, .7, 3, ticks=3000)))
            self.assertEqual(lent == 0, mode == "separate")
            self.assertEqual(len(log), len(fleet.waits))

    def test_ring_waits_for_a_person_by_hand(self):
        # 2x2 is one ring, here of both vendors; each drop-off is two cells on. Turned at ticks
        # 10 and 20, then 5 ticks to drop: 26. With help from tick 40 on: 40, 50, then 56.
        work = {"jobs": [(0, c, c ^ 3, 0) for c in range(4)], "starts": [0, 1, 2, 3],
                "warmup": 0, "size": 2}
        for shared, visits in ((True, 0), (False, 1)):
            done = [simulate_interop("shared", 4, 1, shared_traffic=shared, help_ticks=30,
                                     ticks=t, **work)[0] for t in (25, 26, 55, 56)]
            self.assertEqual([f.done for f in done], [0, 4, 4, 4] if shared else [0, 0, 0, 4])
            self.assertEqual(done[-1].visits, visits)
            self.assertEqual(done[-1].jammed, 0 if shared else 30)

    def test_published_shifts_reproduce(self):
        for name, group in cases().items():
            with open(RESULTS / f"w10_{name}_shifts.csv", newline="") as f:
                rows = {tuple(r[:len(KEY) + 1]): r for r in csv.reader(f)}
            self.assertEqual(len(rows) - 1, len(set(group)) * len(SEEDS))
            for case in (group[4], group[-3]):
                self.assertEqual(rows[tuple(map(str, (*case, 5)))], [str(v) for v in run((case, 5))])

    def test_invalid(self):
        for arguments in (("other", 5, .5), ("shared", 5, .5, 1.2)):
            with self.assertRaises(ValueError):
                simulate_interop(*arguments)


if __name__ == "__main__":
    unittest.main()
