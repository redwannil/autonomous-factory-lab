import csv
import unittest
from collections import Counter
from pathlib import Path
from random import Random

from experiments.w13_robustness import paired
from experiments.w19_two_way import FLEETS, HEADER, KEY, MORE_SEEDS, SEEDS, SIZES, run
from factory.detour import ROUTES, cheapest
from factory.fleet import draw_job, rings, roads, routes, simulate_fleet, travel
from factory.plant import CLEAR, POOL, doors, simulate_plant
from factory.twoway import STREETS, TURNS, TWO_WAY, places, street_places

RESULTS = Path(__file__).parent.parent / "results"
INDEX = {place: i for i, place in enumerate(places())}


def published(name):
    with open(RESULTS / name, newline="") as f:
        return list(csv.DictReader(f))


def cells(*found):
    return [INDEX[p] for p in found]


def alone(seed, clear, ticks, fails):
    """One robot, no traffic and no charging, worked out job by job as in test_plant.py."""
    away, gates = travel(TWO_WAY), doors(TWO_WAY)
    more, cell = Random(f"jobs-{seed}"), Random(f"starts-{seed}").sample(range(256), 1)[0]
    waiting = [draw_job(more, TWO_WAY) for _ in range(POOL)]
    now = done = 0
    while True:
        near = min(range(POOL), key=lambda j: (away[cell][waiting[j][0]], j))
        job = waiting.pop(near)
        waiting.append(draw_job(more, TWO_WAY))
        for goal in job:
            now += away[cell][goal] + 5
            if fails:                            # notice, walk, repair, and the way back in
                back = min(away[g][goal] for g in gates)
                now += 15 + 60 + 300 + (30 + 1 + back if clear == "move_first" else 0)
            cell = goal
        if now > ticks:
            return done
        done += 1


class TwoWayTest(unittest.TestCase):
    def test_roads_by_hand(self):
        ahead = {p: {places()[c] for c in roads(TWO_WAY)[i]} for p, i in INDEX.items()}
        # Four roads of two lanes each way: 8 rows and 8 columns that share 64 cells.
        self.assertEqual(len(ahead), 8 * 20 + 8 * 20 - 64)
        # A crossing is a small roundabout; each cell also leads out of it along one road.
        self.assertEqual(ahead[6, 6], {(6, 5), (7, 6)})
        self.assertEqual(ahead[7, 6], {(7, 7), (8, 6)})
        self.assertEqual(ahead[7, 7], {(7, 8), (6, 7)})
        self.assertEqual(ahead[6, 7], {(6, 6), (5, 7)})
        # Between crossings: along the lane, and at every other cell round into the other one.
        self.assertEqual(ahead[6, 8], {(6, 7), (7, 8)})
        self.assertEqual(ahead[7, 8], {(7, 9)})
        self.assertEqual(ahead[6, 9], {(6, 8)})
        self.assertEqual(ahead[7, 9], {(7, 10), (6, 9)})
        self.assertEqual(ahead[8, 6], {(9, 6), (8, 7)})
        self.assertEqual(ahead[0, 0], {(1, 0)})
        self.assertEqual([places()[g] for g in doors(TWO_WAY)], [(5, 0), (15, 0)])
        self.assertEqual([divmod(g, 20) for g in doors(20)], [(5, 0), (15, 0)])

    def test_every_cell_is_reached_and_none_head_on(self):
        out = roads(TWO_WAY)
        self.assertTrue(all(None not in routes(b, TWO_WAY)[0] for b in range(256)))
        self.assertFalse([a for a in range(256) for b in out[a] if a in out[b]])
        # Cells with a single way out, where a robot is trapped when the cell ahead fails.
        self.assertEqual([sum(len(a) == 1 for a in roads(f)) for f in (TWO_WAY, 20)], [112, 40])

    def test_turning_at_every_cell(self):
        out = roads(TURNS)
        ahead = {p: {places()[c] for c in out[i]} for p, i in INDEX.items()}
        self.assertEqual(ahead[0, 3], {(0, 2), (1, 3)})      # leftward lane: straight across
        self.assertEqual(ahead[1, 3], {(1, 4), (0, 4)})      # rightward lane: one cell further on
        self.assertEqual(ahead[3, 0], {(4, 0), (3, 1)})      # and the same up and down
        self.assertEqual(ahead[3, 1], {(2, 1), (2, 0)})
        self.assertFalse([1 for a in range(256) for b in out[a] if a in out[b]])      # none head on
        self.assertTrue(all(None not in routes(b, TURNS)[0] for b in range(256)))
        self.assertEqual(sum(len(a) == 1 for a in out), 16)
        self.assertEqual(doors(TURNS), doors(TWO_WAY))

    def test_one_way_roads_further_apart(self):
        for name, cells in zip(STREETS, (280, 216, 136)):
            out, at = roads(name), street_places(name)
            self.assertEqual(len(out), cells)
            self.assertTrue(all(None not in routes(b, name)[0] for b in range(cells)))
            self.assertFalse([1 for a in range(cells) for b in out[a] if a in out[b]])
            self.assertEqual([at[g][1] for g in doors(name)], [0, 0])
        ahead = {p: {street_places("one_way_6")[c] for c in roads("one_way_6")[i]}
                 for i, p in enumerate(street_places("one_way_6"))}
        self.assertEqual(ahead[0, 1], {(0, 2)})              # the first row runs right
        self.assertEqual(ahead[4, 2], {(4, 1)})              # the second left
        self.assertEqual(ahead[4, 4], {(4, 3), (5, 4)})      # crossing: left, or down the second column
        self.assertEqual(ahead[0, 0], {(0, 1)})              # a corner leads on along the edge

    def test_way_round_by_hand(self):
        start, goal, failed = cells((7, 7), (7, 10), (7, 9))
        self.assertEqual(cheapest(start, goal, frozenset(), (), 0, TWO_WAY),
                         cells((7, 7), (7, 8), (7, 9), (7, 10)))
        # Round the block above: 6 up, 5 right, 5 down, 2 back along the other lane, 1 across.
        self.assertEqual(cheapest(start, goal, frozenset({failed}), (), 0, TWO_WAY), cells(
            (7, 7), (6, 7), (5, 7), (4, 7), (3, 7), (2, 7), (1, 7), (1, 8), (1, 9), (1, 10), (1, 11),
            (1, 12), (2, 12), (3, 12), (4, 12), (5, 12), (6, 12), (6, 11), (6, 10), (7, 10)))
        # A robot at (7, 8) is already trapped behind it, and (7, 11) is cut off when (7, 10) fails.
        self.assertIsNone(cheapest(*cells((7, 8), (7, 10)), frozenset({failed}), (), 0, TWO_WAY))
        self.assertIsNone(cheapest(*cells((7, 7), (7, 11)), frozenset(cells((7, 10))), (), 0, TWO_WAY))

    def test_ring_moves_on_together(self):
        # Four robots fill a roundabout and each wants to go halfway round it.
        ring = cells((6, 6), (7, 6), (7, 7), (6, 7))
        owner = {c: r for r, c in enumerate(ring)}
        wants = {r: (ring[(r + 1) % 4],) for r in range(4)}
        self.assertEqual(rings(wants, owner), [{r: ring[(r + 1) % 4] for r in range(4)}])
        jobs = [(0, ring[r], ring[(r + 2) % 4]) for r in range(4)]
        done = [simulate_fleet("pair", 4, jobs=jobs, starts=ring, release=release, ticks=40, warmup=0,
                               size=TWO_WAY) for release in (True, False)]
        # Loaded at tick 5, one step at each check, 10 and 20, so all have dropped off by 26.
        self.assertEqual((done[0].done, done[0].releases, done[0].locked_at), (4, 2, None))
        self.assertEqual((done[1].done, done[1].locked_at), (0, 10))

    def test_one_robot_job_by_job(self):
        for seed in range(3):
            for clear in CLEAR:
                for fails in (True, False):
                    got = simulate_plant(1, 1 if fails else None, None, clear, seed, failure=2,
                                         ticks=20_000, warmup=0, size=TWO_WAY)
                    self.assertEqual(got.done, alone(seed, clear, 20_000, fails))
                    self.assertGreater(got.done, 10)

    def test_robots_follow_roads_and_share_no_cell(self):
        gates = set(doors(TWO_WAY))
        for route in ROUTES:
            trace, moves = [], Counter()
            simulate_plant(60, 2, 15, "move_first", seed=1004, failure=.02, trace=trace, ticks=2500,
                           route=route, size=TWO_WAY)
            for before, after in zip(trace, trace[1:]):
                here = [c for c in after if c is not None]
                self.assertEqual(len(here), len(set(here)))
                for a, b in zip(before, after):
                    if a is None and b is not None:
                        self.assertIn(b, gates)
                        moves["in"] += 1
                    elif None not in (a, b) and a != b:
                        self.assertIn(b, roads(TWO_WAY)[a])
                        moves["on"] += 1
            self.assertGreater(moves["in"], 10)
            self.assertGreater(moves["on"], 1000)

    def test_without_failures_and_charging_is_w9(self):
        ours = simulate_plant(50, seed=2, ticks=3000, size=TWO_WAY)
        w9 = simulate_fleet("pair", 50, pool=POOL, seed=2, release=True, ticks=3000, size=TWO_WAY)
        self.assertEqual((ours.done, ours.used["blocked"]), (w9.done, w9.blocked))

    def test_published(self):
        rows = {tuple(r[k] for k in HEADER[:6]): list(r.values()) for r in published("w19_shifts.csv")}
        for case in ((38, 2, 1, "on_site", "queues", 4), (51, 1, 1, "move_first", "around", 7),
                     (120, 0, 0, "on_site", "fixed", 29)):
            row = [str(v) for v in run(case)]
            self.assertEqual(rows[tuple(row[:6])], row)
        groups = {}
        for key, row in rows.items():
            groups.setdefault(key[:5], []).append((int(key[5]), float(row[6])))
        self.assertEqual({len(g) for g in groups.values()}, {len(SEEDS), len(MORE_SEEDS)})
        self.assertEqual(KEY, HEADER[:5])
        for r in published("w19_clearing.csv"):
            crews = {"one_clearing_vs_two_on_site": (("1", "move_first"), ("2", "on_site")),
                     "clearing_vs_on_site_1_person": (("1", "move_first"), ("1", "on_site")),
                     "clearing_vs_on_site_2_people": (("2", "move_first"), ("2", "on_site"))}
            x, y = ([v for _, v in sorted(groups[r["robots"], s, "1", c, r["route"]])[:int(r["shifts"])]]
                    for s, c in crews[r["comparison"]])
            self.assertEqual([float(r["gain"]), float(r["margin"])], [round(v, 1) for v in paired(y, x)])

    def test_same_density_as_w14(self):
        for here, there in SIZES.items():
            self.assertEqual(here, round(there * 256 / 400))
        self.assertEqual(max(FLEETS), 120)

    def test_invalid(self):
        for robots in (0, 257):
            with self.assertRaises(ValueError):
                simulate_plant(robots, size=TWO_WAY)


if __name__ == "__main__":
    unittest.main()
