import csv
import heapq
import unittest
from pathlib import Path
from random import Random

from factory.fleet import (HANDLE, RULES, job_ticks, make_jobs, rings, roads, routes, simulate_fleet, stuck)
from experiments.w09_fleet import LOADS, ROBOTS, SEEDS, run

RESULTS = Path(__file__).parent.parent / "results"


def reference(rule, starts, jobs, seed):
    """Independent event-driven model without traffic. Returns pickups and drops in order."""
    choose = Random(f"dispatch-{seed}")
    idle, events, waiting = dict(enumerate(starts)), [], []
    pickups, drops, upcoming = [], [], 0
    while upcoming < len(jobs) or events:
        now = min([e[0] for e in events[:1]] + [j[0] for j in jobs[upcoming:upcoming + 1]])
        while events and events[0][0] == now:
            _, r, cell = heapq.heappop(events)
            idle[r] = cell
            drops.append(now)
        while upcoming < len(jobs) and jobs[upcoming][0] == now:
            waiting.append(jobs[upcoming])
            upcoming += 1
        while waiting and idle:
            if rule == "random":
                j, r = 0, choose.choice(sorted(idle))
            else:
                pool = waiting if rule == "pair" else waiting[:1]
                _, j, r = min((routes(p)[0][idle[r]], j, r)
                              for j, (_, p, _) in enumerate(pool) for r in idle)
            arrival, pickup, drop = waiting.pop(j)
            reached = now + routes(pickup)[0][idle.pop(r)]
            pickups.append((arrival, reached))
            heapq.heappush(events, (reached + 2 * HANDLE + routes(drop)[0][pickup], r, drop))
    return pickups, drops


class FleetTest(unittest.TestCase):
    def test_roads_and_routes_by_hand(self):
        # 4x4: row 0 runs right, column 3 down, row 3 left, column 0 up.
        out = roads(4)
        self.assertEqual([out[c] for c in (0, 3, 15, 12)], [(1,), (7,), (14,), (8,)])
        distance, ahead = routes(1, 4)
        self.assertEqual((distance[0], ahead[0]), (1, (1,)))
        self.assertEqual(distance[2], 7)     # just past it: 2, 3, 7, 6, 5, 4, 0, 1
        self.assertTrue(all(None not in routes(t)[0] for t in range(400)))

    def test_job_ticks(self):
        cells = range(16)
        far = [routes(b, 4)[0][a] for a in cells for b in cells]
        self.assertAlmostEqual(job_ticks(4), sum(far) / 256 + sum(far) / 240 + 10)

    def test_one_job_by_hand(self):
        # At cell 0; pickup at 3 (3 moves), drop at 7 (1 move). Arrives at tick 1.
        s = simulate_fleet("nearest", 1, jobs=[(1, 3, 7)], starts=[0], ticks=20, warmup=0, size=4)
        self.assertEqual((s.done, s.waits, s.empty_moves, s.loaded_moves), (1, [3], 3, 1))
        for ticks, done in ((14, 0), (15, 1)):     # 1 + 3 + 5 + 1 + 5
            s = simulate_fleet("nearest", 1, jobs=[(1, 3, 7)], starts=[0], ticks=ticks, warmup=0, size=4)
            self.assertEqual(s.done, done)

    def test_rules_by_hand(self):
        # One robot at 0; the older job is 3 away, the newer 1 away.
        jobs = [(1, 3, 7), (1, 1, 2)]
        waits = [simulate_fleet(rule, 1, jobs=jobs, starts=[0], ticks=99, warmup=0, size=4).waits
                 for rule in ("nearest", "pair")]
        self.assertEqual(waits[0][0], 3)
        self.assertEqual(waits[1][0], 1)
        # Robots 7 and 1 cells from the pickup: nearest sends the second.
        s = simulate_fleet("nearest", 2, jobs=[(1, 1, 5)], starts=[2, 0], ticks=30, warmup=0, size=4)
        self.assertEqual(s.waits, [1])

    def test_without_traffic_matches_reference(self):
        for rule in RULES:
            for load in (.6, 1.1):
                with self.subTest(rule=rule, load=load):
                    jobs = make_jobs(12, load, 3, ticks=2000)
                    starts = Random(9).sample(range(400), 12)
                    s = simulate_fleet(rule, 12, jobs=jobs, starts=starts, seed=3, traffic=False,
                                       ticks=2000, warmup=0)
                    pickups, drops = reference(rule, starts, jobs, 3)
                    waits = [b - a for a, b in pickups if b <= 2000]
                    self.assertEqual(sorted(s.waits[:len(waits)]), sorted(waits))
                    self.assertEqual(s.unserved, len(jobs) - len(waits))
                    self.assertEqual(s.done, sum(0 < d <= 2000 for d in drops))

    def test_robots_follow_roads_and_never_share_a_cell(self):
        for robots, work in ((20, {"load": .5}), (60, {"pool": 50}), (390, {"pool": 50})):
            with self.subTest(robots=robots):
                trace = []
                simulate_fleet("nearest", robots, seed=1, release=True, ticks=600, warmup=0,
                               trace=trace, **work)
                self.assertEqual(len(trace), 601)
                for before, after in zip(trace, trace[1:]):
                    self.assertEqual(len(set(after)), robots)
                    for a, b in zip(before, after):
                        self.assertTrue(a == b or b in roads()[a])

    def test_idle_robot_makes_way(self):
        # Robot 1 idles at 1 and is pushed to 2, the drop-off, so it is in the way twice.
        s = simulate_fleet("nearest", 2, jobs=[(1, 0, 2)], starts=[0, 1], ticks=40, warmup=0, size=4)
        self.assertEqual((s.done, s.blocked, s.locked_at), (1, 2, None))

    def test_full_ring_deadlocks_and_is_released(self):
        # 2x2 is a single ring. Full, nobody can move; the controller turns it.
        for release in (False, True):
            s = simulate_fleet("nearest", 4, jobs=[(0, c, c ^ 3) for c in range(4)],
                               starts=[0, 1, 2, 3], ticks=60, warmup=0, size=2, release=release)
            self.assertEqual((s.done, s.locked_at), (4, None) if release else (0, 10))

    def test_stuck_and_rings_by_hand(self):
        owner = {10: 0, 11: 1, 12: 2, 13: 3}
        wants = {0: (11,), 1: (12,), 2: (11,), 3: (10,)}
        self.assertEqual(stuck(wants, owner), {0, 1, 2, 3})
        self.assertEqual(rings(wants, owner), [{1: 12, 2: 11}])   # 0 and 3 only queue behind
        wants[2] = (11, 14)                                     # 14 is free
        self.assertEqual(stuck(wants, owner), set())

    def test_same_seed_same_result(self):
        a, b = (simulate_fleet("pair", 20, load=.8, seed=4, ticks=2000) for _ in range(2))
        self.assertEqual(a, b)

    def test_published_shifts_reproduce(self):
        for kind, levels, modes, cases in (
                ("load", LOADS, 2, [("random", 1.1, "off", 29), ("pair", .8, "release", 7)]),
                ("size", ROBOTS, 1, [("nearest", 60, "release", 11), ("pair", 100, "release", 0)])):
            with open(RESULTS / f"w9_{kind}_shifts.csv", newline="") as f:
                rows = {tuple(r[:4]): r for r in csv.reader(f)}
            self.assertEqual(len(rows) - 1, len(RULES) * len(levels) * modes * len(SEEDS))
            for case in cases:
                self.assertEqual(rows[tuple(map(str, case))], [str(v) for v in run((kind, *case))])

    def test_invalid(self):
        for arguments in (("other", 5, 1), ("pair", 0, 1), ("pair", 5), ("pair", 5, 1, 50)):
            with self.assertRaises(ValueError):
                simulate_fleet(*arguments)
        with self.assertRaises(ValueError):
            roads(5)


if __name__ == "__main__":
    unittest.main()
