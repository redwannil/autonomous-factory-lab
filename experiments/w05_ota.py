"""Regenerate results/w5_* for E19-E20: python3 -m experiments.w05_ota."""
from multiprocessing import Pool

from experiments.w01_staffing import LEFT, RIGHT, ROW, TOP, summarize, svg, write_csv
from experiments.w03_line import LINE_STYLE, lane_plot, legend
from factory.ota import ALPHA, poisson_tail, simulate_ota
from factory.reliability import percentile

SEEDS = range(100)
VERSIONS = {"better": .0005, "worse": .002, "bad": .005}
FIRST = (10, 30, 100)
OBSERVE = (60, 120)
TRIALS = [f"{first}x{observe}" for first in FIRST for observe in OBSERVE]
CHECK_SEEDS = 2000       # first check only, so each run ends at minute 190
CHECK_RATES = {"same": .001, "worse": .002, "bad": .005}
HEADER = ["strategy", "version", "trial", "seed", "successes", "failures", "mean_wait_min",
          "waiting_at_close", "in_repair_at_close", "exposed_robots", "stop_batch",
          "stop_minute", "successes_vs_no_update"]
METRICS = HEADER[4:]


def cases():
    """trial is first batch x observation minutes, e.g. 10x60."""
    plans = [("none", "old", "-")]
    plans += [(s, v, "-" if s == "A" else "10x60") for s in "ABC" for v in VERSIONS]
    plans += [("C", v, f"{first}x{observe}") for first in FIRST for observe in OBSERVE
              for v in VERSIONS if (first, observe) != (10, 60)]
    return [(*plan, seed) for plan in plans for seed in SEEDS]


def shift_row(case):
    strategy, version, trial, seed = case
    first, observe = (10, 60) if trial == "-" else map(int, trial.split("x"))
    s = simulate_ota(strategy, VERSIONS.get(version, 0), (first, 100) if first < 100 else (100,),
                     observe, seed=seed)
    return [*case, s.successes, s.failures, round(sum(s.waits) / max(1, len(s.waits)), 2),
            s.waiting, s.in_repair, s.exposed, s.stop_batch, s.stop_minute]


def first_check(case):
    first, version, seed = case
    return simulate_ota("C", CHECK_RATES[version], (first,), minutes=190, seed=seed).stop_batch


def expected_detection(robots, observe, rate, old=.001):
    """Chance that one check stops the rollout, ignoring downtime."""
    count = next(k for k in range(1, 1000) if poisson_tail(robots * observe * old, k) < ALPHA)
    return poisson_tail(robots * observe * rate, count)


def loss_plot(name, rows):
    """One dot per shift, because C's outcomes split into groups a median would hide."""
    def x(v):
        return LEFT + (RIGHT - LEFT) * (v + 750e3) / 800e3

    marks = legend([("A 一次更新 · all at once", "a"), ("B 分批 · batches", "b"),
                    ("C 分批加自動停止 · with checks", "c")], 200)
    for i, version in enumerate(VERSIONS):
        for k, strategy in enumerate("ABC"):
            for r in rows:
                if r[:3] == [strategy, version, "-" if strategy == "A" else "10x60"]:
                    y = TOP + ROW * i + 8 + 16 * k + r[3] % 7 - 3
                    marks.append(f'<circle class="{"abc"[k]}" fill-opacity=".5" '
                                 f'cx="{x(r[-1]):.1f}" cy="{y}" r="3"/>')
    svg(name, "自動停止避開了大部分損失 · Checks avoid most of the loss",
        "每點一班，種子 0–99，相對於同種子不更新 · One dot per shift, against no update",
        "成功次數變化 · Change in successes", ("較好 better", "稍差 worse", "很差 bad"),
        [(v * 1000, f"{v}K") for v in range(-700, 1, 100)], x, marks, unit="", style=LINE_STYLE)


def main():
    checks = [(first, v, seed) for first in (10, 100) for v in CHECK_RATES
              for seed in range(CHECK_SEEDS)]
    with Pool() as pool:
        rows = pool.map(shift_row, cases(), chunksize=20)
        stops = pool.map(first_check, checks, chunksize=100)
    reference = {r[3]: r[4] for r in rows if r[0] == "none"}
    rows = [[*r, r[4] - reference[r[3]]] for r in rows]
    write_csv("w5_shifts.csv", HEADER, rows)
    write_csv("w5_summary.csv", ["strategy", "version", "trial", "metric", "shifts",
                                 "p5", "median", "p95", "max"], summarize(rows, METRICS))
    write_csv("w5_detection.csv", ["first_batch", "observe_min", "version", "seeds",
                                   "stopped_pct", "poisson_estimate_pct"],
              [[first, 60, v, CHECK_SEEDS,
                round(100 * sum(s for c, s in zip(checks, stops) if c[:2] == (first, v))
                      / CHECK_SEEDS, 2),
                round(100 * expected_detection(first, 60, CHECK_RATES[v]), 2)]
               for first in (10, 100) for v in CHECK_RATES])

    group = {}
    for r in rows:
        group.setdefault(tuple(r[:3]), []).append(r)
    # Stopped before the final batch (every C trial's last batch is the whole fleet).
    early = {k: sum(r[9] < 1000 for r in g) for k, g in group.items() if k[0] == "C"}
    loss = {k: -sum(r[-1] for r in g) / len(g) / 1000 for k, g in group.items()}
    write_csv("w5_trials.csv", ["trial", "version", "shifts", "stopped_before_full",
                                "stopped_after_full", "never_stopped", "mean_change"],
              [[t, v, len(g), early["C", v, t], sum(r[10] > 0 for r in g) - early["C", v, t],
                sum(r[10] == 0 for r in g), round(sum(r[-1] for r in g) / len(g))]
               for t in TRIALS for v in VERSIONS for g in [group["C", v, t]]])
    loss_plot("w5_loss.svg", rows)
    names = [t.replace("x", "×") for t in TRIALS]
    lane_plot("w5_caught.svg", "看久一點，比較抓得到小問題 · Longer watching catches subtler faults",
              "全面更新前就停止的比例；列為首批台數×觀察分鐘 · Rows: first batch × minutes watched",
              "比例（%）· Share of shifts (%)", names, "",
              [("稍差 0.2% · worse", "a"), ("很差 0.5% · bad", "b")], 170,
              lambda t, k: early["C", ("worse", "bad")[k], TRIALS[names.index(t)]],
              [(v, v) for v in range(0, 101, 20)], 108)
    lane_plot("w5_trial_loss.svg", "先更新 30 台的平均損失最低 · Starting with 30 loses least",
              "相對於不更新；列為首批台數×觀察分鐘 · Against no update; rows: first batch × minutes watched",
              "平均損失（千次）· Mean loss (thousand)", names, "",
              [("稍差 0.2% · worse", "a"), ("很差 0.5% · bad", "b")], 170,
              lambda t, k: loss["C", ("worse", "bad")[k], TRIALS[names.index(t)]],
              [(v, v) for v in range(0, 41, 10)], 42)


if __name__ == "__main__":
    main()
