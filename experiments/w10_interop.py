"""Regenerate results/w10_* for E39-E40: python3 -m experiments.w10_interop (about 3 minutes)."""
from multiprocessing import Pool

from experiments.w01_staffing import summarize, write_csv
from factory.fleet import TICKS, WARMUP
from factory.interop import MODES, simulate_interop
from experiments.w03_line import lane_plot
from factory.reliability import percentile

SEEDS = range(30)
LOADS = (.5, .8, .95)
SHARES = (.5, .6, .7)
JOB_ROBOTS = 20
ROBOTS = (10, 20, 30, 40, 60)
TRAFFIC_LOAD = .8
HELP_MINUTES = (2, 10, 30)
HOURS = (TICKS - WARMUP) / 1800
KEY = ["mode", "rule", "robots", "load", "share", "traffic", "help_min"]
METRICS = ["mean_wait_s", "p95_wait_s", "max_wait_s", "mean_wait_a_s", "mean_wait_b_s",
           "per_hour", "completed_pct", "lent_pct", "visits", "jammed_pct"]


def cases():
    jobs = [(mode, rule, JOB_ROBOTS, load, share, "shared", 0) for rule in ("pair", "nearest")
            for mode in MODES for load in LOADS for share in SHARES]
    traffic = [(mode, "pair", n, TRAFFIC_LOAD, .5, "shared", 0) for mode in MODES for n in ROBOTS]
    traffic += [(mode, "pair", n, TRAFFIC_LOAD, .5, "separate", 10) for mode in MODES for n in ROBOTS]
    traffic += [("shared", "pair", n, TRAFFIC_LOAD, .5, "separate", m) for m in HELP_MINUTES
                for n in ROBOTS if m != 10]
    return {"jobs": jobs, "traffic": traffic}


def run(case):
    (mode, rule, robots, load, share, traffic, minutes), seed = case
    fleet, log, lent = simulate_interop(mode, robots, load, share, seed, traffic == "shared", rule,
                                        minutes * 30)
    seconds = [2 * w for _, w in log]
    a, b = ([2 * w for job, w in log if job[3] == v] for v in (0, 1))

    def mean(values):
        return round(sum(values) / len(values), 1)

    return [*case[0], seed, mean(seconds), percentile(seconds, 95), max(seconds), mean(a), mean(b),
            round(fleet.done / HOURS, 1), round(100 * fleet.done / len(log), 1),
            round(100 * lent / len(log), 1), fleet.visits,
            round(100 * fleet.jammed / (TICKS - WARMUP), 1)]


def summary_rows(rows):
    """summarize() groups by three columns, so pass the whole key as the first."""
    n = len(KEY)
    packed = [[tuple(r[:n]), "", "", *r[n:]] for r in rows]
    return [[*key, *rest] for key, _, _, *rest in summarize(packed, METRICS)]


def main():
    groups = cases()
    todo = sorted({(c, s) for group in groups.values() for c in group for s in SEEDS},
                  key=lambda c: (-c[0][2], c))
    with Pool() as pool:                         # biggest fleets first keeps the cores busy
        found = dict(zip(todo, pool.imap(run, todo, chunksize=2)))
    median = {}
    for name, group in groups.items():
        rows = [found[c, s] for c in group for s in SEEDS]
        write_csv(f"w10_{name}_shifts.csv", [*KEY, "seed", *METRICS], rows)
        summary = summary_rows(rows)
        write_csv(f"w10_{name}_summary.csv", [*KEY, "metric", "shifts", "p5", "median", "p95", "max"],
                  summary)
        median |= {(tuple(r[:len(KEY)]), r[len(KEY)]): r[-3] for r in summary}

    names = {f"{int(load * 100)}% {int(share * 100)}/{int(100 - share * 100)}": (load, share)
             for load in LOADS[1:] for share in SHARES}
    lane_plot("w10_jobs.svg", "任務越不均，互相支援越有用 · Lending helps most when jobs are uneven",
              "任務平均等待，20 台；列為工作量與任務分配 · Mean job wait; rows: load, job split",
              "平均等待（秒）· Mean wait (seconds)", list(names), "",
              [("I1 各自派工", "a"), ("I2 忙時支援", "b"), ("I3 統一派工", "c")], 180,
              lambda row, k: median[(MODES[k], "pair", JOB_ROBOTS, *names[row], "shared", 0),
                                    "mean_wait_s"],
              [(v, v) for v in range(0, 161, 40)], 175)
    percent = [(v, f"{v}%") for v in range(0, 101, 20)]
    plans = (("separate", "separate", 10), ("shared", "separate", 10), ("separate", "shared", 0))
    lane_plot("w10_traffic.svg", "機器人一多，交通資訊才是關鍵 · With more robots, traffic data decides",
              "4 小時內完成的任務比例，越高越好 · Share of jobs completed, higher is better",
              "完成比例 · Completed", list(ROBOTS), " 台",
              [("都不共享 neither", "a"), ("只共享任務 jobs only", "b"),
               ("只共享交通 traffic only", "c")], 205,
              lambda n, k: median[(plans[k][0], "pair", n, TRAFFIC_LOAD, .5, *plans[k][1:]),
                                  "completed_pct"], percent, 112)
    lane_plot("w10_help.svg", "人來得快有幫助，但救不了 60 台 · Fast help works, but not at 60 robots",
              "統一派工、不共享交通時的完成比例 · Shared jobs, no traffic data: share completed",
              "完成比例 · Completed", list(ROBOTS), " 台",
              [(f"{m} 分鐘到場 {m} min", c) for m, c in zip(HELP_MINUTES, "abc")], 190,
              lambda n, k: median[("shared", "pair", n, TRAFFIC_LOAD, .5, "separate",
                                   HELP_MINUTES[k]), "completed_pct"], percent, 112)


if __name__ == "__main__":
    main()
