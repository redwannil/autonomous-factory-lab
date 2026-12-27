"""E72: do W1, W2 and W16 hold when failures look more like measured ones?

Run: python3 -m experiments.w22_measured_faults     (about 10 minutes on 4 cores)

Values come from docs/references/fulltext-reliability.md, section 1; some there are our own
assumptions. The claims were written after trials on seeds 1000-1005, before seeds 0-29 were run.
"Clearly" means that the paired 95% interval excludes 0.
A  A crew whose median shift waits at most 2 minutes needs more people than with W1's failures.
B  Leaving the charger at 80%, 180 chargers do clearly more work than 240 do at 100%, from a full
   and from a mixed start.
C  W2 holds on the tapered curve: staggering the first visit clearly helps from a full start and
   clearly hurts from a mixed one (to 100%, 210 chargers).
D  W16 holds in part: with an ample crew, few staff at night cost clearly more among the other
   problems than alone, but old robots are no longer among the three worst within all.
E  Two-minute gaps in the connection cost less than 0.1% with 15 minutes of work in hand.
"""
from math import ceil
from multiprocessing import Pool
from statistics import mean, median

from experiments.w01_staffing import write_csv
from experiments.w03_line import lane_plot
from experiments.w13_robustness import paired, verdict
from experiments.w16_scenarios import SCENARIOS
from factory.charging import simulate_charging
from factory.site import REAL_RATE, Faults, Limits, simulate_site

SEEDS = range(30)

# W1 again: a 20-hour shift without charging. One change added at a time.
STAFF = (8, 9, 10, 11, 12, 13, 14, 16, 20)
STEPS = {"W1: every repair 10 min": (.001, None),
         "small stops and hardware": (REAL_RATE, Faults(cluster=1, respond=0)),
         "+ clusters of 2": (REAL_RATE, Faults(respond=0)),
         "+ 2 min to get there": (REAL_RATE, Faults()),
         "clusters of 5 instead": (REAL_RATE, Faults(cluster=5)),
         "hardware 4 h instead": (REAL_RATE, Faults(long=240))}
GOOD = 2                                  # minutes: a crew is enough if the median shift waits less

# W2 again: charge as W1's straight line or on a tapered curve, and leave at 80%.
CHARGERS = (150, 180, 210, 240)
PLANS = {"A, straight line": {}, "A, to 100%": {"tapered": True},
         "A, to 80%": {"tapered": True, "target": .8},
         "A, to 60%": {"tapered": True, "target": .6}, "C, to 100%": {"strategy": "C", "tapered": True},
         "C, to 80%": {"strategy": "C", "tapered": True, "target": .8}}

# W16 again. Crews keep W16's ratio to the average need: just above it, and about half as many more.
REAL = {**SCENARIOS, "old robots": {"old": 1.2}, "lost links": {"offline": .001},
        "lost areas": {"area_offline": .001}}
SITES = {"ample": {"staff": 13, "chargers": 240}, "tight": {"staff": 9, "chargers": 210}}


def together(scenarios, without=None):
    return {k: v for name, change in scenarios.items() if name != without for k, v in change.items()}


CASES = {"normal": {}, **REAL, "all": together(REAL),
         **{f"all but {name}": together(REAL, name) for name in REAL}}
# Which change matters? Ample site, W16's model, then one change at a time, then all.
OLD = dict(failure=.001, faults=None, staff=12)
NEW = dict(failure=REAL_RATE, faults=Faults(), staff=13)
LONG = Faults(gap=60)
MODELS = {"W16": (OLD, SCENARIOS),
          "two kinds of failure": (NEW | dict(faults=LONG._replace(cluster=1)), SCENARIOS),
          "and clusters": (NEW | dict(faults=LONG), SCENARIOS),
          "and old robots x1.2": (NEW | dict(faults=LONG), {**SCENARIOS, "old robots": {"old": 1.2}}),
          "and short gaps": (NEW, REAL),
          "clusters of 5": (NEW | dict(faults=Faults(cluster=5)), REAL),
          "hardware 4 h": (NEW | dict(faults=Faults(long=240)), REAL),
          "old robots x1.5": (NEW, {**REAL, "old robots": {"old": 1.5}})}
WATCHED = ("few staff at night", "old robots", "area hazards", "lost links")
# Gaps that robots cannot bridge: minutes of work in hand, minutes per gap, share of time.
GAPS = [(b, g, s) for b in (0, 1, 15) for g in (2, 5, 60) for s in (.001, .01)]


def crew(job):
    step, staff, seed = job
    rate, faults = STEPS[step]
    x = simulate_site(limits=Limits(), failure=rate, faults=faults, staff=staff, minutes=1200, seed=seed)
    return mean(x.waits), sorted(x.waits)[ceil(.95 * len(x.waits)) - 1], x.used["in_repair"] / 1200


def charge(job):
    plan, chargers, start, seed = job
    x = simulate_charging(chargers=chargers, seed=seed, random_start=start == "random", **PLANS[plan])
    return mean(x.waits), x.work


def site(job):
    """Successful jobs in 48 hours."""
    settings, change, seed = job
    change, settings = dict(change), dict(settings)
    strategy = change.pop("strategy", "none")
    failure = settings.pop("failure")
    x = simulate_site(strategy, failure, Limits(charging=True, **change), failure=failure, seed=seed,
                      **{"chargers": 240} | settings)
    return x.successes


def lost(runs, normal):
    return [100 * (1 - a / b) for a, b in zip(runs, normal)]


def main(seeds=SEEDS, write=write_csv, plot=lane_plot):
    n, result = len(seeds), {}
    crews = [(step, s, seed) for step in STEPS for s in STAFF for seed in seeds]
    visits = [(p, c, start, seed) for start in ("full", "random") for p in PLANS for c in CHARGERS
              for seed in seeds]
    sites = [((name, case), {**dict(failure=REAL_RATE, faults=Faults()), **SITES[name]}, change)
             for name in SITES for case, change in CASES.items()]
    for model, (settings, scenarios) in MODELS.items():
        for case, change in ({"normal": {}, "all": together(scenarios)}
                             | {c: scenarios[c] for c in WATCHED}
                             | {f"all but {c}": together(scenarios, c) for c in WATCHED}).items():
            sites.append(((model, case), settings, change))
    for b, g, s in GAPS:
        sites.append((("gap", b, g, s), NEW | dict(buffer=b, faults=Faults(gap=g)), {"offline": s}))
    sites.append((("gap", "normal"), NEW, {}))
    with Pool() as pool:
        crews = dict(zip(crews, pool.map(crew, crews, 8)))
        visits = dict(zip(visits, pool.map(charge, visits, 16)))
        flat = pool.map(site, [(settings, change, s) for _, settings, change in sites for s in seeds], 4)
    good = {key: flat[i * n:(i + 1) * n] for i, (key, *_) in enumerate(sites)}

    # W1
    table, enough = [], {}
    for step in STEPS:
        for s in STAFF:
            waits, late, need = zip(*(crews[step, s, seed] for seed in seeds))
            table.append([step, s, round(median(waits), 2), round(max(waits), 1), round(median(late), 1)])
            if median(waits) <= GOOD:
                enough.setdefault(step, s)
        table[-1].append(round(mean(need), 2))
    write("w22_staff.csv", ["failures", "staff", "median_mean_wait_min", "worst_mean_wait_min",
                            "median_p95_wait_min", "people_needed_on_average"],
          [[*r, ""] if len(r) == 5 else r for r in table])
    waits_table = table

    # W2
    table, work = [], {}
    for start in ("full", "random"):
        for p in PLANS:
            for c in CHARGERS:
                waits, done = zip(*(visits[p, c, start, seed] for seed in seeds))
                work[start, p, c] = done
                table.append([start, p, c, round(median(waits), 1), round(median(done))])
    write("w22_charging.csv", ["start", "plan", "chargers", "median_mean_wait_min", "median_work"], table)
    table_w2 = table

    # W16
    table, value = [], {}
    for name in SITES:
        cost = {case: lost(good[name, case], good[name, "normal"]) for case in CASES}
        for case in (*REAL, "all"):
            alone = cost[case]
            within = alone if case == "all" else [a - b for a, b in zip(cost["all"], cost[f"all but {case}"])]
            grows = paired(alone, within)
            value[name, case] = mean(alone), mean(within)
            result[name, case] = verdict(*grows)
            table.append([name, case, *(round(v, 3) for v in paired([0] * n, alone)),
                          *(round(v, 3) for v in paired([0] * n, within)), *(round(v, 3) for v in grows),
                          "" if case == "all" else result[name, case]])
    write("w22_scenarios.csv", ["site", "scenario", "alone_pct", "alone_margin", "within_all_pct",
                                "within_margin", "difference", "difference_margin", "grows"], table)
    table = []
    for model in MODELS:
        cost = {key[1]: lost(good[key], good[model, "normal"]) for key in good if key[0] == model}
        for c in WATCHED:
            within = [a - b for a, b in zip(cost["all"], cost[f"all but {c}"])]
            grows = paired(cost[c], within)
            table.append([model, c, round(mean(cost[c]), 3), round(mean(within), 3),
                          *(round(v, 3) for v in grows), round(mean(cost["all"]), 2)])
    write("w22_models.csv", ["model", "scenario", "alone_pct", "within_all_pct", "difference", "margin",
                             "all_pct"], table)
    gaps = {(b, g, s): paired([0] * n, lost(good["gap", b, g, s], good["gap", "normal"]))
            for b, g, s in GAPS}
    write("w22_gaps.csv", ["work_in_hand_min", "gap_min", "share_pct", "lost_pct", "margin"],
          [[b, g, 100 * s, *(round(v, 3) for v in gap)] for (b, g, s), gap in gaps.items()])

    # Claims
    first, now = enough["W1: every repair 10 min"], enough.get("+ 2 min to get there", 99)
    fewer = [paired(work[start, "A, to 100%", 240], work[start, "A, to 80%", 180])
             for start in ("full", "random")]
    order = [paired(work[start, "A, to 100%", 210], work[start, "C, to 100%", 210])
             for start in ("full", "random")]
    worst = sorted(REAL, key=lambda c: -value["ample", c][1])
    links = sum(gaps[15, 2, .001])
    write("w22_claims.csv", ["claim", "result", "detail"], [
        ["A", "yes" if now > first else "no", f"{first} people; now {now}"],
        ["B", "yes" if all(verdict(*v) == "yes" for v in fewer) else "no",
         "; ".join(f"{g:.0f} +-{m:.0f}" for g, m in fewer)],
        ["C", "yes" if [verdict(*v) for v in order] == ["yes", "no"] else "no",
         "; ".join(f"{g:.0f} +-{m:.0f}" for g, m in order)],
        ["D", "yes" if result["ample", "few staff at night"] == "yes" and "old robots" not in worst[:3]
         else "no", f"old robots rank {worst.index('old robots') + 1}; worst {', '.join(worst[:3])}"],
        ["E", "yes" if links < .1 else "no", f"{links:.3f}"]])

    rows = {(r[0], r[1]): r[2] for r in waits_table}
    lanes = {"原本，每次 10 分 W1": "W1: every repair 10 min", "接近實測 closer to measured":
             "+ 2 min to get there", "每群 5 台 clusters of 5": "clusters of 5 instead"}
    plot("w22_staff.svg", "同樣人數，等得比原本久 · The same crew keeps robots waiting longer",
         "平均等候的中位數，1,000 台、一班 20 小時 · Median of the mean wait, 1,000 robots, 20 hours",
         "分鐘 · Minutes", (10, 12, 14, 16, 20), " 人", list(zip(lanes, "abc")), 215,
         lambda s, k: rows[list(lanes.values())[k], s], [(v, v) for v in range(0, 71, 10)], 75)
    queue = {(r[0], r[1], r[2]): r[3] for r in table_w2}
    lanes = {"充到 to 100%": "A, to 100%", "充到 to 80%": "A, to 80%", "充到 to 60%": "A, to 60%"}
    plot("w22_charging.svg", "充到 80% 就走，充電樁可以少很多 · Leave at 80% and need fewer chargers",
         "平均等候的中位數，開班電量隨機 · Median of the mean wait, mixed start",
         "分鐘 · Minutes", CHARGERS, " 座", list(zip(lanes, "abc")), 165,
         lambda c, k: queue["random", list(lanes.values())[k], c], [(v, v) for v in range(0, 181, 30)],
         195)


if __name__ == "__main__":
    main()
