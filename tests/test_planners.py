import csv
import unittest
from math import ceil
from pathlib import Path
from random import Random

from experiments.w20_planners import CREWS, FLOORS, MODES, WINDOW, run
from factory.fleet import roads, routes
from factory.plant import NOTICE, simulate_plant
from factory.planners import FAR, PLANNERS, Windowed, distances, pibt, resolve
from factory.twoway import TWO_WAY

RESULTS = Path(__file__).parent.parent / "results"


def published(name):
    with open(RESULTS / name, newline="") as f:
        return list(csv.DictReader(f))


class PlannersTest(unittest.TestCase):
    def test_resolve_by_hand(self):
        def moves(wants, position, rank=lambda r: -r):
            return resolve(wants, {c: r for r, c in position.items() if c is not None}, rank, position)
        # A convoy moves together; if its head stays, so does everyone.
        self.assertEqual(moves({1: "b", 2: "a"}, {1: "a", 2: "x"}), {1: "b", 2: "a"})
        self.assertEqual(moves({1: "b", 2: "a"}, {1: "a", 2: "x", 3: "b"}), {})
        # Two want one empty cell: the higher rank wins. A robot from outside (no cell) may enter.
        self.assertEqual(moves({1: "c", 2: "c"}, {1: "a", 2: "b"}), {1: "c"})
        self.assertEqual(moves({1: "c"}, {1: None}), {1: "c"})
        # A closed ring turns even if a robot outside with a higher rank wants one of its cells.
        ring = {1: "b", 2: "c", 3: "a", 0: "b"}
        self.assertEqual(moves(ring, {1: "a", 2: "b", 3: "c", 0: "x"}), {1: "b", 2: "c", 3: "a"})

    def test_distances(self):
        self.assertEqual(distances(10, frozenset(), 4), routes(10, 4)[0])
        # 1-5-9-10 usually; with 5 closed 1-2-3-7-11-15-14-10. The target itself may be closed.
        self.assertEqual((distances(10, frozenset(), 4)[1], distances(10, frozenset({5}), 4)[1]), (3, 7))
        self.assertEqual(distances(10, frozenset({10}), 4), routes(10, 4)[0])
        # 3 can only be entered from 2: closed off, the usual distance and FAR more.
        self.assertEqual(distances(3, frozenset({2}), 4)[1], FAR + 2)

    def test_pibt_pushes_by_hand(self):
        # 4 x 4 floor. Robot 1 at 5 stands in the way of robot 0 (1 to 9) and wants 6 itself is not
        # reachable: 5 leads to 9 and 4. It inherits the priority and clears the way.
        position, target = {0: 1, 1: 5}, {0: 9, 1: 4}
        got = pibt(target, position, {1: 0, 5: 1}, lambda r: -r, frozenset(), 4)
        self.assertEqual(got, {0: 5, 1: 4})
        # A standing robot cannot be pushed; the other waits or goes round, never into it.
        got = pibt({0: 9}, {0: 1, 1: 5}, {1: 0, 5: 1}, lambda r: -r, frozenset(), 4)
        self.assertNotEqual(got.get(0), 5)

    def test_plans_do_not_meet(self):
        # Random robots on an empty floor: planned together, no two in one cell in any tick.
        rng = Random(3)
        for _ in range(20):
            cells = rng.sample(range(400), 80)
            position = dict(enumerate(cells[:40]))
            target = dict(enumerate(cells[40:]))
            planner = Windowed()
            planner.next_cells(target, position, {c: r for r, c in position.items()}, lambda r: -r,
                               frozenset(), 0, None, set())
            if planner.failed:
                continue
            for t in range(1, WINDOW // 2):
                at = [cells[t] for _, _, _, cells in planner.plans.values() if t < len(cells)]
                self.assertEqual(len(at), len(set(at)))

    def test_moves_follow_roads_and_nobody_shares_a_cell(self):
        for mode in ({"follow": True}, *({"planner": p} for p in PLANNERS)):
            for size in FLOORS.values():
                trace, gates, went = [], set(), 0
                simulate_plant(50, 2, 13, "move_first", seed=5, failure=.01, ticks=2000, size=size,
                               trace=trace, **mode)
                for before, after in zip(trace, trace[1:]):
                    here = [c for c in after if c is not None]
                    self.assertEqual(len(here), len(set(here)))
                    for a, b in zip(before, after):
                        if a is not None and b is not None and a != b:
                            self.assertIn(b, roads(size)[a])
                            went += 1
                self.assertGreater(went, 20_000)

    def test_one_robot_needs_no_planner(self):
        for size in FLOORS.values():
            done = {simulate_plant(1, None, seed=4, ticks=9000, size=size, **mode).done
                    for mode in MODES.values()}
            self.assertEqual(len(done), 1)

    def test_nobody_knows_of_a_failure_before_the_alarm(self):
        # Handling takes 2 ticks longer here than it takes until the alarm. Until then a failed robot
        # looks like one that handles on, so every robot must move exactly as without failures.
        # Every tenth stop fails, so several robots stand in the way when the first alarm comes.
        for mode in ({"planner": "pibt"}, {"planner": "windowed"}, {"route": "queues", "follow": True}):
            for seed in range(15):
                with self.subTest(mode=mode, seed=seed):
                    def go(failure, ticks, trace=None):
                        return simulate_plant(80, 2, seed=seed, failure=failure, handling=NOTICE + 2,
                                              warmup=0, ticks=ticks, trace=trace, **mode)
                    low, high = 1, 100                   # the tick after the first failure
                    self.assertGreater(go(.2, high).failures, 0)
                    while low < high:
                        middle = (low + high) // 2
                        down = go(.2, middle).used["waiting_for_staff"]
                        low, high = (low, middle) if down else (middle + 1, high)
                    failing, sound = [], []
                    go(.2, low + 40, failing)
                    go(0, low + 40, sound)
                    differs = next(t for t, (a, b) in enumerate(zip(failing, sound)) if a != b)
                    self.assertGreater(differs, low - 1 + NOTICE)
                    self.assertLessEqual(differs, low + NOTICE + 4)

    def test_failures_cost_output(self):
        for planner in PLANNERS:
            for size, n in ((20, 60), (TWO_WAY, 38)):
                free, hit = (simulate_plant(n, staff, ceil(n / 4), seed=1, size=size, planner=planner,
                                            failure=.003).done for staff in (None, 1))
                self.assertLess(hit, free)

    def test_published(self):
        rows = {tuple(list(r.values())[:7]): list(r.values())[7:] for r in published("w20_shifts.csv")}
        for job in (("one-way", 60, *CREWS[1], .001, "pibt", 3), ("two-way", 38, *CREWS[2], .001, "windowed", 8),
                    ("two-way", 51, *CREWS[1], .0001, "queues", 0)):
            self.assertEqual(rows[tuple(map(str, job))], [str(v) for v in run((*job, WINDOW))])
        w14 = {(r["robots"], r["staff"], r["clear"], r["seed"]): r["per_hour"]
               for r in published("w14_shifts.csv") if r["route"] == "queues"}
        same = [k for k in rows if k[0] == "one-way" and k[4] == "0.001" and k[5] == "queues, no following"
                and (k[1], k[2], k[3], k[6]) in w14]
        self.assertGreaterEqual(len(same), 300)
        for k in same:
            self.assertEqual(rows[k][0], w14[k[1], k[2], k[3], k[6]])

    def test_invalid(self):
        for arguments in ({"planner": "other"}, {"planner": "windowed", "window": 1}):
            with self.assertRaises(ValueError):
                simulate_plant(5, **arguments)


if __name__ == "__main__":
    unittest.main()
