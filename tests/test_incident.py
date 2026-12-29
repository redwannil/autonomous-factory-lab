import unittest
from random import Random

from factory.fleet import roads
from factory.incident import FLOORS, PLANS, WAYS, WHOLE, cut_off, simulate_incident
from factory.planners import pibt
from factory.twoway import BAYS, TWO_WAY, bays, gates, places


class IncidentTests(unittest.TestCase):
    short = dict(ticks=900, warmup=200, between=2., repair=3.)

    def test_every_bay_hangs_on_one_lane_cell(self):
        out = roads(BAYS)
        self.assertEqual(len(out), len(places()) + len(bays()))
        for bay in range(len(places()), len(out)):
            ins = [c for c in range(len(out)) if bay in out[c]]
            self.assertEqual(len(ins), 1)
            self.assertEqual(out[bay], (roads(TWO_WAY)[ins[0]][0],))
        self.assertEqual(len(set(bays().values()) | set(places())), len(out))

    def test_robots_stay_on_the_roads_and_never_share_a_cell(self):
        for floor in FLOORS.values():
            out = roads(floor)
            for plan in PLANS:
                for way in WAYS[:3 if floor == BAYS else 2]:
                    trace = []
                    simulate_incident(40, way, floor=floor, plan=plan, trace=trace, seed=3, **self.short)
                    for before, after in zip(trace, trace[1:]):
                        inside = [c for c in after if c is not None]
                        self.assertEqual(len(inside), len(set(inside)))
                        for a, b in zip(before, after):
                            if a is not None and b is not None and a != b:
                                self.assertIn(b, out[a])

    def test_runs_repeat_and_the_way_does_not_matter_without_failures(self):
        a = simulate_incident(40, "on_site", 0, seed=5, **self.short)
        self.assertEqual(a, simulate_incident(40, "on_site", 0, seed=5, **self.short))
        self.assertEqual(a, simulate_incident(40, "tow", 0, seed=5, zone=WHOLE, **self.short))
        self.assertEqual((a.failures, a.down, a.staff_busy), (0, 0, 0))

    def test_whole_floor_stands_still_while_people_are_on_it(self):
        x = simulate_incident(40, "on_site", 1, zone=WHOLE, seed=5, **self.short)
        y = simulate_incident(40, "on_site", 1, zone=0, seed=5, **self.short)
        self.assertLess(x.done, y.done)

    def test_a_robot_that_cannot_be_moved_is_repaired_on_site(self):
        x = simulate_incident(40, "tow", 2, fails=1., seed=5, **self.short)
        self.assertGreater(x.gave_up, 0)

    def test_cells_that_are_cut_off(self):
        for floor in FLOORS.values():
            self.assertEqual(cut_off(floor, frozenset()), frozenset())
            out = roads(floor)
            for c in range(0, len(out), 7):
                off = cut_off(floor, frozenset([c]))
                self.assertIn(c, off)
                self.assertLess(len(off), 12)
        gates_closed = cut_off(TWO_WAY, frozenset(gates()))
        self.assertLess(len(gates_closed), 30)

    def test_two_robots_never_change_places(self):
        import factory.planners as planners
        line = [(1,), (0, 2), (1,)]
        keep = planners.roads, planners.distances
        planners.roads = lambda size=None: line
        planners.distances = lambda t, closed=None, size=None: [abs(c - t) for c in range(3)]
        try:
            moves = pibt({0: 2, 1: 0}, {0: 0, 1: 1}, {0: 0, 1: 1}, lambda r: -r, frozenset(), None,
                         None, Random(1))
        finally:
            planners.roads, planners.distances = keep
        self.assertEqual(moves, {0: 1, 1: 2})

    def test_jobs_that_arrive(self):
        def shift(**settings):
            jobs = []
            x = simulate_incident(40, "on_site", demand=1200, delivered=jobs, seed=2, trace=(trace := []),
                                  **{**self.short, **settings})
            return x, jobs, trace
        for settings in ({}, {"dispatch": "unaware"}, {"dispatch": "later", "limit": 2}, {"staff": 0}):
            x, jobs, trace = shift(**settings)
            self.assertAlmostEqual(len(jobs), 1200 / 2, delta=100)      # half an hour
            self.assertTrue(all(took is None or took >= 10 for _, took in jobs))   # two stops of 5
            self.assertEqual(sum(took is not None for _, took in jobs), sum(x.halves))
            for cells in trace:
                inside = [c for c in cells if c is not None]
                self.assertEqual(len(inside), len(set(inside)))
        self.assertGreater(sum(took is not None for _, took in jobs), .9 * len(jobs))

    def test_broken_robots_and_the_count_of_those_down(self):
        down, trace = [], []
        x = simulate_incident(40, staff=0, broken=3, standing=down, trace=trace, seed=2, ticks=900, warmup=400)
        self.assertEqual(len(down), 900)
        self.assertEqual({(0, 0)}, set(down[:300]))
        self.assertEqual({(3, 3)}, set(down[301:]))
        for r in range(3):
            self.assertEqual(len({cells[r] for cells in trace[301:]}), 1)
        free = simulate_incident(40, staff=0, seed=2, ticks=900, warmup=400)
        self.assertLess(x.done, free.done)

    def test_wrong_input_is_refused(self):
        for wrong in (dict(way="lift"), dict(plan="magic"), dict(zone=-1), dict(way="aside", floor=20),
                      dict(fails=2.), dict(dispatch="no"), dict(demand=0), dict(limit=2), dict(demand=9, plan="fixed"), dict(slow=0)):
            with self.assertRaises(ValueError):
                simulate_incident(40, **wrong)


if __name__ == "__main__":
    unittest.main()
