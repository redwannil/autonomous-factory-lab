"""Regenerate results/w2_* for E07-E08: python3 -m experiments.w02_charging."""
from factory.charging import STRATEGIES, simulate_charging
from experiments.w01_staffing import LEFT, RIGHT, ROW, SEEDS, STYLE, TOP, summarize, svg, write_csv
from factory.reliability import percentile

CHARGERS = (180, 210, 240)
STARTS = ("full", "random")
HEADER = ["strategy", "chargers", "start", "seed", "visits", "mean_wait_min",
          "p95_visit_wait_min", "longest_queue", "waiting_at_close",
          "work_robot_min", "closing_charge_pct"]
METRICS = HEADER[4:]
THIRD = ".c{fill:#00b894}@media(prefers-color-scheme:dark){.c{fill:#00a888}}</style>"
COLORS = {"A": "a", "B": "b", "C": "c"}
NAMES = {"A": "A 低電量充滿 · full", "B": "B 低電量短充 · to 60%", "C": "C 錯峰充滿 · staggered"}


def shift_row(case):
    strategy, chargers, start, seed = case
    s = simulate_charging(strategy, chargers, seed=seed, random_start=start == "random")
    return [strategy, chargers, start, seed, len(s.waits),
            round(sum(s.waits) / max(1, len(s.waits)), 2),
            round(percentile(s.waits, 95), 2), s.longest_queue, s.waiting,
            round(s.work), round(100 * s.closing_charge, 2)]


def dot_plot(name, title, subtitle, axis, summary, metric, start, ticks, low, high,
             label="{:.3g}".format):
    """Median per strategy, one lane each, so equal values never hide each other."""
    def x(v):
        return LEFT + (RIGHT - LEFT) * (v - low) / (high - low)

    marks = []
    for k, s in enumerate(STRATEGIES):
        cx = 26 + 225 * k
        marks.append(f'<circle class="{COLORS[s]}" cx="{cx}" cy="72" r="5"/>'
                     f'<text x="{cx + 11}" y="76">{NAMES[s]}</text>')
        for i, chargers in enumerate(CHARGERS):
            y = TOP + ROW * i + 9 + 16 * k
            p5, median, p95 = next(r[5:8] for r in summary
                                   if r[:4] == [s, chargers, start, metric])
            marks.append(f'<line class="link" x1="{x(p5):.1f}" x2="{x(p95):.1f}" y1="{y}" '
                         f'y2="{y}"/><circle class="{COLORS[s]}" cx="{x(median):.1f}" '
                         f'cy="{y}" r="5"><title>{s}, {chargers}: {median}</title></circle>'
                         f'<text class="v" x="{x(p95) + 10:.1f}" y="{y + 5}">{label(median)}</text>')
    svg(name, title, subtitle, axis, CHARGERS, ticks, x, marks, unit=" 座",
        style=STYLE.replace("</style>", THIRD))


def main():
    rows = [shift_row((s, c, start, seed)) for start in STARTS for s in STRATEGIES
            for c in CHARGERS for seed in SEEDS]
    summary = summarize(rows, METRICS)
    write_csv("w2_shifts.csv", HEADER, rows)
    write_csv("w2_summary.csv", ["strategy", "chargers", "start", "metric", "shifts",
                                 "p5", "median", "p95", "max"], summary)
    minutes = [(v, v) for v in range(0, 161, 40)]
    note = "每點為 30 班中位數，線為 P5–P95 · Median of 30 shifts, line = P5–P95"
    wait = "每班平均等候（分鐘）· Mean wait per visit (min)"
    dot_plot("w2_wait_full.svg", "同時滿電開班：錯峰最有效 · All start full: staggering wins",
             note, wait, summary, "mean_wait_min", "full", minutes, 0, 165)
    dot_plot("w2_wait_random.svg", "電量本來就分散：錯峰失去優勢 · Mixed start: staggering loses its edge",
             note, wait, summary, "mean_wait_min", "random", minutes, 0, 165)
    dot_plot("w2_work_full.svg", "同時滿電開班的總工作量 · Work done, all start full", note,
             "總工作量（千機器人分鐘，軸不從零開始）· Work (thousand robot-min, axis not from zero)",
             summary, "work_robot_min", "full",
             [(v * 1000, f"{v}K") for v in range(750, 1001, 50)], 750e3, 1010e3,
             lambda v: f"{v / 1000:.0f}K")


if __name__ == "__main__":
    main()
