"""Regenerate results/w7_* for E27-E28: python3 -m experiments.w07_regression."""
from math import log10
from multiprocessing import Pool

from experiments.w01_staffing import LEFT, RIGHT, ROW, TOP, svg, write_csv
from experiments.w03_line import LINE_STYLE, legend
from factory.ota import simulate_ota
from factory.regression import (exact_fixed, exact_sequential, failure_times, fixed_test,
                        sequential_test, t1_limit, t2_limit)
from factory.reliability import percentile

FLOWS = 10_000
TESTS = (1000, 3000, 6000, 10_000, 20_000, 30_000, 60_000, 100_000)
VERSIONS = {"better": .0005, "same": .001, "borderline": .0015, "worse": .002, "bad": .005}
ROLLOUT_SEEDS = range(100)
CURVE = ["rule", "tests", "version", "max_failures", "flows", "released_pct", "exact_released_pct",
         "mean_tests", "exact_mean_tests", "median_tests", "p95_tests", "undecided_pct"]


def curve_rows(version):
    rate = VERSIONS[version]
    limits = [(rule, n, limit(n)) for rule, limit in (("T1", t1_limit), ("T2", t2_limit))
              for n in TESTS]
    released = [0] * len(limits)
    sequential = []
    for seed in range(FLOWS):                    # every rule judges the same test sequence
        times = failure_times(rate, seed)
        for i, (_, n, limit) in enumerate(limits):
            released[i] += fixed_test(times, n, limit).released
        sequential.append(sequential_test(times))
    rows = [[rule, n, version, limit, FLOWS, round(100 * count / FLOWS, 2),
             round(100 * exact_fixed(rate, n, limit), 2), n, n, n, n, 0]
            for (rule, n, limit), count in zip(limits, released)]
    share, mean, undecided = exact_sequential(rate)
    lengths = [d.tests for d in sequential]
    rows.append(["T3", "varies", version, "", FLOWS,
                 round(100 * sum(d.released for d in sequential) / FLOWS, 2), round(100 * share, 2),
                 round(sum(lengths) / FLOWS), round(mean), percentile(lengths, 50),
                 percentile(lengths, 95), round(100 * undecided, 2)])
    return rows


def rollout(case):
    """W5 shift: A updates everyone, C is the gated 30, 100, all rollout."""
    strategy, version, seed = case
    return simulate_ota(strategy, VERSIONS.get(version, 0), (30, 100), 120, seed=seed).successes


def log_plot(name, title, subtitle, axis, levels, rows, value, unit=""):
    """T1 and T2 against tests (log scale); T3 as one point at its mean number of tests."""
    step = levels[0] - levels[1]

    def x(n):
        return LEFT + (RIGHT - LEFT) * (log10(n) - 2.9) / 2.2

    def y(v):
        return TOP + 24 + ROW * (levels[0] - v) / step

    marks = [f'<line class="grid" x1="{LEFT}" x2="{RIGHT}" y1="{y(v)}" y2="{y(v)}"/>' for v in levels]
    marks += legend([("T1 有問題才擋", "a"), ("T2 證明沒問題才放", "b"),
                     ("T3 邊測邊判斷（平均次數）", "c")], 200)
    for rule, c in (("T1", "a"), ("T2", "b"), ("T3", "c")):
        points = [(x(r[8]), y(value(r)), r) for r in rows if r[0] == rule]
        if len(points) > 1:
            path = "L".join(f"{px:.1f},{py:.1f}" for px, py, _ in points)
            marks.append(f'<path class="line l{c}" d="M{path}"/>')
        marks += [f'<circle class="{c} ring" cx="{px:.1f}" cy="{py:.1f}" r="{7 if rule == "T3" else 5}">'
                  f'<title>{rule}, {r[8]}: {value(r):.1f}</title></circle>' for px, py, r in points]
    svg(name, title, subtitle, axis, [f"{v}{unit}" for v in levels],
        [(n, f"{n:,}") for n in (1000, 3000, 10_000, 30_000, 100_000)], x, marks, unit="",
        style=LINE_STYLE)


def main():
    cases = [("none", "old", s) for s in ROLLOUT_SEEDS]
    cases += [(k, v, s) for k in "AC" for v in VERSIONS for s in ROLLOUT_SEEDS]
    with Pool() as pool:
        curves = pool.map_async(curve_rows, VERSIONS, chunksize=1)
        successes = dict(zip(cases, pool.map(rollout, cases, chunksize=10)))
        curve = [row for rows in curves.get() for row in rows]
    write_csv("w7_curve.csv", CURVE, curve)
    change = {(k, v): sum(successes[k, v, s] - successes["none", "old", s] for s in ROLLOUT_SEEDS)
              / len(ROLLOUT_SEEDS) for k in "AC" for v in VERSIONS}
    write_csv("w7_rollout.csv", ["version", "all_at_once_change", "gated_change"],
              [[v, round(change["A", v]), round(change["C", v])] for v in VERSIONS])
    write_csv("w7_combined.csv", ["rule", "tests", "version", "exact_released_pct",
                                  "expected_change_all_at_once", "expected_change_gated"],
              [[r[0], r[1], r[2], r[6], round(r[6] / 100 * change["A", r[2]]),
                round(r[6] / 100 * change["C", r[2]])] for r in curve])

    axis = "測試次數（對數軸）· Tests (log scale)"
    percent = (100, 80, 60, 40, 20, 0)
    log_plot("w7_worse.svg", "測太少時，T1 會放行稍差的版本 · Short T1 tests release the worse version",
             "稍差（0.2%）被放行的機率，越低越好 · Chance of releasing the worse version, lower is better",
             axis, percent, [r for r in curve if r[2] == "worse"], lambda r: r[6], "%")
    log_plot("w7_same.svg", "測太少時，T2 會擋下好的版本 · Short T2 tests block a good version",
             "相同（0.1%）被放行的機率，越高越好 · Chance of releasing an equal version, higher is better",
             axis, percent, [r for r in curve if r[2] == "same"], lambda r: r[6], "%")
    log_plot("w7_loss.svg", "上線前測試能再減少損失 · Testing first cuts the remaining loss",
             "稍差版本的平均損失（千次），之後仍分批更新 · Worse version, expected loss (thousand), gated rollout",
             axis, (15, 12, 9, 6, 3, 0), [r for r in curve if r[2] == "worse"],
             lambda r: -r[6] / 100 * change["C", "worse"] / 1000)


if __name__ == "__main__":
    main()
