import csv
import unittest
from pathlib import Path

from factory.benchmark import PUBLISHED, grid, throughput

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


if __name__ == "__main__":
    unittest.main()
