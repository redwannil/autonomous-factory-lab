import csv
import unittest
from pathlib import Path

from factory.benchmark import FIGURE, PUBLISHED, as_published, dead_ends, grid, reached, throughput

RESULTS = Path(__file__).resolve().parent.parent / "results"


class BenchmarkTests(unittest.TestCase):
    def test_public_map(self):
        cells = grid()
        self.assertEqual(len(cells), 922)                # as published
        for a, near in enumerate(cells):
            for b in near:
                self.assertIn(a, cells[b])

    def test_published_rows_repeat_and_are_close_to_the_paper(self):
        self.assertEqual(throughput(100, 1), throughput(100, 1))
        with open(RESULTS / "w20_benchmark.csv", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([int(r["robots"]) for r in rows], list(PUBLISHED))
        for r in rows:
            self.assertLess(abs(float(r["ours"]) / float(r["published_about"]) - 1), .15)

    def test_dead_ends_stop_everyone(self):
        cells = grid()
        self.assertEqual(len(dead_ends()), 7)
        left = [[b for b in near if b not in dead_ends()] for a, near in enumerate(cells) if a not in dead_ends()]
        self.assertGreaterEqual(min(map(len, left)), 2)
        halt, on = reached(200, 1000, 700), reached(200, 1000, 700, avoid=dead_ends())
        self.assertEqual((halt[-1], len(halt)), (0, 7))
        self.assertGreater(on[-1], .9 * on[1])
        self.assertEqual(sum(reached(100, 1, 200)) / 200, throughput(100, 1, 200))

    def test_the_published_programs_rules(self):
        self.assertEqual(list(FIGURE), list(PUBLISHED))
        for n, (value, _) in FIGURE.items():
            self.assertLess(abs(value - PUBLISHED[n]), .1)
        counted, real = as_published(100, 5000, 200)
        self.assertLess(real, counted)                       # the last goals count again and again
        self.assertLess(abs(real - throughput(100, 5000, 200)), .6)


if __name__ == "__main__":
    unittest.main()
