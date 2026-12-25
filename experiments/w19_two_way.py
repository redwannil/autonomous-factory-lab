"""Regenerate results/w19_* for E67-E69: python3 -m experiments.w19_two_way (about 8 minutes).

Do the floor findings of W9, W12, W13 and W14 survive on another floor? factory/twoway.py has
two-way roads round storage blocks: 256 road cells instead of 400 one-way ones. Everything else
is W12 and W14: robots, jobs, failures, staff, charging, doors, routes and the queue weight of 5.
"Clear" means outside the 95% interval of same-seed differences.

Rules, written before seeds 0-99 were run (only seeds 1000 and up were used for trying out):

A  Output peaks and then falls. Fixed routes, four settings: traffic only (W9), with charging,
   and with charging, failures and two staff for both ways of clearing (W12). A setting counts if
   the best fleet clearly beats the largest, 120 robots as in W13.
B  With the same number of staff, moving first beats repairing on site: 3 fleets x 3 routes x
   1 or 2 people, W14's 18 comparisons.
C  One person moving first against two on site, in two parts. C1: clearly better with fixed
   routes, for 3 fleets. C2: a tie on route "queues", for 3 fleets with 100 seeds. A tie means
   that the whole interval lies within 3% of the output of two on site.
D  Two staff on site, fixed routes, 3 fleets: failures cost at least 5 times the share of
   output that they cost in robot time (failed, waiting or in repair), W13's C2.

A, B, C1: a case is "no" if it is clearly the other way, or for A if the largest fleet is best.
C2: "no" if there is a clear difference of more than 3%. D: "no" below 1 time. Otherwise a case
that does not count is "unclear". A claim "holds" if every case counts, is "no" if any case is
"no", and is "unclear" otherwise.

The fleets of B, C and D have as many robots per road cell as W14's 40, 60 and 80.
Larger fleets on route "queues", D on the other routes, and why robots stand still (W14's causes)
are reported but not judged.
"""
import csv
from math import ceil
from multiprocessing import Pool

from experiments.w01_staffing import OUT, write_csv
from experiments.w03_line import lane_plot
from experiments.w12_plant import curve_plot
from experiments.w13_robustness import paired, verdict
from factory.detour import ROUTES
from factory.fleet import TICKS, WARMUP
from factory.plant import CAUSES, CLEAR, simulate_plant
from factory.twoway import TWO_WAY

SEEDS, MORE_SEEDS = range(30), range(100)
FLEETS = (20, 30, 40, 50, 60, 70, 80, 100, 120)
SIZES = {26: 40, 38: 60, 51: 80}                 # robots here: W14's fleet of the same density
HOURS = (TICKS - WARMUP) / 1800
TIE = .03
KEY = ["robots", "staff", "charging", "clear", "route"]
HEADER = [*KEY, "seed", "per_hour", "blocked_pct", "down_pct", *(f"{c}_pct" for c in CAUSES)]
# staff (0: nothing fails), charging, clearing
SETTINGS = {"traffic only": (0, 0, "on_site"), "charging": (0, 1, "on_site"),
            "on site": (2, 1, "on_site"), "move first": (2, 1, "move_first")}


def run(job):
    robots, staff, charging, clear, route, seed = job
    # Finding causes is slow, so only where D uses them.
    causes = {} if (staff, clear) == (2, "on_site") and robots in SIZES and seed in SEEDS else None
    p = simulate_plant(robots, staff or None, ceil(robots / 4) if charging else None, clear, seed,
                       route=route, causes=causes, size=TWO_WAY)
    share = 100 / robots / (TICKS - WARMUP)
    down = p.used["waiting_for_staff"] + p.used["in_repair"]
    return [*job, round(p.done / HOURS, 1), round(share * p.used["blocked"], 2), round(share * down, 3),
            *("" if causes is None else round(share * causes.get(c, 0), 3) for c in CAUSES)]


def mean(values):
    return sum(values) / len(values)


def overall(cases):
    return "holds" if set(cases) == {"yes"} else "no" if "no" in cases else "unclear"


def main():
    fleets = [(n, *s, "fixed") for n in FLEETS for s in SETTINGS.values()]
    fleets += [(n, *SETTINGS[s], "queues") for n in FLEETS for s in ("on site", "move first")]
    crews = [(0, "on_site"), *((s, c) for s in (1, 2) for c in CLEAR)]
    crowd = [(n, s, 1, c, r) for n in SIZES for s, c in crews for r in ROUTES]
    one, two = (1, 1, "move_first"), (2, 1, "on_site")
    jobs = [(*c, s) for c in dict.fromkeys(fleets + crowd) for s in SEEDS]
    jobs += [(n, *c, "queues", s) for n in SIZES for c in (one, two) for s in MORE_SEEDS[len(SEEDS):]]
    with Pool() as pool:
        rows = pool.map(run, sorted(jobs, reverse=True), chunksize=4)
    rows.sort(key=lambda r: (*r[:4], ROUTES.index(r[4]), r[5]))
    write_csv("w19_shifts.csv", HEADER, rows)
    shifts = {}
    for r in rows:
        shifts.setdefault(tuple(r[:5]), []).append(r[6:])

    def column(case, k=0, count=len(SEEDS)):
        return [v[k] for v in shifts[case][:count]]

    # A
    sizes, results = [], {name: [] for name in ("A", "B", "C1", "C2", "D")}
    for route, names in (("fixed", SETTINGS), ("queues", ("on site", "move first"))):
        for name in names:
            rate = {n: column((n, *SETTINGS[name], route)) for n in FLEETS}
            best = max(FLEETS, key=lambda n: mean(rate[n]))
            drop = paired(rate[FLEETS[-1]], rate[best])
            result = "no" if best == FLEETS[-1] else verdict(*drop)
            if route == "fixed":
                results["A"].append(result)
            sizes.append([name, route, *(round(mean(rate[n]), 1) for n in FLEETS), best,
                          *(round(v, 1) for v in drop), result])
    write_csv("w19_sizes.csv", ["setting", "route", *(f"robots_{n}" for n in FLEETS), "best_size",
                                "drop_to_largest", "margin", "falls"], sizes)

    # B and C
    pairs = {"one_clearing_vs_two_on_site": (one, two),
             "clearing_vs_on_site_1_person": (one, (1, 1, "on_site")),
             "clearing_vs_on_site_2_people": ((2, 1, "move_first"), two)}
    table = []
    for name, crew in pairs.items():
        for n in SIZES:
            for route in ROUTES:
                claim = "B" if crew != (one, two) else {"fixed": "C1", "queues": "C2"}.get(route, "")
                count = len(MORE_SEEDS if claim == "C2" else SEEDS)
                x, y = (column((n, *c, route), count=count) for c in crew)
                gain, margin = paired(y, x)
                result = verdict(gain, margin)
                if claim:
                    limit = TIE * mean(y)
                    tie = ("yes" if abs(gain) + margin <= limit else
                           "no" if abs(gain) > max(margin, limit) else "unclear")
                    results[claim].append(tie if claim == "C2" else result)
                table.append([claim, name, n, route, count, round(mean(x), 1), round(mean(y), 1),
                              round(gain, 1), round(margin, 1), result])
    write_csv("w19_clearing.csv", ["claim", "comparison", "robots", "route", "shifts", "first",
                                   "second", "gain", "margin", "first_better"], table)

    # D
    costs = []
    for n in SIZES:
        for route in ROUTES:
            free, failing = mean(column((n, 0, 1, "on_site", route))), (n, *two, route)
            lost = 100 * (1 - mean(column(failing)) / free)
            down = mean(column(failing, 2))
            result = "yes" if lost >= 5 * down else "unclear" if lost >= down else "no"
            if route == "fixed":
                results["D"].append(result)
            costs.append([n, route, round(free, 1), round(mean(column(failing)), 1), round(lost, 1),
                          round(mean(column(failing, 1)), 1), round(down, 2), round(lost / down, 1),
                          result, *(round(mean(column(failing, 3 + k)), 2) for k in range(len(CAUSES)))])
    write_csv("w19_costs.csv", ["robots", "route", "no_failures", "two_on_site", "output_lost_pct",
                                "blocked_pct", "down_pct", "times", "at_least_5",
                                *(f"{c}_pct" for c in CAUSES)], costs)
    write_csv("w19_claims.csv", ["claim", "cases", "yes", "unclear", "no", "result"],
              [[name, len(r), *(r.count(v) for v in ("yes", "unclear", "no")), overall(r)]
               for name, r in results.items()])

    rate = {tuple(r[:2]): r[2:] for r in sizes}
    lanes = {"先移開 move first": ("move first", "fixed"), "原地 on site": ("on site", "fixed"),
             "先移開、避塞車 first, avoiding queues": ("move first", "queues")}
    curve_plot("w19_fleet.svg", "雙向道也有高峰，避塞車時來得較晚 · Two-way roads peak too",
               "每小時完成任務，2 名維運、充電樁足夠，平均 · Mean jobs per hour, 2 staff, enough chargers",
               list(zip(lanes, "abc")),
               lambda n, k: rate[list(lanes.values())[k]][FLEETS.index(n)], FLEETS, 2500)
    with open(OUT / "w14_verdicts.csv", newline="") as f:
        w14 = {(int(r["robots"]), r["route"]): 100 * float(r["gain"]) / float(r["second"])
               for r in csv.DictReader(f) if r["comparison"] == "one_clearing_vs_two_on_site"}
    here = {(r[2], r[3]): 100 * r[7] / r[6] for r in table if r[1] == "one_clearing_vs_two_on_site"}
    names = {"fixed": "不繞路", "around": "繞故障", "queues": "避塞車"}
    gains = {f"{n} 台{names[r]}": (w14[SIZES[n], r], here[n, r]) for n in SIZES for r in ROUTES}
    lane_plot("w19_clearing.svg", "1 人先移開，比 2 人原地多做多少？ · One clearing against two on site",
              "多完成的任務 % · Extra jobs, %; 同樣密度 same robots per road cell",
              "多完成 · Extra jobs", list(gains), "",
              [("W14 單行道 one-way", "a"), ("W19 雙向道 two-way", "b")], 230,
              lambda name, k: gains[name][k], [(v, f"{v}%") for v in range(-5, 26, 5)], 25, -5)


if __name__ == "__main__":
    main()
