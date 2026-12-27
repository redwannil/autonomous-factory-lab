"""E71: a failed robot blocks the road. Repair it there, or take it away first? Second model.

Run: python3 -m experiments.w21_move_or_repair     (about 45 minutes on 4 cores)

Fixed before the published seeds 0-29 were run; the model was tried on seeds 1000-1005 only, and
the claims were written after seeing those. "Better" means that the paired 95% interval of jobs per
hour excludes 0.
A  With a zone of 1 cell, towing is better at repairs of 10 min or more, and not better at 1 min.
B  At 10 min, towing gains more with a zone of 3 cells than with none.
C  Where repairs are done on site, not sending robots to closed stops gains more than towing does.
D  At 10 min, repair on site is not better than towing after any single change of the setting.
"""
from multiprocessing import Pool
from statistics import mean

from experiments.w01_staffing import write_csv
from experiments.w03_line import lane_plot
from experiments.w13_robustness import paired
from factory.incident import HOUR, WAYS, WHOLE, simulate_incident
from factory.fleet import TICKS, WARMUP
from factory.twoway import BAYS, TWO_WAY

SEEDS = range(30)
HOURS = (TICKS - WARMUP) / HOUR
REPAIRS = (1, 2, 5, 10, 20, 40)            # minutes
ZONES = (0, 1, 3, WHOLE)
BASE = dict(robots=100, staff=2, between=50., repair=10., zone=1)
# One change at a time from BASE. Each is run with every way of clearing and without failures.
CHANGES = {
    "base": {},
    "grip 3 min": dict(hitch=3.), "grip 8 min": dict(hitch=8.),
    "tow at full speed": dict(slow=1), "tow at quarter speed": dict(slow=4),
    "10% cannot be moved": dict(fails=.1), "30% cannot be moved": dict(fails=.3),
    "1 person": dict(staff=1), "4 people": dict(staff=4),
    "60 robots": dict(robots=60), "140 robots": dict(robots=140),
    "fails every 25 h": dict(between=25.), "fails every 200 h": dict(between=200.),
    "small stops and hardware": dict(between=18., repair=60., small=.9),
    "all repairs equal": dict(varied=False),
    "windowed A*": dict(plan="windowed"),
    "no following, fixed routes, 60 robots": dict(plan="fixed", robots=60),
    "jobs at closed stops pile up": dict(dispatch="later"),
    "robots are sent to closed stops": dict(dispatch="unaware"),
    "two-way, stops on the road, 60 robots": dict(floor=TWO_WAY, robots=60),
    "one-way, stops on the road, 80 robots": dict(floor=20, robots=80),
}


def cells():
    """{name: arguments} of all settings."""
    out = {}
    for zone in ZONES:
        for repair in REPAIRS:
            out[f"zone {zone}, repair {repair} min"] = BASE | dict(zone=zone, repair=float(repair))
    return out | {name: BASE | change for name, change in CHANGES.items()}


def one(job):
    """way "none": the same floor and jobs without failures."""
    name, way, seed, args = job
    if way == "none":
        x = simulate_incident(way="on_site", seed=seed, **args | dict(staff=0))
    else:
        x = simulate_incident(way=way, seed=seed, **args)
    share = 100 / args["robots"] / (TICKS - WARMUP)
    return (name, way, seed, x.done / HOURS, x.failures, x.down * share, x.blocked * share, x.gave_up)


def traffic(args):
    """Settings with equal traffic share their runs without failures."""
    return tuple(args.get(k) for k in ("robots", "floor", "plan"))


def jobs(seeds):
    out, seen = [], set()
    for name, args in cells().items():
        ways = list(WAYS if args.get("floor", BAYS) == BAYS else WAYS[:2])
        if traffic(args) not in seen:
            seen.add(traffic(args))
            ways.append("none")
        out += [(name, way, s, args) for way in ways for s in seeds]
    return out


def main(seeds=SEEDS, write=write_csv):
    with Pool() as pool:
        rows = pool.map(one, jobs(seeds), 1)
    write("w21_shifts.csv", ["setting", "way", "seed", "jobs_per_hour", "failures", "down_pct",
                             "blocked_pct", "not_moved"],
          [[*r[:3], *(round(v, 3) for v in r[3:])] for r in rows])
    runs, free = {}, {}
    for name, way, _, *values in rows:
        runs.setdefault((name, way), []).append(values)
    for name, args in cells().items():
        if (name, "none") in runs:
            free[traffic(args)] = [v[0] for v in runs[name, "none"]]

    def rate(name, way):
        return [v[0] for v in runs[name, way]]

    summary, gain = [], {}
    for name, args in cells().items():
        without = free[traffic(args)]
        for way in WAYS:
            if (name, way) not in runs:
                continue
            lost, margin = paired(rate(name, way), without)
            failures = mean(v[1] for v in runs[name, way]) / HOURS
            against = gain[name, way] = paired(rate(name, "on_site"), rate(name, way))
            result = ("" if way == "on_site" else "yes" if against[0] > against[1] else
                      "no" if -against[0] > against[1] else "unclear")
            summary.append([name, way, round(mean(without), 1), round(mean(rate(name, way)), 1),
                            round(100 * lost / mean(without), 2), round(100 * margin / mean(without), 2),
                            round(lost / failures, 1),
                            *(round(100 * v / mean(without), 2) for v in against), result])
    write("w21_summary.csv", ["setting", "way", "no_failures", "jobs_per_hour", "lost_pct",
                              "lost_margin", "jobs_lost_per_failure", "gain_over_on_site_pct",
                              "gain_margin", "better_than_on_site"], summary)

    def better(name, way="tow"):
        g, m = gain[name, way]
        return "yes" if g > m else "no" if -g > m else "unclear"

    def more(a, b, c, d):
        """Is (a - b) greater than (c - d), seed by seed?"""
        return paired([z - w for z, w in zip(c, d)], [x - y for x, y in zip(a, b)])

    zone = "zone {}, repair {} min".format
    long = [better(zone(1, r)) for r in REPAIRS if r >= 10]
    wide = more(rate(zone(3, 10), "tow"), rate(zone(3, 10), "on_site"),
                rate(zone(0, 10), "tow"), rate(zone(0, 10), "on_site"))
    send = more(rate("base", "on_site"), rate("robots are sent to closed stops", "on_site"),
                rate("base", "tow"), rate("base", "on_site"))
    changes = [better(name) for name in CHANGES]
    write("w21_claims.csv", ["claim", "result", "detail", "margin"], [
        ["A", "yes" if set(long) == {"yes"} and better(zone(1, 1)) != "yes" else "no",
         "; ".join(f"{r} min {better(zone(1, r))}" for r in REPAIRS), ""],
        ["B", "yes" if wide[0] > wide[1] else "no" if -wide[0] > wide[1] else "unclear",
         round(wide[0], 1), round(wide[1], 1)],
        ["C", "yes" if send[0] > send[1] else "no" if -send[0] > send[1] else "unclear",
         round(send[0], 1), round(send[1], 1)],
        ["D", "no" if "no" in changes else "yes",
         f"tow better {changes.count('yes')}; unclear {changes.count('unclear')}; "
         f"on site better {changes.count('no')}", ""]])

    lost = {(r[0], r[1]): r[4] for r in summary}
    lanes = [("原地修 on site", "a"), ("拖走 tow", "b"), ("推到路邊 aside", "c")]
    lane_plot("w21_repair.svg", "修得越久，先移開越划算 · Towing pays when repairs are long",
              "少掉的產量，人員四周 1 格不能進 · Output lost, 1 cell round people closed",
              "少掉的產量 · Output lost", REPAIRS, " 分 min", lanes, 165,
              lambda r, k: lost[zone(1, r), WAYS[k]], [(v, f"{v}%") for v in range(0, 11, 2)], 11)
    names = {"避開封閉點 avoid": "base", "延後再做 later": "jobs at closed stops pile up",
             "照樣派去 send": "robots are sent to closed stops"}
    lane_plot("w21_dispatch.svg", "怎麼派工比怎麼移車重要 · Dispatch matters more than towing",
              "少掉的產量，維修平均 10 分鐘 · Output lost, repairs of 10 min on average",
              "少掉的產量 · Output lost", list(names), "", lanes, 165,
              lambda n, k: lost[names[n], WAYS[k]], [(v, f"{v}%") for v in range(0, 31, 5)], 33)


if __name__ == "__main__":
    main()
