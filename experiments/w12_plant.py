"""Regenerate results/w12_* for E47-E48: python3 -m experiments.w12_plant (about 4 minutes)."""
from math import ceil
from multiprocessing import Pool

from experiments.w01_staffing import LEFT, RIGHT, ROW, TOP, summarize, svg, write_csv
from factory.fleet import TICKS, WARMUP
from experiments.w03_line import LINE_STYLE, lane_plot, legend
from factory.plant import CLEAR, USES, simulate_plant

SEEDS = range(30)
FLEETS = (20, 30, 40, 50, 60, 70, 80, 90, 100)
STEP_FLEETS = (20, 40, 60, 80)
START = (20, 1, 4)                               # robots, staff, chargers
ADD = {"robots": (10, 0, 0), "staff": (0, 1, 0), "chargers": (0, 0, 2), "both": (10, 0, 2)}
HOURS = (TICKS - WARMUP) / 1800
KEY = ["robots", "staff", "chargers", "clear"]
METRICS = ["per_hour", "failures", *(f"{u}_pct" for u in USES), "staff_busy_pct", "lowest_charge_pct"]


def enough(robots):
    """Chargers for W2's cycle: 101 of every 485 minutes on a charger, with some to spare."""
    return ceil(robots / 4)


def run(job):
    (robots, staff, chargers, clear), seed = job
    p = simulate_plant(robots, staff or None, chargers or None, clear, seed)
    ticks = TICKS - WARMUP
    return [robots, staff, chargers, clear, seed, round(p.done / HOURS, 1), p.failures,
            *(round(100 * v / robots / ticks, 2) for v in p.used.values()),
            round(100 * p.staff_busy / staff / ticks, 1) if staff else 0,
            round(100 * p.lowest_charge, 1)]


class Results:
    """Runs each scenario once, however many experiments use it."""

    def __init__(self, pool):
        self.pool, self.rows = pool, {}

    def need(self, cases):
        new = [c for c in dict.fromkeys(cases) if c not in self.rows]
        jobs = [(c, s) for c in sorted(new, key=lambda c: (-c[0], c)) for s in SEEDS]
        done = dict(zip(jobs, self.pool.imap(run, jobs, chunksize=2)))
        self.rows |= {c: [done[c, s] for s in SEEDS] for c in new}

    def per_hour(self, case):
        return [r[5] for r in self.rows[case]]

    def mean(self, case):
        return sum(self.per_hour(case)) / len(SEEDS)

    def gain(self, before, after):
        """Mean same-seed difference and its 95% half-width."""
        d = [b - a for a, b in zip(self.per_hour(before), self.per_hour(after))]
        mean = sum(d) / len(d)
        return mean, 1.96 * (sum((x - mean) ** 2 for x in d) / (len(d) - 1) / len(d)) ** .5


def step_rows(results):
    """E47: add the limits one at a time and compare with multiplying their separate effects."""
    rows = []
    for n in STEP_FLEETS:
        c = enough(n)
        w9, charge = (n, 0, 0, "on_site"), (n, 0, c, "on_site")
        for clear in CLEAR:
            fail, both = (n, 2, 0, clear), (n, 2, c, clear)
            results.need([w9, charge, fail, both])
            base, a, b, joint = map(results.mean, (w9, charge, fail, both))
            rows.append([n, clear, *(round(v, 1) for v in (base, a, b)), round(a * b / base, 1),
                         round(joint, 1), round(100 * (joint * base / (a * b) - 1), 1)])
    return rows


def grow(results, clear):
    """E48: from a small site, always add the largest clear gain, until there is none."""
    now, rows = START, []
    while True:
        options = {name: tuple(a + b for a, b in zip(now, add)) for name, add in ADD.items()}
        results.need([(*now, clear), *((*o, clear) for o in options.values())])
        gains = {name: results.gain((*now, clear), (*o, clear)) for name, o in options.items()}
        clear_gains = [name for name, (gain, margin) in gains.items() if gain > margin]
        best = max(clear_gains, key=lambda name: gains[name][0], default="stop")
        rows.append([clear, len(rows), *now, round(results.mean((*now, clear)), 1),
                     *(round(v, 1) for name in ADD for v in gains.get(name, (0, 0))),
                     best])
        if best == "stop":
            return rows
        now = options[best]


def curve_plot(name, title, subtitle, lanes, value, fleets=FLEETS, high=3500, gap=205):
    levels = range(high, -1, -500)

    def x(n):
        return LEFT + (RIGHT - LEFT) * n / (max(fleets) + 5)

    def y(v):
        return TOP + 24 + ROW * (levels[0] - v) / 500

    marks = [f'<line class="grid" x1="{LEFT}" x2="{RIGHT}" y1="{y(v)}" y2="{y(v)}"/>' for v in levels]
    marks += legend(lanes, gap)
    for k, (_, c) in enumerate(lanes):
        points = [(x(n), y(value(n, k)), n) for n in fleets]
        marks.append(f'<path class="line l{c}" d="M'
                     + "L".join(f"{a:.1f},{b:.1f}" for a, b, _ in points) + '"/>')
        marks += [f'<circle class="{c} ring" cx="{a:.1f}" cy="{b:.1f}" r="5"><title>{n}: '
                  f'{value(n, k):.0f}</title></circle>' for a, b, n in points]
    svg(name, title, subtitle, "機器人台數 · Robots", [f"{v:,}" for v in levels],
        [(n, n) for n in range(0, max(fleets) + 1, 20)], x, marks, unit="", style=LINE_STYLE)


def main():
    with Pool() as pool:
        results = Results(pool)
        results.need([(n, staff, enough(n), clear) for n in FLEETS for staff in (1, 2) for clear in CLEAR]
                     + [(n, 0, enough(n), "on_site") for n in FLEETS])
        steps = step_rows(results)
        paths = [row for clear in CLEAR for row in grow(results, clear)]
    write_csv("w12_steps.csv", ["robots", "clear", "w9_per_hour", "charging_only", "failures_only",
                                "multiplied", "together", "together_vs_multiplied_pct"], steps)
    write_csv("w12_growth.csv", ["clear", "step", *KEY[:3], "per_hour",
                                 *(f"{name}_{v}" for name in ADD for v in ("gain", "margin")), "next"],
              paths)
    cases = sorted(results.rows)
    rows = [r for c in cases for r in results.rows[c]]
    write_csv("w12_shifts.csv", [*KEY, "seed", *METRICS], rows)
    packed = [[tuple(r[:4]), "", "", *r[4:]] for r in rows]
    write_csv("w12_summary.csv", [*KEY, "metric", "shifts", "p5", "median", "p95", "max"],
              [[*key, *rest] for key, _, _, *rest in summarize(packed, METRICS)])

    curve_plot("w12_fleet.svg", "故障擋路，讓加機器人的效益變小 · Blocked roads shrink the gain",
               "每小時完成任務，2 名維運、充電樁足夠，平均 · Mean jobs per hour, 2 staff, enough chargers",
               [("沒有故障 no failures", "a"), ("先移開 move first", "b"), ("原地修理 on site", "c")],
               lambda n, k: results.mean((n, *((0, enough(n), "on_site"), (2, enough(n), "move_first"),
                                               (2, enough(n), "on_site"))[k])))
    median = {(tuple(c), m): sorted(r[5 + i] for r in results.rows[c])[len(SEEDS) // 2]
              for c in cases for i, m in enumerate(METRICS)}
    lane_plot("w12_time.svg", "真正吃掉時間的是塞車，不是維修 · Traffic, not repair, eats the time",
              "機器人時間占比，原地修理、2 名維運 · Share of robot time, on site, 2 staff",
              "占比 · Share", list(FLEETS[::2]), " 台",
              [("被堵 blocked", "a"), ("充電 charging", "b"), ("故障與維修 failed", "c")], 180,
              lambda n, k: (lambda g: g("blocked_pct") if k == 0 else g("charging_pct") if k == 1
                            else g("waiting_for_staff_pct") + g("in_repair_pct"))(
                  lambda m: median[(n, 2, enough(n), "on_site"), m]),
              [(v, f"{v}%") for v in range(0, 61, 10)], 62)


if __name__ == "__main__":
    main()
