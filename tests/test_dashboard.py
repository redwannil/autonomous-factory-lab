"""dashboard/index.html must give exactly the same numbers as factory/site.py."""
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import unittest
from itertools import count, product
from pathlib import Path
from random import Random

from experiments import w17_strategies as w17
from factory import charging, ota, recovery, reliability, site
from factory.gap import binomial
from factory.site import (AT_CHARGE, BUGS, MORE, NORMAL, ON_SITE, REAL_RATE, STRATEGIES, TOW, Extra, Faults, Floor,
                          Limits, Plan, simulate_site)

PAGE = Path(__file__).parent.parent / "dashboard" / "index.html"
HARNESS = """
const input = JSON.parse(require("fs").readFileSync(0, "utf8"));
const {C, STRATEGIES, AT_CHARGE, SIDE_BY_SIDE, STATES, LIMITS, NORMAL, MORE, BUGS, DEFAULTS, RATE, SITES,
       VERSIONS, RULE, FAULTS, REAL_RATE, PLAN, FLOORS} = Site;
const refused = settings => {
  try { Site.simulate(settings); return false; } catch (e) { return e instanceof RangeError; }
};
const twice = code => [Site.python(code), Site.simulate(code),
                       Site.simulate({...code, strategy: "none", plan: null, extra: null, new_failure: code.failure ?? RATE})];
console.log(JSON.stringify({
  constants: {C, STRATEGIES, AT_CHARGE, SIDE_BY_SIDE, STATES, LIMITS, NORMAL, MORE, BUGS, DEFAULTS, RATE, SITES,
              VERSIONS, RULE, FAULTS, REAL_RATE, PLAN, FLOORS},
  runs: input.runs.map(settings => Site.simulate(settings)),
  code: input.code.map(twice),
  refused: input.refused.map(refused),
  samples: input.samples.map(([seed, n, k]) => {
    const rng = new Site.Random(seed);
    return [rng.sample(Array.from({length: n}, (_, i) => i), k), rng.randint(1, n), rng.random()];
  }),
  rounded: input.rounded.map(Site.round),
  chances: input.chances.map(c => Site.binomial(...c)),
}));
"""
SMALL = {"robots": 250, "staff": 3, "chargers": 60}
HELD_STOP = 42         # a seed with which U8 notices the late bug after the rollout
EVERYTHING = {**NORMAL._asdict(), **MORE, **BUGS, "swing": .3}


def cases():
    """Every strategy and design on both sites, every scenario alone, and random mixtures."""
    seeds, out = count(), []
    for strategy, design in product(STRATEGIES, ("R1", "R2")):
        out.append(dict(strategy=strategy, design=design, new_failure=.002, seed=next(seeds),
                        **({} if design == "R2" else SMALL),
                        limits=w17.SITES["normal"]._asdict()))
        out.append(dict(strategy=strategy, design=design, seed=next(seeds), **SMALL, limits=EVERYTHING))
    for (name, value), strategy in product(EVERYTHING.items(), ("U1", "U7")):
        out.append(dict(strategy=strategy, design="R2", seed=next(seeds), **SMALL,
                        limits={"charging": True, name: value}))
    out += [dict(strategy=s, limits={"offline": .05, "conflicts": 1.}, minutes=300, seed=next(seeds))
            for s in ("none", "U1", "U2")]                             # without charging
    # U8 with its 30 held robots on a full site: the late bug stops it after the rollout.
    late = w17.SITES["normal"]._replace(late=BUGS["late"])
    out += [dict(strategy="U8", design="R2", seed=seed, limits=limits._asdict())
            for seed, limits in ((HELD_STOP, late), (43, w17.SITES["all scenarios"]))]
    out.append(dict(strategy="U4", newcomers=True, limits=NORMAL._asdict(), seed=next(seeds), **SMALL))
    rng = Random("dashboard-parity")
    for _ in range(24):
        limits = {name: value for name, value in EVERYTHING.items() if rng.random() < .5}
        limits["charging"] = True
        out.append(dict(strategy=rng.choice(STRATEGIES), design=rng.choice(("R1", "R2")), limits=limits,
                        new_failure=rng.choice((.001, .002, .01)), robots=rng.randint(131, 300),
                        staff=rng.randint(1, 8), chargers=rng.randint(20, 100), minutes=rng.randint(200, 2880),
                        seed=rng.randrange(10**6), nominal=rng.choice((None, .002)), buffer=rng.randint(0, 30),
                        newcomers=rng.random() < .5))
    # W22's failures and W23's U9, alone and together, on both kinds of site
    real = {"failure": REAL_RATE, "new_failure": REAL_RATE, "faults": Faults()._asdict()}
    u9 = {"strategy": "U8", "plan": Plan()._asdict()}
    for site_limits, (rate, bugs) in product((w17.SITES["normal"], w17.SITES["all scenarios"]),
                                             ((1, {}), (2, {}), (5, {}), (1, BUGS))):
        for way in (u9, {"strategy": "U7"}):
            out.append({**real, **way, "design": "R2", "seed": next(seeds), "new_failure": rate * REAL_RATE,
                        "limits": {**site_limits._asdict(), **bugs}})
    for _ in range(16):
        limits = {name: value for name, value in EVERYTHING.items() if rng.random() < .4} | {"charging": True}
        faults = Faults(rng.choice((0, 1 / 11, .5)), rng.choice((2., 5.)), rng.choice((30., 240.)),
                        rng.random() < .7, rng.choice((1., 2., 5.)), rng.randint(0, 6), rng.choice((2, 5, 60)))
        plan = Plan(tuple(sorted(rng.sample(range(5, 150), 3))), rng.randint(1, 40), rng.choice((.01, .5)),
                    rng.randint(10, 60), rng.random() < .5)
        way = {"plan": plan._asdict(), "strategy": "U8"} if rng.random() < .7 else {"strategy": rng.choice(STRATEGIES)}
        out.append(dict(design=rng.choice(("R1", "R2")), limits=limits, faults=faults._asdict(), failure=.002,
                        new_failure=rng.choice((.002, .01)), robots=rng.randint(200, 300), staff=rng.randint(2, 8),
                        chargers=rng.randint(40, 100), minutes=rng.randint(900, 2880), seed=rng.randrange(10**6),
                        buffer=rng.randint(0, 30), **way))
    # W27: robots that leave the charger early, or charge on the slower curve
    for leave, strategy in product((1, .8, .55), ("none", "U4", "U7")):
        out.append({**real, "strategy": strategy, "design": "R2", "seed": next(seeds), "leave": leave, **SMALL,
                    "limits": EVERYTHING})
    out.append({**real, **u9, "design": "R2", "seed": next(seeds), "leave": .8, "chargers": 180,
                "limits": w17.SITES["normal"]._asdict()})
    # W26: robots that stop are in the way, alone and with everything else
    for floor, (site_limits, bugs) in product((ON_SITE, TOW), ((w17.SITES["normal"], {}), (NORMAL, BUGS),
                                                              (Limits(**EVERYTHING), {}))):
        for way in (u9, {"strategy": "none"}, {"strategy": "U1"}):
            out.append({**real, **way, "design": rng.choice(("R1", "R2")), "seed": next(seeds), "staff": 13,
                        "floor": floor._asdict(), "leave": rng.choice((None, .8)),
                        "limits": {**site_limits._asdict(), **bugs}})
    # W25: extra staff, called by the queue or by the stop, alone and with everything else but nights
    several = {k: v for k, v in EVERYTHING.items() if k != "night_staff"}
    for extra, bugs in product((Extra(26, 60, 40), Extra(13, 0, 5, 120), Extra(26, 60, 0)),
                               ({"late": BUGS["late"]}, several)):
        for floor in (None, ON_SITE._asdict()):
            out.append({**real, **u9, "design": rng.choice(("R1", "R2")), "seed": next(seeds), "staff": 12,
                        "new_failure": 2 * REAL_RATE, "extra": extra._asdict(), "floor": floor,
                        "limits": {**w17.SITES["normal"]._asdict(), **bugs}})
    return out


def in_python(settings):
    trace, visits = [], []
    kinds = {"limits": Limits, "faults": Faults, "plan": Plan, "floor": Floor, "extra": Extra}
    s = simulate_site(**{k: kinds[k](**v) if k in kinds and v else v for k, v in settings.items()}, trace=trace, visits=visits)
    return {**s._asdict(), "visits": [list(v) for v in visits], "hourly": list(s.hourly), "successes": s.successes, "trace": trace}


class DashboardTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        node = shutil.which("node")
        if not node:
            if os.environ.get("CI"):
                raise RuntimeError("Node.js is required in CI to check dashboard/index.html")
            raise unittest.SkipTest("Node.js not found: dashboard/index.html was NOT compared with Python")
        cls.page = PAGE.read_text(encoding="utf-8")
        models = re.search(r'<script id="models">(.*?)</script>', cls.page, re.S).group(1)
        cls.cases = cases()
        cls.code = dict(strategy="U7", new_failure=.001, design="R2", staff=11, chargers=230, seed=3,
                        limits=NORMAL._replace(**MORE, late=5.)._asdict())
        real = dict(cls.code, strategy="U8", failure=REAL_RATE, new_failure=2 * REAL_RATE, seed=5,
                    faults=Faults()._asdict(), plan=Plan()._asdict(), limits=w17.SITES["normal"]._asdict())
        cls.refused = [dict(strategy="U3"), dict(strategy="U8"), dict(staff=0), dict(design="R3"),
                       dict(limits={"aging": .3}), dict(strategy="U2", robots=100),
                       dict(strategy="U8", robots=130, limits={"charging": True}), dict(leave=.8), dict(extra=Extra()._asdict(), limits={"night_staff": .5}),
                       dict(leave=.2, limits={"charging": True})]
        # Sizes on both sides of the rule that chooses between a pool and a set.
        cls.samples = [("a", n, k) for n, k in ((21, 5), (22, 5), (85, 6), (86, 6), (1000, 20), (1000, 100),
                                                (1000, 0), (277, 21), (278, 21), (700, 699))]
        cls.rounded = [.5, 1.5, 2.5, 2.4999, 98.5, 99.5, 7, 0]
        cls.chances = [(1, 1, .5), (40, 7, .1), (3000, 1500, .48)]
        payload = json.dumps({"runs": cls.cases, "code": [cls.code, real, dict(real, leave=.8),
                                                             dict(real, floor=ON_SITE._asdict()),
                                                             dict(real, floor=TOW._asdict(), leave=.8),
                                                             dict(real, extra=Extra(26, 60, 0)._asdict())], "refused": cls.refused,
                              "samples": cls.samples, "rounded": cls.rounded, "chances": cls.chances})
        done = subprocess.run([node, "-e", models + HARNESS], input=payload, capture_output=True,
                              text=True, check=True, timeout=120)
        cls.out = json.loads(done.stdout)

    def test_runs_are_pythons(self):
        self.assertEqual(len(self.out["runs"]), len(self.cases))
        stopped = set()
        for settings, got in zip(self.cases, self.out["runs"]):
            want = in_python(settings)
            stopped.add(want["stop_batch"])
            with self.subTest(**settings):
                self.assertEqual(got, want)
        self.assertLessEqual({0, 1, 2, 3, 4}, stopped)    # every kind of check has stopped a run

    def test_held_robots_and_a_stop_after_the_rollout(self):
        runs = [run for settings, run in zip(self.cases, self.out["runs"])
                if settings["strategy"] == "U8" and "robots" not in settings]
        for run in runs:
            self.assertLessEqual(max(run["trace"]), 1000 - site.HELD)
        self.assertIn(4, [run["stop_batch"] for run in runs])

    def test_extra_staff_came(self):
        runs = [run for settings, run in zip(self.cases, self.out["runs"]) if "extra" in settings]
        self.assertGreater(max(len(run["visits"]) for run in runs), 1)
        self.assertGreater(sum(bool(run["visits"]) for run in runs), len(runs) / 2)

    def test_random_helpers_are_pythons(self):
        for (seed, n, k), got in zip(self.samples, self.out["samples"]):
            rng = Random(seed)
            self.assertEqual(got, [rng.sample(range(n), k), rng.randint(1, n), rng.random()], (n, k))
        self.assertEqual(self.out["rounded"], [round(x) for x in self.rounded])
        for want, got in zip(self.chances, self.out["chances"]):
            self.assertAlmostEqual(got / binomial(*want), 1, places=9)

    def test_constants_are_pythons(self):
        js = self.out["constants"]
        for name, value in js["C"].items():
            module, = [m for m in (site, ota, recovery, charging, reliability) if hasattr(m, name)][:1]
            want = getattr(module, name)
            self.assertEqual(value, {k: want[k] for k in value} if name == "ROLLBACK" else want, name)
        for name, want in (("STRATEGIES", list(STRATEGIES)), ("AT_CHARGE", list(AT_CHARGE)),
                           ("SIDE_BY_SIDE", list(site.SIDE_BY_SIDE)),
                           ("STATES", list(site.STATES)), ("LIMITS", Limits()._asdict()),
                           ("NORMAL", NORMAL._asdict()), ("MORE", MORE), ("BUGS", BUGS), ("RATE", w17.RATE),
                           ("SITES", {k: v._asdict() for k, v in w17.SITES.items()}),
                           ("VERSIONS", {k: list(v) for k, v in w17.VERSIONS.items()}),
                           ("FAULTS", Faults()._asdict()), ("REAL_RATE", REAL_RATE),
                           ("FLOORS", {name: {"share": [list(p) for p in f.share], "tow": f.tow}
                                       for name, f in (("ON_SITE", ON_SITE), ("TOW", TOW))}),
                           ("PLAN", {**Plan()._asdict(), "batches": list(Plan().batches)}),
                           ("RULE", {"MOST_LOST": w17.MOST_LOST, "DAY_MINUTES": w17.DAY_MINUTES})):
            self.assertEqual(js[name], want, name)
        code = simulate_site.__code__
        names = code.co_varnames[:code.co_argcount + code.co_kwonlyargcount]
        defaults = dict(zip(names, simulate_site.__defaults__)) | simulate_site.__kwdefaults__
        for name in ("trace", "bug", "visits"):                       # not in the dashboard
            del defaults[name]
        defaults.update(limits=Limits()._asdict(), trial=list(defaults["trial"]))
        self.assertEqual(js["DEFAULTS"], defaults)

    def test_bad_settings_are_refused(self):
        self.assertEqual(self.out["refused"], [True] * len(self.refused))

    def test_python_code_on_the_page(self):
        for code, run, plain in self.out["code"]:
            printed = io.StringIO()
            with contextlib.redirect_stdout(printed):
                exec(code, {})
            self.assertEqual(printed.getvalue().split(), [str(v) for v in (
                run["successes"], plain["successes"], run["updated_at"], run["stop_minute"], run["exposed"])])

    def test_trace_changes_nothing(self):
        trace = []
        settings = dict(strategy="U4", limits=NORMAL, robots=300, staff=4, chargers=72, minutes=1470)
        s = simulate_site(**settings, trace=trace)
        self.assertEqual(s, simulate_site(**settings))
        self.assertEqual((len(trace), trace[-1]), (len(s.hourly), s.on_new))

    def test_page_is_self_contained(self):
        self.assertNotRegex(self.page, r"https?://|@import|<link|src=")


if __name__ == "__main__":
    unittest.main()
