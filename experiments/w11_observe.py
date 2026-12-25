"""Regenerate results/w11_* for E43-E44: python3 -m experiments.w11_observe (about 3 minutes)."""
from multiprocessing import Pool

from experiments.w01_staffing import summarize, write_csv
from factory.fleet import TICKS, WARMUP
from factory.interop import simulate_interop
from experiments.w03_line import lane_plot
from factory.observe import (Monitor, count_false_alarms, exact_false_alarms, exact_silence_delay,
                     silence_delays)
from factory.reliability import percentile

INTERVALS = (2, 10, 30, 60)                      # seconds between reports
LOSSES = (.01, .05, .2)
BURSTS = (0, 10, 60, 300)                        # 0: reports are lost one by one
MISSES = (2, 3, 5)
FLEET, SIM_HOURS, STOPS = 1000, 2, 4000
STOPS_PER_HOUR = 60                              # W1: 1,000 robots, one attempt a minute, 0.1% fail

SEEDS = range(30)
STILL = (20, 30, 60, 120)                        # seconds without moving before an alarm
HOURS = (TICKS - WARMUP) / 1800
KEY = ["robots", "help_min", "interval_s", "still_s", "loss", "burst_s"]
METRICS = ["per_hour", "alarms_per_hour", "false_per_hour", "true_alarm_pct", "jams_found",
           "median_delay_s", "jammed_pct"]


def silence_row(case):
    interval, loss, burst = case
    false = count_false_alarms(interval, MISSES, loss, burst, FLEET, SIM_HOURS, 0)
    rows = []
    for misses in MISSES:
        delays = silence_delays(interval, misses, loss, burst, STOPS, 0)
        exact = FLEET * exact_false_alarms(interval, misses, loss, burst)
        rows.append([interval, misses, loss, burst, FLEET * 3600 // interval,
                     round(false[misses] / SIM_HOURS, 1), round(exact, 3),
                     round(sum(delays) / STOPS, 1),
                     round(exact_silence_delay(interval, misses, loss, burst), 1),
                     round(percentile(delays, 50), 1), round(percentile(delays, 95), 1),
                     round(100 * STOPS_PER_HOUR / (STOPS_PER_HOUR + exact), 1)])
    return rows


def jam_cases():
    """(robots, help minutes, interval, still, loss, burst). Interval 0: known at once, as W10."""
    known = [(n, 2, 0, 0, 0, 0) for n in (20, 30, 40, 60)] + [(40, 10, 0, 0, 0, 0)]
    grid = [(40, 2, i, t, .05, 60) for i in INTERVALS for t in STILL if t >= i]
    losses = [(40, 2, i, 60, p, b) for i in (10, 60) for p in (0, *LOSSES) for b in (0, 60)
              if (p, b) not in ((0, 60), (.05, 60))]
    sizes = [(n, 2, 10, t, .05, 60) for n in (20, 30, 60) for t in STILL]
    slow = [(40, 10, 10, t, .05, 60) for t in STILL]
    return known + grid + losses + sizes + slow


def jam_row(job):
    (robots, minutes, interval, still, loss, burst), seed = job
    monitor = None
    if interval:
        monitor = Monitor(robots, interval // 2, still // 2, loss, burst, seed, minutes * 30)
    fleet, _, _ = simulate_interop("shared", robots, .8, seed=seed, shared_traffic=False,
                                   help_ticks=minutes * 30, monitor=monitor)
    row = [*job[0], seed, round(fleet.done / HOURS, 1)]
    jammed = round(100 * fleet.jammed / (TICKS - WARMUP), 1)
    if monitor is None:
        return [*row, 0, 0, 0, fleet.visits, 0, jammed]
    alarms = [a for a in monitor.alarms if a[0] >= WARMUP]
    true = sum(a[2] for a in alarms)
    return [*row, round(len(alarms) / HOURS, 2), round((len(alarms) - true) / HOURS, 2),
            round(100 * true / len(alarms), 1) if alarms else 100., len(monitor.delays),
            2 * percentile(monitor.delays, 50) if monitor.delays else 0, jammed]


def main():
    silence = [(i, p, b) for i in INTERVALS for p in LOSSES for b in BURSTS]
    jams = [(c, s) for c in jam_cases() for s in SEEDS]
    order = sorted(jams, key=lambda j: (-j[0][0], -j[0][3], j))
    with Pool() as pool:
        first = pool.map_async(silence_row, silence, chunksize=1)
        found = dict(zip(order, pool.imap(jam_row, order, chunksize=2)))
        quiet = [r for rows in first.get() for r in rows]
    write_csv("w11_silence.csv", ["interval_s", "misses", "loss", "burst_s", "reports_per_hour",
                                  "false_per_hour", "exact_false_per_hour", "mean_delay_s",
                                  "exact_mean_delay_s", "median_delay_s", "p95_delay_s",
                                  "true_alarm_pct"], quiet)
    rows = [found[j] for j in jams]
    write_csv("w11_jam_shifts.csv", [*KEY, "seed", *METRICS], rows)
    n = len(KEY)
    packed = [[tuple(r[:n]), "", "", *r[n:]] for r in rows]
    summary = [[*key, *rest] for key, _, _, *rest in summarize(packed, METRICS)]
    write_csv("w11_jam_summary.csv", [*KEY, "metric", "shifts", "p5", "median", "p95", "max"], summary)
    plots({tuple(r[:4]): r[-1] for r in quiet}, {(*r[:n + 1],): r[-3] for r in summary})


def plots(real, median):
    percent = [(v, f"{v}%") for v in range(0, 101, 20)]
    names = {f"{i} 秒 × {k}": (i, k) for i in (10, 30, 60) for k in (3, 5)}
    lane_plot("w11_silence.svg", "斷線成串時，多數警報是假的 · Bursts make most alarms false",
              "停擺警報中真的比例，遺失 5%；列為間隔 × 連續幾次 · Share real; rows: interval × misses",
              "真的警報比例 · Alarms that are real", list(names), "",
              [("零星遺失 one by one", "a"), ("斷線 60 秒 outages", "b"),
               ("斷線 300 秒 outages", "c")], 195,
              lambda row, k: real[(*names[row], .05, (0, 60, 300)[k])], percent, 110)

    def jam(robots, still, metric):
        key = (robots, 2, 10, still, .05, 60) if still else (robots, 2, 0, 0, 0, 0)
        return median[(*key, metric)]

    waits = {"立刻知道": 0} | {f"{t} 秒": t for t in STILL}
    lane_plot("w11_jam.svg", "門檻太長，互卡就一直沒人處理 · Long thresholds leave jams standing",
              "有互卡在等人的時間；列為停多久才發警報 · Time with a ring waiting; rows: threshold",
              "占全班時間 · Share of the shift", list(waits), "",
              [("30 台 robots", "a"), ("40 台 robots", "b")], 150,
              lambda row, k: jam((30, 40)[k], waits[row], "jammed_pct"),
              [(v, f"{v}%") for v in range(0, 61, 10)], 62)
    lane_plot("w11_true.svg", "門檻太短，塞車會被當成互卡 · Short thresholds mistake queues for jams",
              "互卡警報中真的比例；列為停多久才發警報 · Share of jam alarms that are real; rows: threshold",
              "真的警報比例 · Alarms that are real", [f"{t} 秒" for t in STILL], "",
              [("30 台 robots", "a"), ("40 台 robots", "b"), ("60 台 robots", "c")], 150,
              lambda row, k: jam((30, 40, 60)[k], waits[row], "true_alarm_pct"), percent, 110)


if __name__ == "__main__":
    main()
