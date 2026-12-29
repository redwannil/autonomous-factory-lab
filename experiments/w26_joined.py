"""E77: W21's floor and the 1,000-robot site joined. What does a bad update cost when robots that stop
stand in the way of others?

Run: python3 -m experiments.w26_joined     (about 45 minutes on 4 cores)

The floor model is too slow for 1,000 robots and 48 hours. So it is measured first: how much does each
working robot of an area still do while so many robots stand on the floor? The site uses these curves
(Floor in factory/site.py), after a check on floor settings that were not used to make them.

An area is W21's floor with 100 robots, about 80 of them at work and the rest at a charger. Robots are
not sent to closed stops. The site is W23's normal one with W22's failures and 13 people.

The claims were written after trials on seeds 1000-1011, before floor seeds 0-29 and site seeds
4300-4399 were run. "Clearly" means that the 95% interval lies on one side.
A  In nine settings not used for the curves, the output lost is predicted within 4 percentage points
   on average and never more than 10 off.
B  Without any update, failed robots on the floor clearly cost more than 2% of output if repaired on
   site, and clearly less than 2% if taken away first.
C  With U9, a bug that starts after 12 hours costs clearly more with the floor than without.
D  Calling 26 people when 40 robots wait (W25) still removes clearly more than half of that loss.
E  Holding back 200 robots and calling help together keep that loss clearly below 5%.
"""
from multiprocessing import Pool
from statistics import mean

from experiments.w01_staffing import write_csv
from experiments.w12_plant import curve_plot
from experiments.w13_robustness import paired
from experiments.w23_update_tests import NORMAL
from factory.incident import HOUR, simulate_incident
from factory.site import REAL_RATE, Bug, Extra, Faults, Floor, Plan, simulate_site

FLOOR_SEEDS, SEEDS = range(30), range(4300, 4400)
PRESENT = 80                               # robots of an area that are not charging
MADE_FROM = ((100, 2), (40, 2), (15, 2), (8, 2), (4, 2), (2, 2), (1, 2))      # hours between, staff
EDGES = (.25, .75, 1.5, 3, 6, 10, 15, 22, 30, 40, 55, 81)
# hours between failures, mean repair, staff, way
CHECKS = ((50, 10, 2, "on_site"), (20, 10, 3, "on_site"), (10, 40, 2, "on_site"), (20, 60, 2, "on_site"),
          (30, 5, 1, "on_site"), (5, 20, 4, "on_site"), (20, 40, 2, "tow"), (5, 20, 4, "tow"),
          (10, 10, 3, "tow"))
MAPS = ("no map", "on site", "tow")
PLANS = {"no update": ("none", {}), "U5": ("U5", {}), "U9": ("U8", {"plan": Plan()}),
         "U9, 200 held": ("U8", {"plan": Plan(held=200)})}
HELP = Extra(26, 60, 40)
BUGS = {"good": None, "twice": Bug(2), "late bug": Bug(5, 720)}


def halves(job):
    """(robots standing, robots working, jobs done) for each half hour after the first."""
    between, repair, staff, way, seed = job
    down, step = [], HOUR // 2
    x = simulate_incident(PRESENT, way, staff, between=float(between or 1), repair=float(repair), seed=seed,
                          standing=down)
    return [(mean(k for k, _ in down[i * step:(i + 1) * step]),
             PRESENT - mean(d for _, d in down[i * step:(i + 1) * step]), x.halves[i])
            for i in range(1, len(x.halves))]


def curve(parts, each):
    """Output per working robot against robots standing, in groups of half hours."""
    out, low = [(0., 1., "")], 0
    for high in EDGES:
        group = [p for p in parts if low <= p[0] < high]
        low = high
        if len(group) >= 5:
            out.append((round(mean(p[0] for p in group), 2),
                        round(sum(p[2] for p in group) / sum(p[1] for p in group) / each, 3), len(group)))
    return out


def site(job):
    floor, plan, version, helped, staff, seed = job
    strategy, settings = PLANS[plan]
    x = simulate_site(strategy, REAL_RATE, NORMAL, "R2", failure=REAL_RATE, faults=Faults(), floor=floor,
                      bug=BUGS[version], staff=staff, extra=HELP if helped else None, seed=seed, **settings)
    return x.successes, x.stop_minute, mean(x.waits)


def main(floor_seeds=FLOOR_SEEDS, seeds=SEEDS, write=write_csv, plot=curve_plot):
    n = len(floor_seeds)
    with Pool() as pool:
        plain = pool.map(halves, [(0, 10, 0, "on_site", s) for s in floor_seeds], 1)
        each = mean(h[2] for shift in plain for h in shift) / PRESENT
        rows, floors = [], {"no map": None}
        for way in ("on_site", "tow"):
            got = pool.map(halves, [(b, 10, s, way, seed) for b, s in MADE_FROM for seed in floor_seeds], 1)
            points = curve([h for shift in got for h in shift], each)
            floors["tow" if way == "tow" else "on site"] = Floor(tuple(p[:2] for p in points), way == "tow")
            rows += [[way, *p] for p in points]
        write("w26_curves.csv", ["way", "standing", "output_per_working_robot", "half_hours"], rows)

        checks, off = [], []
        got = pool.map(halves, [(*c, seed) for c in CHECKS for seed in floor_seeds], 1)
        for i, c in enumerate(CHECKS):
            parts = [h for shift in got[i * n:(i + 1) * n] for h in shift]
            floor = floors["tow" if c[3] == "tow" else "on site"]
            real = 100 * (1 - sum(p[2] for p in parts) / len(parts) / each / PRESENT)
            said = 100 * (1 - sum(floor.left(p[0]) * p[1] for p in parts) / len(parts) / PRESENT)
            off.append(said - real)
            checks.append([*c, round(mean(p[0] for p in parts), 1), round(real, 1), round(said, 1),
                           round(said - real, 1)])
        write("w26_checks.csv", ["hours_between_failures", "repair_min", "staff", "way", "mean_standing",
                                 "lost_pct", "predicted_pct", "difference"], checks)

        cases = [(m, "no update", "good", False, s) for m in MAPS for s in (10, 13, 16, 20)]
        cases += [(m, p, v, h, 13) for m in MAPS for p in PLANS if p != "no update" for v in BUGS
                  for h in (False, True) if not (h and p == "U5")]
        jobs = [(floors[m], *rest, seed) for m, *rest in cases for seed in seeds]
        flat = pool.map(site, jobs, 2)
    size = len(seeds)
    runs = {case: flat[i * size:(i + 1) * size] for i, case in enumerate(cases)}

    def lost(case, base):
        return [100 * (1 - a[0] / b[0]) for a, b in zip(runs[case], runs[base])]

    def cost(case, base):
        return paired([0] * size, lost(case, base))

    def without(m):
        return m, "no update", "good", False, 13

    table = [[m, s, *(round(v, 2) for v in cost((m, "no update", "good", False, s), without("no map"))),
              round(mean(r[2] for r in runs[m, "no update", "good", False, s]), 1)]
             for m in MAPS for s in (10, 13, 16, 20)]
    write("w26_staff.csv", ["floor", "staff", "lost_pct", "margin", "mean_wait_min"], table)
    table = []
    for case in cases[len(MAPS) * 4:]:
        m, plan, version, helped, _ = case
        stops = sorted(r[1] / 60 - 2 for r in runs[case] if r[1])
        table.append([m, plan, "yes" if helped else "no", version,
                      *(round(v, 2) for v in cost(case, without(m))),
                      round(100 * len(stops) / size), round(stops[len(stops) // 2], 1) if stops else ""])
    write("w26_updates.csv", ["floor", "strategy", "help", "version", "lost_pct", "margin", "stopped_pct",
                              "median_hours_to_stop"], table)

    late = {(m, p, h): lost((m, p, "late bug", h, 13), without(m)) for m in MAPS for p in ("U9", "U9, 200 held")
            for h in (False, True)}
    idle = [cost(without(m), without("no map")) for m in ("on site", "tow")]
    more = paired(late["no map", "U9", False], late["on site", "U9", False])
    half = paired(late["on site", "U9", True], [v / 2 for v in late["on site", "U9", False]])
    both = paired([0] * size, late["on site", "U9, 200 held", True])
    average = mean(abs(v) for v in off)
    write("w26_claims.csv", ["claim", "result", "detail"], [
        ["A", "yes" if average <= 4 and max(map(abs, off)) <= 10 else "no",
         f"{average:.1f} points on average; at most {max(map(abs, off)):.1f}"],
        ["B", "yes" if idle[0][0] - idle[0][1] > 2 and idle[1][0] + idle[1][1] < 2 else "no",
         "; ".join(f"{a:.1f} +-{b:.1f}% lost" for a, b in idle)],
        ["C", "yes" if more[0] > more[1] else "no", f"{more[0]:.1f} +-{more[1]:.1f} points more"],
        ["D", "yes" if half[0] > half[1] else "no", f"{half[0]:.1f} +-{half[1]:.1f} points below half"],
        ["E", "yes" if both[0] + both[1] < 5 else "no", f"{both[0]:.1f} +-{both[1]:.1f}% lost"]])
    plot("w26_curves.svg", "一區停了幾台，還剩多少產量？· Output left when robots stand in the way",
         "一區每小時完成的任務，約 80 台在場 · Jobs per hour in one area with about 80 robots at work",
         [("原地修 on site", "a"), ("先拖走 tow", "b")],
         lambda k, way: each * 2 * (PRESENT - k) * floors[("on site", "tow")[way]].left(k),
         [0, 1, 2, 5, 10, 20, 30, 40, 50, 60], 4500)


if __name__ == "__main__":
    main()
