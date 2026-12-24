"""calculator.html must give the same numbers as Python for the same seed."""
import contextlib
import csv
import io
import json
import os
import re
import shutil
import subprocess
import unittest
from pathlib import Path
from random import Random

import cli
from experiments.w03_line import PLANS

ROOT = Path(__file__).parent.parent
ROWS = {"staffing": cli.staffing_row, "charging": cli.charging_row, "line": cli.line_row}
HARNESS = """
const input = JSON.parse(require("fs").readFileSync(0, "utf8"));
const out = {
  rows: input.cases.map(([name, seed, params]) => Models[name](seed, params)),
  draws: input.seeds.map(s => { const r = new Models.Random(s); return [r.random(), r.uniform(.5, 1.5), r.expovariate(.25)]; }),
  rounded: input.rounding.map(([x, d]) => Models.round(x, d)),
};
console.log(JSON.stringify(out));
"""


def published(name):
    with open(ROOT / "results" / name, newline="") as f:
        return list(csv.DictReader(f))


def one_per_scenario(rows, keys):
    """Rotate the seed so the sample is not always seed 0."""
    groups = {}
    for row in rows:
        groups.setdefault(tuple(row[k] for k in keys), []).append(row)
    return [group[i * 7 % len(group)] for i, group in enumerate(groups.values())]


def published_cases():
    """(model, seed, parameters, published row) for one shift of every scenario."""
    out = []
    for r in one_per_scenario(published("shifts.csv"), ("staff", "recovery_pct", "recovery_min")):
        out.append(("staffing", r, dict(robots=1000, staff=int(r["staff"]), failure_pct=.1, minutes=1200,
                                        recovery_pct=int(r["recovery_pct"]), recovery_minutes=int(r["recovery_min"]))))
    for r in one_per_scenario(published("w2_shifts.csv"), ("strategy", "chargers", "start")):
        out.append(("charging", r, dict(strategy=r["strategy"], chargers=int(r["chargers"]), robots=1000,
                                        minutes=1200, spread_pct=10, start=r["start"])))
    for r in one_per_scenario(published("w3_shifts.csv"), ("plan", "robots", "variation")):
        out.append(("line", r, dict(robots=int(r["robots"]), variation=r["variation"],
                                    stations=PLANS[r["plan"]], minutes=1200)))
    return [(name, int(r["seed"]), params, r) for name, r, params in out]


def random_cases():
    rng = Random("calculator-parity")
    out = []
    for _ in range(7):
        out.append(("staffing", rng.randrange(10**6), dict(
            robots=rng.randint(1, 900), staff=rng.randint(1, 30), failure_pct=round(rng.uniform(0, 3), 3),
            minutes=rng.randint(1, 900), recovery_pct=round(rng.uniform(0, 100), 1),
            recovery_minutes=round(rng.uniform(0, 12), 2))))
        out.append(("charging", rng.randrange(10**6), dict(
            strategy=rng.choice("ABC"), chargers=rng.randint(1, 200), robots=rng.randint(1, 900),
            minutes=rng.randint(1, 2880), spread_pct=round(rng.uniform(0, 90), 1),
            start=rng.choice(("full", "random")))))
        out.append(("line", rng.randrange(10**6), dict(
            robots=rng.randint(1, 60), variation=rng.choice(("none", "medium", "high")), minutes=rng.randint(180, 2880),
            stations=tuple((round(rng.uniform(.1, 9), 1), rng.randint(1, 6)) for _ in range(4)))))
    return out


class CliTest(unittest.TestCase):
    def run_cli(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cli.main(args)
        return list(csv.DictReader(io.StringIO(out.getvalue())))

    def test_matches_baseline(self):
        with open(ROOT / "baseline.csv", newline="") as f:
            for want in csv.DictReader(f):
                got, = self.run_cli("staffing", "--staff", want["staff"])
                self.assertEqual({k: got[k] for k in want if k != "staff"},
                                 {k: v for k, v in want.items() if k != "staff"})

    def test_seed_range_and_stations(self):
        rows = self.run_cli("line", "--stations", "1x1,4x4,2x2,1x1", "--robots", "24", "--seeds", "0-2")
        want = [r for r in published("w3_shifts.csv")
                if (r["plan"], r["robots"], r["variation"]) == ("S2+1", "24", "medium")][:3]
        self.assertEqual([r["per_hour"] for r in rows], [r["per_hour"] for r in want])

    def test_bad_input_exits(self):
        for args in (["staffing", "--staff", "0"], ["line", "--minutes", "100"], ["charging", "--seeds", "9-1"]):
            with self.subTest(args), contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                self.run_cli(*args)


class CalculatorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        node = shutil.which("node")
        if not node:
            if os.environ.get("CI"):
                raise RuntimeError("Node.js is required in CI to check calculator.html")
            raise unittest.SkipTest("Node.js not found: calculator.html was NOT compared with Python")
        page = (ROOT / "calculator.html").read_text(encoding="utf-8")
        cls.page = page
        models = re.search(r'<script id="models">(.*?)</script>', page, re.S).group(1)
        with open(ROOT / "baseline.csv", newline="") as f:
            cls.baseline = list(csv.DictReader(f))
        cls.published, cls.random = published_cases(), random_cases()
        cases = [("staffing", 42, dict(robots=1000, staff=int(r["staff"]), failure_pct=.1, minutes=1200,
                                       recovery_pct=0, recovery_minutes=2)) for r in cls.baseline]
        cases += [c[:3] for c in cls.published] + cls.random
        cls.seeds = [0, 42, 999999, 2**32, 2**40 + 5, "recovery-7", "line-3-2", "x" * 200]
        cls.rounding = [(.125, 2), (.375, 2), (2.5, 0), (3.5, 0), (.5, 0), (2.675, 2), (1e6 + .5, 0), (0.05, 1), (7, 2)]
        payload = json.dumps({"cases": cases, "seeds": cls.seeds, "rounding": cls.rounding})
        done = subprocess.run([node, "-e", models + HARNESS], input=payload, capture_output=True,
                              text=True, check=True, timeout=120)
        cls.out = json.loads(done.stdout)

    def test_random_stream_is_pythons(self):
        for seed, got in zip(self.seeds, self.out["draws"]):
            rng = Random(seed)
            want = [rng.random(), rng.uniform(.5, 1.5), rng.expovariate(.25)]
            self.assertEqual(got[:2], want[:2], seed)
            self.assertAlmostEqual(got[2], want[2], places=12)

    def test_rounding_is_pythons(self):
        self.assertEqual(self.out["rounded"], [round(x, d) for x, d in self.rounding])

    def test_baseline(self):
        for want, got in zip(self.baseline, self.out["rows"]):
            self.assertEqual([got[k] for k in ("successes", "failures", "mean_wait_min")],
                             [float(want[k]) for k in ("successes", "failures", "mean_wait_min")])

    def test_every_published_scenario(self):
        self.assertEqual(len(self.published), 15 + 18 + 84)
        start = len(self.baseline)
        for (name, seed, params, want), got in zip(self.published, self.out["rows"][start:]):
            with self.subTest(model=name, seed=seed, **params):
                self.assertEqual(got, {k: float(want[k]) for k in got})

    def test_random_parameters(self):
        start = len(self.baseline) + len(self.published)
        self.assertEqual(len(self.out["rows"]), start + len(self.random))
        for (name, seed, params), got in zip(self.random, self.out["rows"][start:]):
            with self.subTest(model=name, seed=seed, **params):
                self.assertEqual(got, ROWS[name](seed, **params))

    def test_page_is_self_contained(self):
        self.assertNotRegex(self.page, r"https?://|@import|<link|src=")


if __name__ == "__main__":
    unittest.main()
