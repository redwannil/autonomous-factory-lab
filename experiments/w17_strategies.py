"""Regenerate results/w17_* for E63-E64: python3 -m experiments.w17_strategies (about 12 minutes).

Can 1,000 robots all get new software without interrupting production? A strategy does it if, as
fixed in the approved draft (BACKLOG.md) before any run:

1  no clock hour is more than 2% below the same runs without an update (good version);
2  95% of robots run the good version within 24 hours of the order, in at least 95% of runs;
3  at most 2% of output is lost over 48 hours when the new version fails twice as often.

Reported beside them, not part of the rule: the two bugs of W16. Dual-system robots (W6's R2),
12 people, 240 chargers. Seeds 0-49; the strategies were tried out on seeds 100-115 only.
"""
from multiprocessing import Pool

from experiments.w01_staffing import write_csv
from experiments.w03_line import lane_plot
from experiments.w13_robustness import paired
from factory.ota import START
from factory.site import BUGS, MORE, NORMAL, OLDEST, STRATEGIES, Limits, simulate_site

SEEDS, FIRST_SEEDS = range(50), range(300)
RATE = .001
FAULTS = {"install_fail": NORMAL.install_fail, "rollback_fail": NORMAL.rollback_fail}
SITES = {"normal": Limits(charging=True, **FAULTS), "all scenarios": NORMAL._replace(**MORE)}
# version: (failure rate, extra limits)
VERSIONS = {"good": (RATE, {}), "twice": (2 * RATE, {}),
            "hardware bug": (RATE, {"variant": BUGS["variant"]}), "late bug": (RATE, {"late": BUGS["late"]})}
MOST_LOST, DAY_MINUTES, MOST_RUNS = 2, 1440, .95

# E64: a good version where the oldest robots, with the smallest batteries, fail 3 times as often.
OLD_SITE = Limits(charging=True, aging=NORMAL.aging, old=MORE["old"], **FAULTS)
TRUE_RATE = RATE * (1 + OLDEST * (MORE["old"] - 1))
FIRST = [("U2", RATE), ("U4", RATE), ("U5", RATE), ("U2", TRUE_RATE), ("U4", TRUE_RATE),
         ("U5", TRUE_RATE), ("U6", None)]


def run(job):
    site, version, strategy, seed = job
    rate, bug = VERSIONS[version]
    s = simulate_site(strategy, rate, SITES[site]._replace(**bug), "R2", failure=RATE, seed=seed)
    return [s.successes, s.updated_at - START if s.updated_at and not s.stop_batch else 0,
            s.stop_batch, s.stop_minute, s.exposed, s.on_new, s.hourly]


def first(job):
    (strategy, nominal), seed = job
    s = simulate_site(strategy, RATE, OLD_SITE, "R2", failure=RATE, seed=seed, nominal=nominal)
    return s.stop_batch


def mean(values):
    return sum(values) / len(values)


def main():
    jobs = [(site, version, strategy, seed) for site in SITES for version in VERSIONS
            for strategy in STRATEGIES if strategy != "none" or version == "good" for seed in SEEDS]
    trials = [(case, seed) for case in FIRST for seed in FIRST_SEEDS]
    with Pool() as pool:
        runs = dict(zip(jobs, pool.map(run, jobs, chunksize=2)))
        stops = dict(zip(trials, pool.map(first, trials, chunksize=4)))
    write_csv("w17_shifts.csv", ["site", "version", "strategy", "seed", "successes", "minutes_to_95pct",
                                 "stop_batch", "stop_minute", "exposed", "on_new"],
              [[*job, *result[:-1]] for job, result in runs.items()])

    table, value = [], {}
    for site in SITES:
        plain = [runs[site, "good", "none", s] for s in SEEDS]
        for version in VERSIONS:
            for strategy in STRATEGIES[1:]:
                got = [runs[site, version, strategy, s] for s in SEEDS]
                lost, margin = paired([0] * len(got), [100 * (1 - g[0] / p[0]) for g, p in zip(got, plain)])
                worst = max(mean([100 * (1 - g[-1][h] / p[-1][h]) for g, p in zip(got, plain)])
                            for h in range(48))
                done = sorted(g[1] for g in got if g[1])
                value[site, version, strategy] = [lost, worst, sum(m <= DAY_MINUTES for m in done) / len(got)]
                table.append([site, version, strategy, round(lost, 2), round(margin, 2), round(worst, 1),
                              round(done[len(done) // 2] / 60, 1) if done else "",
                              round(100 * value[site, version, strategy][2]),
                              round(100 * mean([g[2] > 0 for g in got]))])
    write_csv("w17_summary.csv", ["site", "version", "strategy", "lost_pct", "margin_pct", "worst_hour_pct",
                                  "median_hours_to_95pct", "within_24h_pct", "stopped_pct"], table)
    rows = []
    for site in SITES:
        for strategy in STRATEGIES[1:]:
            _, worst, in_time = value[site, "good", strategy]
            tests = [worst <= MOST_LOST, in_time >= MOST_RUNS, value[site, "twice", strategy][0] <= MOST_LOST]
            rows.append([site, strategy, *("yes" if t else "no" for t in (*tests, all(tests))),
                         *("yes" if value[site, bug, strategy][0] <= MOST_LOST else "no"
                           for bug in ("hardware bug", "late bug"))])
    write_csv("w17_verdicts.csv", ["site", "strategy", "steady_hours", "within_24h", "bad_version_contained",
                                   "without_interruption", "hardware_bug_contained",
                                   "late_bug_contained"], rows)
    write_csv("w17_false_stops.csv", ["strategy", "compares_with", "runs", "stopped_pct", "first_batch_pct"],
              [[strategy, "robots on the old version" if nominal is None else f"{100 * nominal:.2f}%",
                len(FIRST_SEEDS),
                round(100 * mean([stops[(strategy, nominal), s] > 0 for s in FIRST_SEEDS]), 1),
                round(100 * mean([stops[(strategy, nominal), s] == 1 for s in FIRST_SEEDS]), 1)]
               for strategy, nominal in FIRST])
    lane_plot("w17_strategies.svg", "壞版本會造成多少損失？ · What does a bad version cost?",
              "正常工廠，48 小時 · Normal site, 48 hours", "少掉的產量 · Output lost",
              list(STRATEGIES[1:]), "", [("失敗率加倍 twice as many failures", "a"), ("延遲錯誤 late bug", "b")],
              290, lambda strategy, k: value["normal", ("twice", "late bug")[k], strategy][0],
              [(v, f"{v}%") for v in range(0, 51, 10)], 50)


if __name__ == "__main__":
    main()
