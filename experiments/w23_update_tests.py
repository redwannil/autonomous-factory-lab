"""E73: which way of checking an update still works when failures come in clusters?

Run: python3 -m experiments.w23_update_tests     (about 35 minutes on 4 cores)

1,000 robots with W22's failures, 13 people, 240 chargers, dual systems. U5 to U8 are W17's. U9 has
one anytime-valid test for the whole rollout (factory/site.py, Plan), stages of 100, 300, 500 and all
but 30, and compares robots of the same area and age group.

Limits as in W17, but the third as a probability, as Uber does: each must hold in 95% of 300 runs.
1  good version: no hour more than 2% below the same run without an update
2  good version: 95% of robots run it within 24 hours
3  version failing twice as often: at most 2% of output lost over 48 hours

The claims were written after trials on seeds 1000-1099, before seeds 2000-2299 were run. "Clearly"
means that the 95% interval lies on one side.
A  With clusters of 5, U5 and U7 stop clearly more good versions than with independent failures;
   U9 stops no more than its 1%.
B  If the reference rate is out of date (the real one is 1.4 times as high), U5 stops clearly more
   than half of all good versions.
C  If the reference rate is right, U5 loses clearly less than U9 to a version failing twice as often.
D  A bug that starts 12 hours after installation costs clearly less with U9 than with U6, but
   clearly more than 2%.
E  On the normal site no strategy clearly meets all three limits.
"""
from multiprocessing import Pool

from experiments.w01_staffing import write_csv
from experiments.w03_line import lane_plot
from experiments.w13_robustness import paired
from experiments.w17_strategies import interval, mean, often
from experiments.w22_measured_faults import REAL
from factory.ota import START
from factory.site import REAL_RATE, Bug, Faults, Limits, Plan, simulate_site

SEEDS, FEW = range(2000, 2300), range(2000, 2050)
MOST_LOST, DAY = 2, 1440
NORMAL = Limits(charging=True, install_fail=.01, rollback_fail=.01)
SITES = {"normal": NORMAL,
         "all problems": NORMAL._replace(**{k: v for name, change in REAL.items() if name != "update"
                                            for k, v in change.items()})}
# name: (strategy, settings)
STRATEGIES = {"U3": ("U3", {}), "U5": ("U5", {}), "U5, old rate": ("U5", {"nominal": REAL_RATE / 1.4}),
              "U6": ("U6", {}), "U7": ("U7", {}), "U8": ("U8", {}), "U9": ("U8", {"plan": Plan()})}
BUGS = {"twice": Bug(2), "late bug": Bug(5, 720), "hardware bug": Bug(20, 0, .1)}
CLUSTERS = (1, 2, 5)
CLUSTER_TESTS = {**{u: STRATEGIES[u] for u in ("U5", "U6", "U7", "U8", "U9")},
                 "U9, every failure": ("U8", {"plan": Plan(incidents=False)})}
RATIOS = (1.2, 1.5, 2, 3, 5, 10)
ONSETS = (0, 360, 720, 1440)              # with 3 times as many failures
CURVES = ("U5", "U6", "U8", "U9")
HELD = (30, 100, 200, 400)


def run(job):
    limits, strategy, settings, bug, cluster, seed = job
    x = simulate_site(strategy, REAL_RATE, limits, "R2", failure=REAL_RATE, faults=Faults(cluster=cluster),
                      bug=bug, staff=13, seed=seed, **settings)
    done = x.updated_at - START if x.updated_at and not x.stop_batch else 0
    return x.successes, done, x.stop_batch, x.stop_minute - START if x.stop_batch else "", x.hourly


def main(seeds=SEEDS, few=FEW, write=write_csv, plots=True):
    cases = {}
    for site, limits in SITES.items():
        cases["main", site, "none", "good"] = (limits, "none", {}, None, 2., seeds)
        for name, (strategy, settings) in STRATEGIES.items():
            for version, bug in {"good": None, **BUGS}.items():
                cases["main", site, name, version] = (limits, strategy, settings, bug, 2.,
                                                      seeds if version in ("good", "twice") else few)
    for c in CLUSTERS:
        for name, (strategy, settings) in CLUSTER_TESTS.items():
            cases["cluster", c, name] = (NORMAL, strategy, settings, None, float(c), seeds)
    for name in CURVES:
        for ratio in RATIOS:
            cases["ratio", ratio, name] = (NORMAL, *STRATEGIES[name], Bug(ratio), 2., few)
        for onset in ONSETS:
            cases["onset", onset, name] = (NORMAL, *STRATEGIES[name], Bug(3, onset), 2., few)
    for h in HELD:
        for version in ("twice", "late bug"):
            cases["held", h, version] = (NORMAL, "U8", {"plan": Plan(held=h)}, BUGS[version], 2., few)
    unique = {}
    for *case, some in cases.values():
        for s in some:
            unique[repr((*case, s))] = (*case, s)
    with Pool() as pool:
        runs = dict(zip(unique, pool.map(run, unique.values(), 4)))
    got = {key: [runs[repr((*case, s))] for s in some] for key, (*case, some) in cases.items()}

    def lost(key, site="normal"):
        plain = got["main", site, "none", "good"]
        return [100 * (1 - a[0] / b[0]) for a, b in zip(got[key], plain)]

    def cost(key, site="normal"):
        return paired([0] * len(got[key]), lost(key, site))

    def stopped(key):
        hits = sum(r[2] > 0 for r in got[key])
        return hits, interval(hits, len(got[key]))

    shifts, table, verdicts, whole = [], [], [], {}
    for site in SITES:
        plain = got["main", site, "none", "good"]
        for name in STRATEGIES:
            held = {}
            for version in ("good", *BUGS):
                key = "main", site, name, version
                loss, n = lost(key, site), len(got[key])
                worst = [max(100 * (1 - a / b) for a, b in zip(r[4], p[4])) for r, p in zip(got[key], plain)]
                some = seeds if n == len(seeds) else few
                shifts += [[site, name, version, s, *r[:4], round(v, 3), round(w, 2)]
                           for s, r, v, w in zip(some, got[key], loss, worst)]
                steady, in_time = sum(w <= 2 for w in worst), sum(0 < r[1] <= DAY for r in got[key])
                little = sum(v <= MOST_LOST for v in loss)
                held[version] = steady, in_time, little, n
                done = sorted(r[1] for r in got[key] if r[1])
                late = sorted(r[3] for r in got[key] if r[2])
                table.append([site, name, version, n, *(round(v, 2) for v in cost(key, site)),
                              round(100 * little / n, 1), round(100 * steady / n, 1),
                              round(100 * in_time / n, 1), round(done[len(done) // 2] / 60, 1) if done else "",
                              round(100 * len(late) / n, 1),
                              round(late[len(late) // 2] / 60, 1) if late else ""])
            n = held["good"][3]
            tests = [often(held["good"][0], n), often(held["good"][1], n), often(held["twice"][2], n)]
            whole[site, name] = "no" if "no" in tests else "unclear" if "unclear" in tests else "yes"
            verdicts.append([site, name, *tests, whole[site, name]])
    write("w23_shifts.csv", ["site", "strategy", "version", "seed", "successes", "minutes_to_95pct",
                             "stop_batch", "minutes_to_stop", "lost_pct", "worst_hour_pct"], shifts)
    write("w23_summary.csv", ["site", "strategy", "version", "runs", "lost_pct", "margin", "lost_2pct_or_less",
                              "steady_runs_pct", "within_24h_pct", "median_hours_to_95pct", "stopped_pct",
                              "median_hours_to_stop"], table)
    write("w23_verdicts.csv", ["site", "strategy", "steady_hours", "within_24h", "bad_version_contained",
                               "without_interruption"], verdicts)
    rows = []
    for c in CLUSTERS:
        for name in CLUSTER_TESTS:
            hits, (low, high) = stopped(("cluster", c, name))
            rows.append([c, name, len(seeds), *(round(100 * v, 1) for v in (hits / len(seeds), low, high))])
    write("w23_clusters.csv", ["cluster", "strategy", "runs", "stopped_pct", "low_pct", "high_pct"], rows)
    curves = [[kind, x if kind == "ratio" else x // 60, name, len(few),
               *(round(v, 2) for v in cost((kind, x, name))),
               round(100 * stopped((kind, x, name))[0] / len(few), 1)]
              for kind, xs in (("ratio", RATIOS), ("onset", ONSETS)) for x in xs for name in CURVES]
    write("w23_curves.csv", ["varied", "value", "strategy", "runs", "lost_pct", "margin", "stopped_pct"],
          curves)
    write("w23_held.csv", ["held", "version", "runs", "lost_pct", "margin", "stopped_pct"],
          [[h, v, len(few), *(round(x, 2) for x in cost(("held", h, v))),
            round(100 * stopped(("held", h, v))[0] / len(few), 1)]
           for h in HELD for v in ("twice", "late bug")])

    # Claims
    def rate(c, name):
        return stopped(("cluster", c, name))
    more = all(rate(5, u)[1][0] > rate(1, u)[1][1] for u in ("U5", "U7"))
    old = stopped(("main", "normal", "U5, old rate", "good"))[1]
    known = paired(lost(("main", "normal", "U5", "twice")), lost(("main", "normal", "U9", "twice")))
    late = paired(lost(("main", "normal", "U9", "late bug")), lost(("main", "normal", "U6", "late bug")))
    left = cost(("main", "normal", "U9", "late bug"))
    write("w23_claims.csv", ["claim", "result", "detail"], [
        ["A", "yes" if more and rate(5, "U9")[1][0] <= .01 else "no",
         "; ".join(f"{u} {100 * rate(1, u)[0] / len(seeds):.1f} to {100 * rate(5, u)[0] / len(seeds):.1f}%"
                   for u in ("U5", "U7", "U9"))],
        ["B", "yes" if old[0] > .5 else "no", f"{100 * old[0]:.1f} to {100 * old[1]:.1f}%"],
        ["C", "yes" if known[0] > known[1] else "no", f"{known[0]:.2f} +-{known[1]:.2f}"],
        ["D", "yes" if late[0] > late[1] and left[0] - left[1] > MOST_LOST else "no",
         f"{late[0]:.2f} +-{late[1]:.2f} less; {left[0]:.2f} +-{left[1]:.2f} lost"],
        ["E", "yes" if "yes" not in [whole["normal", u] for u in STRATEGIES] else "no",
         "; ".join(f"{u}: {whole['normal', u]}" for u in STRATEGIES)]])
    if not plots:
        return
    false = {(r[0], r[1]): r[3] for r in rows}
    names = {"U5": "U5 帳面值 fixed rate", "U7": "U7 和更新前比 before", "U8": "U8 留 30 台 30 held",
             "U9": "U9 新檢定 new test"}
    lane_plot("w23_false_stops.svg", "故障會成群時，有些檢查常誤停好版本 · Clusters cause false stops",
              "好版本被退掉的班次，300 班 · Runs in which a good version was rolled back",
              "被誤停 · Stopped by mistake", list(names.values()), "",
              [("各自獨立 independent", "a"), ("每群 2 台 clusters of 2", "b"),
               ("每群 5 台 clusters of 5", "c")], 200,
              lambda label, k: false[CLUSTERS[k], next(n for n, v in names.items() if v == label)],
              [(v, f"{v}%") for v in range(0, 81, 20)], 90)


if __name__ == "__main__":
    main()
