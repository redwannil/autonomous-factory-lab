import csv
import unittest
from math import ceil
from pathlib import Path
from random import Random

from experiments.w14_detour import HEADER, QUEUE, SEEDS, run
from factory.detour import ROUTES, around, cheapest
from factory.fleet import roads, routes
from factory.plant import simulate_plant

RESULTS = Path(__file__).parent.parent / "results"


def published(name):
    with open(RESULTS / name, newline="") as f:
        return list(csv.DictReader(f))


def walk(start, goal, closed, size):
    cell, steps = start, 0
    while cell != goal:
        cell = around(goal, closed, size)[cell][0]
        steps += 1
        if steps > size * size:
            return None
        if cell in closed and cell != goal:
            return None
    return steps


class DetourTest(unittest.TestCase):
    def test_by_hand_on_four_by_four(self):
        # Row 0 runs right, column 1 down, row 1 left, column 2 up, row 2 right, column 3 down.
        # From 0 to 3 is 0-1-2-3. With 2 closed: 0-1-5-9-10-11 leads down to 15 and left to 12,
        # never back to 3, whose only ways in are 2 and the column that runs down from it.
        self.assertEqual(around(3, frozenset({2}), 4)[1], routes(3, 4)[1][1])
        self.assertIsNone(cheapest(1, 3, frozenset({2}), (), 0, 4))
        # From 1 to 10: 1-5-9-10 is the only shortest way. With 5 closed: 1-2-3-7-11-15-14-10.
        self.assertEqual(cheapest(1, 10, frozenset(), (), 0, 4), [1, 5, 9, 10])
        self.assertEqual(cheapest(1, 10, frozenset({5}), (), 0, 4), [1, 2, 3, 7, 11, 15, 14, 10])
        self.assertEqual(around(10, frozenset({5}), 4)[1], (2,))
        # The way round is 4 moves longer: taken when standing robots at 5 cost 5, not when 3.
        self.assertEqual(len(cheapest(1, 10, frozenset(), {5}, 5, 4)), 8)
        self.assertEqual(len(cheapest(1, 10, frozenset(), {5}, 3, 4)), 4)

    def test_both_planners_agree_and_stay_on_roads(self):
        rng, size, blocked = Random(1), 8, 0
        for _ in range(400):
            cells = rng.sample(range(size * size), 6)
            start, goal, closed = cells[0], cells[1], frozenset(cells[2:])
            path = cheapest(start, goal, closed, (), 0, size)
            if path is None:
                blocked += 1
                continue
            self.assertEqual(walk(start, goal, closed, size), len(path) - 1)
            self.assertFalse(closed & set(path))
            self.assertTrue(all(b in roads(size)[a] for a, b in zip(path, path[1:])))
        self.assertGreater(blocked, 5)

    def test_target_may_be_closed(self):
        self.assertEqual(around(10, frozenset({10}), 4), routes(10, 4)[1])
        self.assertEqual(cheapest(1, 10, frozenset({10}), (), 0, 4), [1, 5, 9, 10])

    def test_nothing_failed_means_no_detour(self):
        self.assertEqual(simulate_plant(60, None, 15, seed=1, route="around"),
                         simulate_plant(60, None, 15, seed=1))

    def test_one_robot_has_nothing_to_avoid(self):
        done = {simulate_plant(1, 1, seed=3, failure=.5, ticks=20_000, route=r).done for r in ROUTES}
        self.assertEqual(len(done), 1)

    def test_causes_cover_all_blocked_time(self):
        for route in ROUTES:
            causes = {}
            p = simulate_plant(60, 1, 15, seed=2, failure=.005, route=route, causes=causes)
            self.assertEqual(sum(causes.values()), p.used["blocked"])
            self.assertGreater(causes["not_noticed"], 0)
            self.assertEqual(p, simulate_plant(60, 1, 15, seed=2, failure=.005, route=route))

    def test_published(self):
        rows = {tuple(r[k] for k in HEADER[:5]): list(r.values()) for r in published("w14_shifts.csv")}
        for case in ((60, 2, "on_site", "queues", 4), (40, 1, "move_first", "around", 7)):
            row = [str(v) for v in run((*case[:4], QUEUE, case[4]))]
            self.assertEqual(rows[tuple(row[:5])], row)
        w12 = {(r["robots"], r["staff"], r["clear"], r["seed"]): r["per_hour"]
               for r in published("w12_shifts.csv") if int(r["chargers"]) == ceil(int(r["robots"]) / 4)}
        same = [k for k in rows if k[3] == "fixed" and int(k[4]) in SEEDS]
        self.assertEqual(len(same), 15 * 30)
        for robots, staff, clear, route, seed in same:
            self.assertEqual(rows[robots, staff, clear, route, seed][5], w12[robots, staff, clear, seed])

    def test_invalid(self):
        for arguments in ({"route": "other"}, {"queue": -1}):
            with self.assertRaises(ValueError):
                simulate_plant(5, **arguments)


if __name__ == "__main__":
    unittest.main()
