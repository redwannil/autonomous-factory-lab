"""Regenerate results/w9_* for E35-E36: python3 -m experiments.w09_fleet (about 3 minutes)."""
from multiprocessing import Pool

from experiments.w01_staffing import LEFT, RIGHT, ROW, TOP, summarize, svg, write_csv
from factory.fleet import RULES, TICKS, WARMUP, simulate_fleet
from experiments.w03_line import LINE_STYLE, lane_plot, legend
from factory.reliability import percentile

SEEDS = range(30)
LOADS = (.5, .8, .95, 1.1)
LOAD_ROBOTS = 20
POOL = 50
ROBOTS = (5, 10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 100, 120, 150)
HOURS = (TICKS - WARMUP) / 1800
# off: robots pass through each other. release: blocked rings are moved on. stop: run ends there.
MODES = {"off": (False, False), "release": (True, True), "stop": (True, False)}
METRICS = ["per_hour", "per_robot_hour", "mean_wait_s", "p95_wait_s", "max_wait_s", "unserved",
           "empty_pct", "blocked_pct", "releases"]
LANES = [("D1 隨機派", "a"), ("D2 派最近的", "b"), ("D3 挑最近的配對", "c")]


def run(case):
    kind, rule, level, mode, seed = case
    robots, work = (LOAD_ROBOTS, {"load": level}) if kind == "load" else (level, {"pool": POOL})
    traffic, release = MODES[mode]
    s = simulate_fleet(rule, robots, **work, seed=seed, traffic=traffic, release=release)
    per_hour = round(s.done / HOURS, 1)
    if mode == "stop":
        return [rule, level, mode, seed, per_hour,
                "" if s.locked_at is None else round(s.locked_at / 30, 1)]
    moves = s.empty_moves + s.loaded_moves
    return [rule, level, mode, seed, per_hour, round(s.done / HOURS / robots, 2),
            round(2 * sum(s.waits) / len(s.waits), 1), 2 * percentile(s.waits, 95),
            2 * max(s.waits), s.unserved, round(100 * s.empty_moves / moves, 1),
            round(100 * s.blocked / (robots * (TICKS - WARMUP)), 1), s.releases]


def lock_rows(kind, rows):
    out = []
    for key in dict.fromkeys(tuple(r[:2]) for r in rows):
        shifts = [r for r in rows if tuple(r[:2]) == key]
        locked = sorted(r[5] for r in shifts if r[5] != "")
        rate = sorted(r[4] for r in shifts)
        out.append([kind, *key, len(shifts), len(locked),
                    percentile(locked, 50) if locked else "", percentile(rate, 50)])
    return out


def curve_plot(name, title, subtitle, levels, value):
    step = levels[0] - levels[1]

    def x(n):
        return LEFT + (RIGHT - LEFT) * n / 155

    def y(v):
        return TOP + 24 + ROW * (levels[0] - v) / step

    marks = [f'<line class="grid" x1="{LEFT}" x2="{RIGHT}" y1="{y(v)}" y2="{y(v)}"/>' for v in levels]
    marks += legend(LANES, 180)
    for rule, (_, c) in zip(RULES, LANES):
        points = [(x(n), y(value(rule, n)), n) for n in ROBOTS]
        marks.append(f'<path class="line l{c}" d="M'
                     + "L".join(f"{a:.1f},{b:.1f}" for a, b, _ in points) + '"/>')
        marks += [f'<circle class="{c} ring" cx="{a:.1f}" cy="{b:.1f}" r="5"><title>{rule}, {n}: '
                  f'{value(rule, n)}</title></circle>' for a, b, n in points]
    svg(name, title, subtitle, "機器人台數（400 格場地）· Robots on 400 cells",
        [f"{v:,}" for v in levels], [(n, n) for n in (0, 30, 60, 90, 120, 150)], x, marks,
        unit="", style=LINE_STYLE)


def main():
    cases = [("load", r, v, m, s) for r in RULES for v in LOADS for m in MODES for s in SEEDS]
    cases += [("size", r, n, m, s) for r in RULES for n in ROBOTS for m in ("release", "stop")
              for s in SEEDS]
    with Pool() as pool:                         # biggest fleets first keeps the cores busy
        order = sorted(cases, key=lambda c: -c[2])
        found = dict(zip(order, pool.imap(run, order, chunksize=4)))
    header = ["rule", "load", "traffic", "seed"]
    stops, medians = [], {}
    for kind, level in (("load", "load"), ("size", "robots")):
        rows = [found[c] for c in cases if c[0] == kind and c[3] != "stop"]
        header[1] = level
        write_csv(f"w9_{kind}_shifts.csv", header + METRICS, rows)
        summary = summarize(rows, METRICS)
        write_csv(f"w9_{kind}_summary.csv", [*header[:3], "metric", "shifts", "p5", "median", "p95",
                                             "max"], summary)
        medians[kind] = {tuple(r[:4]): r[6] for r in summary}
        stops += lock_rows(kind, [found[c] for c in cases if c[0] == kind and c[3] == "stop"])
    write_csv("w9_locks.csv", ["kind", "rule", "level", "shifts", "locked", "median_locked_min",
                               "median_per_hour"], stops)
    locked = {tuple(r[:3]): 100 * r[4] / r[3] for r in stops}

    lane_plot("w9_wait.svg", "越忙，挑配對的優勢越大 · Choosing pairs pays off when busy",
              "任務平均等待，20 台、會塞車，30 班中位數 · Mean job wait, 20 robots with traffic",
              "平均等待（秒）· Mean wait (seconds)", ["50%", "80%", "95%"], " 工作量", LANES, 180,
              lambda row, k: medians["load"][RULES[k], int(row[:-1]) / 100, "release", "mean_wait_s"],
              [(v, v) for v in range(0, 161, 40)], 170)
    curve_plot("w9_size.svg", "超過 60 台，加機器人反而減產 · Past 60 robots, more means less",
               "每小時完成任務，任務不斷、鎖死會解開，中位數 · Jobs per hour, always busy, rings released",
               (3500, 3000, 2500, 2000, 1500, 1000, 500, 0),
               lambda rule, n: medians["size"][rule, n, "release", "per_hour"])
    curve_plot("w9_locks.svg", "沒有解鎖規則，很快就會鎖死 · Without release, deadlock comes fast",
               "4 小時內鎖死的班次（%），任務不斷 · Shifts deadlocked within 4 hours (%), always busy",
               (100, 80, 60, 40, 20, 0), lambda rule, n: locked["size", rule, n])


if __name__ == "__main__":
    main()
