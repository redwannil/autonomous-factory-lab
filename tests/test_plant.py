import csv
import unittest
from pathlib import Path
from random import Random

from factory.fleet import draw_job, routes, simulate_fleet
from factory.plant import CLEAR, POOL, doors, simulate_plant
from experiments.w12_plant import KEY, METRICS, SEEDS, run

RESULTS = Path(__file__).parent.parent / "results"


def published(name):
    with open(RESULTS / name, newline="") as f:
        return list(csv.DictReader(f))


def alone(seed, clear, ticks, level=1., fails=False, charges=False, size=8):
    """One robot, no traffic, worked out job by job. Fails at every pickup and drop-off."""
    def moves(a, b):
        return routes(b, size)[0][a]

    more, gates = Random(f"jobs-{seed}"), doors(size)
    drain = Random(f"battery-{seed}").uniform(.9, 1.1) / 14400 if charges else 0
    cell = Random(f"starts-{seed}").sample(range(size * size), 1)[0]
    waiting = [draw_job(more, size) for _ in range(POOL)]
    now = done = 0

    def handle(at):
        if not fails:
            return 5, 5
        if clear == "on_site":
            return 15 + 60 + 300 + 5, 15 + 5           # total time, time that uses the battery
        back = min((moves(g, at), g) for g in gates)[0]
        return 15 + 60 + 30 + 300 + 1 + back + 5, 15 + back + 5

    while True:
        near = min(range(POOL), key=lambda j: (moves(cell, waiting[j][0]), j))
        pickup, drop = waiting.pop(near)
        waiting.append(draw_job(more, size))
        for goal in (pickup, drop):
            total, awake = handle(goal)
            level -= drain * (moves(cell, goal) + awake - (15 if fails else 0))
            now += moves(cell, goal) + total
            cell = goal
        if now > ticks:
            return done
        done += 1
        if charges and level <= .2:
            out, gate = min((moves(cell, g), g) for g in gates)
            level -= drain * out
            now += out + round((5 + (1 - level) * 120) * 30) + 1
            cell, level = gate, 1.


class PlantTest(unittest.TestCase):
    def test_without_failures_and_charging_is_w9(self):
        for robots in (5, 40, 80):
            with self.subTest(robots=robots):
                ours = simulate_plant(robots, seed=2, ticks=3000)
                w9 = simulate_fleet("pair", robots, pool=50, seed=2, release=True, ticks=3000)
                self.assertEqual((ours.done, ours.used["blocked"]), (w9.done, w9.blocked))

    def test_one_robot_job_by_job(self):
        for seed in range(4):
            for clear in CLEAR:
                for fails, charges in ((True, False), (False, True)):
                    with self.subTest(seed=seed, clear=clear, fails=fails):
                        level = .25 if charges else 1.
                        got = simulate_plant(1, 1 if fails else None, 1 if charges else None, clear,
                                             seed, failure=2, ticks=20_000, warmup=0, size=8,
                                             levels=[level])
                        self.assertEqual(got.done, alone(seed, clear, 20_000, level, fails, charges))
                        self.assertGreater(got.done, 10)

    def test_time_adds_up(self):
        for clear in CLEAR:
            p = simulate_plant(60, 1, 8, clear, seed=1)
            self.assertEqual(sum(p.used.values()), 60 * 6300)
            self.assertTrue(all(v >= 0 for v in p.used.values()))
            self.assertLessEqual(p.staff_busy, 6300)
            self.assertLessEqual(p.used["charging"], 8 * 6300)
            self.assertGreater(p.lowest_charge, 0)

    def test_robots_follow_roads_or_use_the_doors(self):
        trace = []
        simulate_plant(60, 2, 15, "move_first", seed=4, failure=.02, trace=trace, ticks=4000)
        gates, out, back = set(doors()), 0, 0
        for before, after in zip(trace, trace[1:]):
            here = [c for c in after if c is not None]
            self.assertEqual(len(here), len(set(here)))
            for a, b in zip(before, after):
                if a is None and b is not None:
                    self.assertIn(b, gates)
                    back += 1
                elif a is not None and b is None:
                    out += 1                       # by itself at a door, or carried off
                elif a != b:
                    self.assertEqual(routes(b)[0][a], 1)
        self.assertGreater(min(out, back), 20)

    def test_charging_share_matches_w2_cycle(self):
        # 384 minutes of work, then 5 + 96 on the charger.
        used = [simulate_plant(20, None, 20, seed=s).used["charging"] / 126_000 for s in range(40)]
        self.assertAlmostEqual(sum(used) / 40, 101 / 485, delta=.02)

    def test_too_few_chargers_limit_the_long_run(self):
        # 4 chargers keep 4 x 384 / 101 = 15.2 robots at work, from the first tick to the last.
        # One shift varies by 2.8 robots (standard deviation), hence 40 seeds.
        early = late = 0
        for seed in range(40):
            trace = []
            simulate_plant(40, None, 4, seed=seed, trace=trace)
            floor = [sum(c is not None for c in cells) for cells in trace[::50]]
            half = len(floor) // 2
            early += sum(floor[:half]) / half / 40
            late += sum(floor[half:]) / (len(floor) - half) / 40
        self.assertAlmostEqual(early, 4 * 384 / 101, delta=1.5)
        self.assertAlmostEqual(late, 4 * 384 / 101, delta=1.5)

    def test_failure_rate(self):
        plants = [simulate_plant(40, 2, seed=s) for s in range(30)]
        jobs, failures = sum(p.done for p in plants), sum(p.failures for p in plants)
        self.assertAlmostEqual(failures / jobs, .001, delta=4 * (jobs * .001) ** .5 / jobs)

    def test_published(self):
        rows = {tuple(r[k] for k in (*KEY, "seed")): r for r in published("w12_shifts.csv")}
        for case in ((60, 2, 15, "move_first"), (40, 0, 0, "on_site"), (20, 1, 4, "on_site")):
            row = [str(v) for v in run((case, 6))]
            self.assertEqual([rows[tuple(row[:5])][m] for m in METRICS], row[5:])
        w9 = {r["robots"]: r["median"] for r in published("w9_size_summary.csv")
              if (r["rule"], r["metric"]) == ("pair", "per_hour")}
        same = {r["robots"]: r["median"] for r in published("w12_summary.csv")
                if (r["staff"], r["chargers"], r["metric"]) == ("0", "0", "per_hour")}
        self.assertEqual(same, {n: w9[n] for n in same})
        self.assertEqual(len(rows) % len(SEEDS), 0)

    def test_invalid(self):
        for arguments in ((0,), (5, 0), (5, 1, 0), (5, 1, 1, "other")):
            with self.assertRaises(ValueError):
                simulate_plant(*arguments)


if __name__ == "__main__":
    unittest.main()
