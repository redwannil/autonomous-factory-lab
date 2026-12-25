"""Regenerate results/w17_* for E63-E64: python3 -m experiments.w17_strategies (about 25 minutes).

Can 1,000 robots all get new software without interrupting production? The approved draft
(BACKLOG.md) fixed three limits:

1  no hour is more than 2% below the same run without an update (good version);
2  95% of robots run the good version within 24 hours of the order;
3  at most 2% of output is lost over 48 hours when the new version fails twice as often.

Limits 1 and 2 must hold in at least 95% of runs, limit 3 on average. Each verdict is "yes" or "no"
only if the whole 95% interval is on one side, otherwise "unclear". The first published version
averaged limit 1 over the runs for each clock hour; that measure is kept in its own column.

Reported beside them: the two bugs of W16. Where most good versions are rolled back, a bad one is
"contained" only because hardly anything is installed, so those cells say "not meaningful".
Dual-system robots (W6's R2), 12 people, 240 chargers. Strategies were tried out on seeds below 600.
"""
from math import comb
from multiprocessing import Pool

from experiments.w01_staffing import write_csv
from experiments.w03_line import lane_plot
from experiments.w13_robustness import paired
from factory.ota import START
from factory.site import BUGS, MORE, NORMAL, OLDEST, STRATEGIES, Limits, simulate_site

SEEDS, BAD_SEEDS = range(1000, 1300), range(1000, 1050)
RATE = .001
FAULTS = {"install_fail": NORMAL.install_fail, "rollback_fail": NORMAL.rollback_fail}
SITES = {"normal": Limits(charging=True, **FAULTS), "all scenarios": NORMAL._replace(**MORE)}
# version: (failure rate, extra limits)
VERSIONS = {"good": (RATE, {}), "twice": (2 * RATE, {}),
            "hardware bug": (RATE, {"variant": BUGS["variant"]}), "late bug": (RATE, {"late": BUGS["late"]})}
MOST_LOST, DAY_MINUTES, MOST_RUNS = 2, 1440, .95

# E64: a good version where the oldest robots, with the smallest batteries, fail 3 times as often.
# (strategy, nominal failure rate or None, only robots that plug in after the batch opened)
OLD_SITE = Limits(charging=True, aging=NORMAL.aging, old=MORE["old"], **FAULTS)
TRUE_RATE = RATE * (1 + OLDEST * (MORE["old"] - 1))
FIRST = [("U2", RATE, False), ("U4", RATE, False), ("U5", RATE, False), ("U2", TRUE_RATE, False),
         ("U4", TRUE_RATE, False), ("U4", TRUE_RATE, True), ("U5", TRUE_RATE, False),
         ("U6", None, False), ("U8", None, False)]


def seeds(version):
    return SEEDS if version == "good" else BAD_SEEDS


def run(job):
    site, version, strategy, seed = job
    rate, bug = VERSIONS[version]
    limits = SITES["all scenarios"]._replace(hazard=0.) if site == "no hazards" else SITES[site]
    s = simulate_site(strategy, rate, limits._replace(**bug), "R2", failure=RATE, seed=seed)
    return [s.successes, s.updated_at - START if s.updated_at and not s.stop_batch else 0,
            s.stop_batch, s.stop_minute, s.exposed, s.on_new, s.hourly]


def first(job):
    (strategy, nominal, newcomers), seed = job
    return simulate_site(strategy, RATE, OLD_SITE, "R2", failure=RATE, seed=seed, nominal=nominal,
                         newcomers=newcomers).stop_batch


def mean(values):
    return sum(values) / len(values)


def interval(hits, runs):
    """Exact 95% interval of a share (Clopper-Pearson)."""
    def above(p, k):                              # P(X >= k)
        return sum(comb(runs, i) * p ** i * (1 - p) ** (runs - i) for i in range(k, runs + 1))

    def solve(k, chance):
        low, high = 0., 1.
        for _ in range(50):
            middle = (low + high) / 2
            low, high = (middle, high) if above(middle, k) < chance else (low, middle)
        return low
    return solve(hits, .025) if hits else 0., solve(hits + 1, .975) if hits < runs else 1.


def often(hits, runs):
    low, high = interval(hits, runs)
    return "yes" if low >= MOST_RUNS else "no" if high < MOST_RUNS else "unclear"


def small(lost, margin):
    return "yes" if lost + margin <= MOST_LOST else "no" if lost - margin > MOST_LOST else "unclear"


def main():
    jobs = [(site, version, strategy, seed) for site in SITES for version in VERSIONS
            for strategy in STRATEGIES if strategy != "none" or version == "good" for seed in seeds(version)]
    jobs += [("no hazards", "good", u, seed) for u in ("U7", "U8") for seed in SEEDS]
    trials = [(case, seed) for case in FIRST for seed in SEEDS]
    with Pool() as pool:
        runs = dict(zip(jobs, pool.map(run, jobs, chunksize=4)))
        stops = dict(zip(trials, pool.map(first, trials, chunksize=8)))

    shifts, table, value = [], [], {}
    for site in SITES:
        for version in VERSIONS:
            for strategy in STRATEGIES if version == "good" else STRATEGIES[1:]:
                got = [runs[site, version, strategy, s] for s in seeds(version)]
                plain = [runs[site, "good", "none", s] for s in seeds(version)]
                lost = [100 * (1 - g[0] / p[0]) for g, p in zip(got, plain)]
                drops = [[100 * (1 - a / b) for a, b in zip(g[-1], p[-1])] for g, p in zip(got, plain)]
                shifts += [[site, version, strategy, s, *g[:-1], round(max(d), 2)]
                           for s, g, d in zip(seeds(version), got, drops)]
                if strategy == "none":
                    continue
                cost, n = paired([0] * len(got), lost), len(got)
                steady = sum(max(d) <= MOST_LOST for d in drops)
                in_time = sum(0 < g[1] <= DAY_MINUTES for g in got)
                done = sorted(g[1] for g in got if g[1])
                value[site, version, strategy] = [*cost, steady, in_time, n]
                table.append([site, version, strategy, n, *(round(v, 2) for v in cost),
                              round(max(mean(hour) for hour in zip(*drops)), 1), round(100 * steady / n, 1),
                              round(done[len(done) // 2] / 60, 1) if done else "", round(100 * in_time / n, 1),
                              round(100 * mean([0 < g[2] <= 3 for g in got]), 1),
                              round(100 * mean([g[2] > 3 for g in got]), 1)])
    write_csv("w17_shifts.csv", ["site", "version", "strategy", "seed", "successes", "minutes_to_95pct",
                                 "stop_batch", "stop_minute", "exposed", "on_new", "worst_hour_pct"], shifts)
    write_csv("w17_summary.csv", ["site", "version", "strategy", "runs", "lost_pct", "margin_pct",
                                  "worst_mean_hour_pct", "steady_runs_pct", "median_hours_to_95pct",
                                  "within_24h_pct", "stopped_during_pct", "stopped_after_pct"], table)
    rows = []
    for site in SITES:
        for strategy in STRATEGIES[1:]:
            _, _, steady, in_time, n = value[site, "good", strategy]
            tests = [often(steady, n), often(in_time, n), small(*value[site, "twice", strategy][:2])]
            whole = "no" if "no" in tests else "unclear" if "unclear" in tests else "yes"
            rows.append([site, strategy, *tests, whole,
                         *(small(*value[site, bug, strategy][:2]) if in_time >= n / 2 else "not meaningful"
                           for bug in ("hardware bug", "late bug"))])
    write_csv("w17_verdicts.csv", ["site", "strategy", "steady_hours", "within_24h", "bad_version_contained",
                                   "without_interruption", "hardware_bug_contained",
                                   "late_bug_contained"], rows)
    out = []
    for case in FIRST:
        hit = [stops[case, s] for s in SEEDS]
        low, high = interval(sum(h > 0 for h in hit), len(hit))
        out.append([case[0], "robots on the old version" if case[1] is None else f"{100 * case[1]:.2f}%",
                    "yes" if case[2] else "no", len(hit), round(100 * mean([h > 0 for h in hit]), 1),
                    round(100 * low, 1), round(100 * high, 1),
                    *(sum(h == b for h in hit) for b in (1, 2, 3, 4))])
    write_csv("w17_false_stops.csv", ["strategy", "compares_with", "newcomers_only", "runs", "stopped_pct",
                                      "low_pct", "high_pct", "batch_1", "batch_2", "batch_3", "after"], out)
    write_csv("w17_watching.csv", ["site", "strategy", "runs", "stopped_during", "stopped_after"],
              [[site, u, len(SEEDS), sum(0 < runs[site, "good", u, s][2] <= 3 for s in SEEDS),
                sum(runs[site, "good", u, s][2] > 3 for s in SEEDS)]
               for site in ("all scenarios", "no hazards") for u in ("U7", "U8")])
    lane_plot("w17_strategies.svg", "壞版本會造成多少損失？ · What does a bad version cost?",
              "正常工廠，48 小時 · Normal site, 48 hours", "少掉的產量 · Output lost",
              list(STRATEGIES[1:]), "", [("失敗率加倍 twice as many failures", "a"), ("延遲錯誤 late bug", "b")],
              290, lambda strategy, k: value["normal", ("twice", "late bug")[k], strategy][0],
              [(v, f"{v}%") for v in range(0, 51, 10)], 50)


if __name__ == "__main__":
    main()
