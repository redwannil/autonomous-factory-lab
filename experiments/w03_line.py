"""Regenerate results/w3_* for E11-E12: python3 -m experiments.w03_line."""
from multiprocessing import Pool

from experiments.w01_staffing import LEFT, RIGHT, ROW, SEEDS, STYLE, TOP, summarize, svg, write_csv
from factory.line import DRAWS, STATIONS, exact_per_hour, limit_per_hour, simulate_line

ROBOTS = (4, 8, 12, 16, 24, 36, 48)
PLANS = {
    "base": STATIONS,
    "S2+1": (STATIONS[0], (4, 4), *STATIONS[2:]),
    "S3+1": (*STATIONS[:2], (2, 3), STATIONS[3]),
    "S2-10%": (STATIONS[0], (3.6, 3), *STATIONS[2:]),
}
HEADER = ["plan", "robots", "variation", "seed", "jobs", "per_hour", "mean_lap_min",
          *(f"utilization_pct_s{i}" for i in range(1, 5)),
          *(f"mean_queue_s{i}" for i in range(1, 5))]
METRICS = HEADER[4:]
THIRD = (".c{fill:#00b894}.d{fill:#f2a600}.la{stroke:#257de0}.lb{stroke:#f47230}"
         ".lc{stroke:#00b894}.line{fill:none;stroke-width:2;stroke-linejoin:round}"
         ".limit{fill:none;stroke:#666;stroke-width:1.5;stroke-dasharray:6 4}"
         "@media(prefers-color-scheme:dark){.c{fill:#00a888}.d{fill:#d28e05}"
         ".la{stroke:#338ced}.lb{stroke:#e76624}.lc{stroke:#00a888}.limit{stroke:#9c9c9c}}"
         "</style>")
LINE_STYLE = STYLE.replace("</style>", THIRD)


def shift_row(case):
    plan, robots, variation, seed = case
    s = simulate_line(robots, variation, PLANS[plan], seed=seed)
    return [plan, robots, variation, seed, s.jobs, round(s.jobs / 18, 2),
            round(sum(s.laps) / max(1, len(s.laps)), 2),
            *(round(100 * u, 1) for u in s.utilization), *(round(q, 2) for q in s.queues)]


def cases():
    # Without variation every seed is identical, so one run is enough.
    return [(p, n, v, seed) for p in PLANS for n in ROBOTS for v in DRAWS
            for seed in (SEEDS if v != "none" else SEEDS[:1])]


def legend(entries, gap):
    return [f'<circle class="{c}" cx="{26 + gap * k}" cy="72" r="5"/>'
            f'<text x="{37 + gap * k}" y="76">{name}</text>'
            for k, (name, c) in enumerate(entries)]


def curve_plot(name, median):
    levels = (60, 50, 40, 30, 20, 10, 0)

    def x(n):
        return LEFT + (RIGHT - LEFT) * n / 50

    def y(rate):
        return TOP + 24 + ROW * (60 - rate) / 10

    marks = [f'<line class="grid" x1="{LEFT}" x2="{RIGHT}" y1="{y(v)}" y2="{y(v)}"/>'
             for v in levels]
    marks += legend([("固定 · none", "a"), ("中等 ±50% · medium", "b"),
                     ("高（指數）· high, exponential", "c")], 190)
    marks.append(f'<path class="limit" d="M{x(0)},{y(0)}L{x(12)},{y(45)}L{x(50)},{y(45)}"/>'
                 f'<text x="{x(50)}" y="{y(45) - 8}" text-anchor="end">理論上限 · Limit 45</text>')
    for variation, c in zip(DRAWS, "abc"):
        points = [(x(n), y(median["base", n, variation, "per_hour"])) for n in ROBOTS]
        path = "L".join(f"{px:.1f},{py:.1f}" for px, py in points)
        marks.append(f'<path class="line l{c}" d="M{path}"/>')
        marks += [f'<circle class="{c} ring" cx="{px:.1f}" cy="{py:.1f}" r="5"><title>'
                  f'{n}: {median["base", n, variation, "per_hour"]}</title></circle>'
                  for n, (px, py) in zip(ROBOTS, points)]
    svg(name, "波動越大，越慢碰到瓶頸上限 · Variation delays the plateau",
        "每小時產量，30 班中位數 · Jobs per hour, median of 30 shifts",
        "機器人數 · Robots", levels, [(n, n) for n in range(0, 51, 10)], x, marks,
        unit="", style=LINE_STYLE)


def lane_plot(name, title, subtitle, axis, rows, unit, lanes, gap, value, ticks, high, low=0):
    def x(v):
        return LEFT + (RIGHT - LEFT) * (v - low) / (high - low)

    marks = legend(lanes, gap)
    step = 44 / len(lanes)
    for i, row in enumerate(rows):
        for k, (lane, c) in enumerate(lanes):
            cy, v = TOP + ROW * i + 5 + step * k, value(row, k)
            marks.append(f'<circle class="{c}" cx="{x(v):.1f}" cy="{cy:.1f}" r="4.5">'
                         f'<title>{lane}: {v}</title></circle><text class="v" '
                         f'x="{x(v) + 9:.1f}" y="{cy + 4:.1f}" style="font-size:11px">{v:.1f}</text>')
    svg(name, title, subtitle, axis, rows, ticks, x, marks, unit=unit, style=LINE_STYLE)


def main():
    with Pool() as pool:
        rows = pool.map(shift_row, cases(), chunksize=40)
    summary = summarize(rows, METRICS)
    write_csv("w3_shifts.csv", HEADER, rows)
    write_csv("w3_summary.csv", ["plan", "robots", "variation", "metric", "shifts",
                                 "p5", "median", "p95", "max"], summary)
    write_csv("w3_theory.csv", ["plan", "robots", "limit_per_hour", "exact_exponential_per_hour"],
              [[p, n, round(limit_per_hour(n, s), 2), round(exact_per_hour(n, s), 2)]
               for p, s in PLANS.items() for n in ROBOTS])
    median = {tuple(r[:4]): r[6] for r in summary}
    curve_plot("w3_capacity.svg", median)
    plans = list(PLANS)
    lane_plot("w3_plans.svg", "只有改善瓶頸站才有用 · Only the bottleneck pays back",
              "每小時產量，中等波動，30 班中位數 · Jobs per hour, medium variation, median",
              "每小時產量 · Jobs per hour", (8, 12, 24, 48), " 台",
              [("現狀 · base", "a"), ("S2 加 1 台 · S2+1", "b"), ("S3 加 1 台 · S3+1", "c"),
               ("S2 快 10% · S2 faster", "d")], 165,
              lambda n, k: median[plans[k], n, "medium", "per_hour"],
              [(v, v) for v in range(0, 61, 10)], 64)
    lane_plot("w3_queues.svg", "多出的機器人幾乎都在 S2 排隊 · Extra robots queue at S2",
              "各站平均排隊台數，現狀、中等波動 · Mean robots waiting, base, medium variation",
              "平均排隊台數 · Mean robots waiting", ("S1", "S2", "S3", "S4"), "",
              [("12 台 robots", "a"), ("24 台 robots", "b"), ("48 台 robots", "c")], 130,
              lambda s, k: median["base", (12, 24, 48)[k], "medium", f"mean_queue_{s.lower()}"],
              [(v, v) for v in range(0, 41, 10)], 42)


if __name__ == "__main__":
    main()
