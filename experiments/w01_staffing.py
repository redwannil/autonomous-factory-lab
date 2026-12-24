"""Regenerate results/ for E02-E04: python3 -m experiments.w01_staffing (standard library only)."""
import csv
from math import log10
from multiprocessing import Pool
from pathlib import Path

from factory.reliability import percentile, simulate_shift

OUT = Path(__file__).parent.parent / "results"
SEEDS = range(30)
STAFF = (8, 10, 12)
RECOVERY_STAFF = (1, 2, 3, 8, 10, 12)
# (staff, recovery %, recovery minutes). Human-only shifts have no recovery time.
E04 = ([(s, 0, 0) for s in RECOVERY_STAFF] + [(s, 90, 2) for s in RECOVERY_STAFF]
       + [(2, 90, m) for m in (1, 5, 10)])
HEADER = ["staff", "recovery_pct", "recovery_min", "seed", "successes", "failures",
          "interventions", "mean_wait_min", "p95_incident_wait_min",
          "waiting_at_close", "in_repair_at_close", "recovering_at_close"]
METRICS = HEADER[4:]


def shift_row(case):
    staff, recovery, minutes, seed = case
    s = simulate_shift(staff=staff, seed=seed, recovery=recovery / 100,
                       recovery_minutes=minutes)
    return [staff, recovery, minutes, seed, s.successes, s.failures, len(s.waits),
            round(s.mean_wait, 2), percentile(s.waits, 95),
            s.waiting, s.in_repair, s.recovering]


def summarize(rows, metrics=METRICS):
    """Across-shift median (mean of middle two) and nearest-rank P5/P95."""
    groups = {}
    for row in rows:
        groups.setdefault(tuple(row[:3]), []).append(row[4:])
    out = []
    for key, shifts in groups.items():
        for name, values in zip(metrics, zip(*shifts)):
            v = sorted(values)
            median = (v[(len(v) - 1) // 2] + v[len(v) // 2]) / 2
            out.append([*key, name, len(v), percentile(v, 5), round(median, 3),
                        percentile(v, 95), v[-1]])
    return out


def write_csv(name, header, rows):
    OUT.mkdir(exist_ok=True)
    with open(OUT / name, "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([header, *rows])


# --- Plots: hand-written SVG, so no plotting dependency is needed. ---
WIDTH, LEFT, RIGHT, TOP, ROW = 760, 90, 720, 100, 56
STYLE = """<style>
text{font-family:system-ui,'Noto Sans TC','PingFang TC','Microsoft JhengHei',sans-serif;font-size:13px;fill:#666}
.bg{fill:#fff}.t{font-size:17px;font-weight:600;fill:#191919}.v{fill:#191919}
.grid{stroke:#e5e5e5}.med{stroke:#191919;stroke-width:2}.link{stroke:#c4c4c4;stroke-width:2}
.a{fill:#257de0}.b{fill:#f47230}.ring{stroke:#fff;stroke-width:2}
@media(prefers-color-scheme:dark){text{fill:#9c9c9c}.bg{fill:#191919}.t,.v{fill:#efefef}
.grid{stroke:#333}.med{stroke:#efefef}.link{stroke:#555}.a{fill:#338ced}.b{fill:#e76624}.ring{stroke:#191919}}
</style>"""


def svg(name, title, subtitle, axis, rows, ticks, x, marks, unit=" 人 staff", style=STYLE):
    bottom = TOP + ROW * len(rows)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {bottom + 56}" '
           f'role="img" aria-label="{title}">', style,
           '<rect class="bg" width="100%" height="100%"/>',
           f'<text class="t" x="20" y="30">{title}</text>',
           f'<text x="20" y="52">{subtitle}</text>']
    for value, label in ticks:
        out.append(f'<line class="grid" x1="{x(value):.1f}" x2="{x(value):.1f}" '
                   f'y1="{TOP - 10}" y2="{bottom}"/><text x="{x(value):.1f}" '
                   f'y="{bottom + 18}" text-anchor="middle">{label}</text>')
    for i, row in enumerate(rows):
        out.append(f'<text class="v" x="{LEFT - 16}" y="{TOP + ROW * i + 29}" '
                   f'text-anchor="end">{row}{unit}</text>')
    out += marks
    out.append(f'<text x="{(LEFT + RIGHT) / 2}" y="{bottom + 42}" '
               f'text-anchor="middle">{axis}</text></svg>')
    (OUT / name).write_text("\n".join(out) + "\n", encoding="utf-8")


def strip_plot(name, title, axis, rows, column, ticks, x):
    """One dot per shift, with the median as a labelled vertical tick."""
    marks = []
    for i, staff in enumerate(STAFF):
        mid = TOP + ROW * i + 25
        shifts = [r for r in rows if r[0] == staff]
        for r in shifts:
            # Seed-based vertical offset only separates overlapping dots.
            y = mid + (r[3] * 7 % 15 - 7)
            marks.append(f'<circle class="a" fill-opacity=".6" cx="{x(r[column]):.1f}" '
                         f'cy="{y}" r="4"><title>seed {r[3]}: {r[column]}</title></circle>')
        v = sorted(r[column] for r in shifts)
        median = (v[14] + v[15]) / 2
        marks.append(f'<line class="med" x1="{x(median):.1f}" x2="{x(median):.1f}" '
                     f'y1="{mid - 14}" y2="{mid + 14}"/><text class="v" x="{x(median):.1f}" '
                     f'y="{mid - 18}" text-anchor="middle">{median:.4g}</text>')
    svg(name, title, "每點一班（種子 0–29），直線為中位數 · One dot per shift, line = median",
        axis, STAFF, ticks, x, marks)


def recovery_plot(name, rows):
    def x(v):
        return LEFT + (RIGHT - LEFT) * v / 1.2e6

    medians = {(r[0], r[1], r[2]): r[6] for r in summarize(rows) if r[3] == "successes"}
    marks = [f'<circle class="{c}" cx="{cx}" cy="72" r="5"/><text x="{cx + 11}" y="76">{t}</text>'
             for c, cx, t in (("a", 26, "0% 自動復原 · human only"),
                              ("b", 230, "90% 自動復原，每次 2 分鐘 · 90% autonomous, 2 min"))]
    for i, staff in enumerate(RECOVERY_STAFF):
        y = TOP + ROW * i + 25
        a, b = medians[staff, 0, 0], medians[staff, 90, 2]
        marks.append(f'<line class="link" x1="{x(a):.1f}" x2="{x(b):.1f}" y1="{y}" y2="{y}"/>')
        for c, v in (("a", a), ("b", b)):
            marks.append(f'<circle class="{c} ring" cx="{x(v):.1f}" cy="{y}" r="6">'
                         f'<title>{staff} staff: {v:,.0f}</title></circle>')
    svg(name, "自動復原讓 2 人班次接近滿載產出 · Two staff suffice with 90% recovery",
        "每班成功次數中位數，30 班 · Median successes per shift, 30 shifts",
        "成功次數 · Successes per shift", RECOVERY_STAFF,
        [(v * 1000, f"{v}K" if v else "0") for v in range(0, 1201, 200)], x, marks)


def main():
    cases = [(*c, seed) for c in E04 for seed in SEEDS]
    with Pool() as pool:
        rows = pool.map(shift_row, cases, chunksize=5)
    human = [r for r in rows if r[1] == 0 and r[0] in STAFF]
    write_csv("shifts.csv", HEADER, rows)
    write_csv("summary.csv", ["staff", "recovery_pct", "recovery_min", "metric",
                              "shifts", "p5", "median", "p95", "max"], summarize(rows))
    span = RIGHT - LEFT
    strip_plot("e02_mean_wait.svg", "少兩人，等候差一個數量級 · Mean wait by staffing",
               "每班平均等候（分鐘，對數軸）· Mean wait per shift (min, log scale)",
               human, HEADER.index("mean_wait_min"),
               [(v, v) for v in (.1, 1, 10, 100)],
               lambda v: LEFT + span * (log10(v) + 1) / 3.3)
    strip_plot("e03_backlog.svg", "收班時還在排隊的機器人 · Robots still queued at closing",
               "收班時等候中的台數（不含維修中）· Robots waiting at closing, excluding in repair",
               human, HEADER.index("waiting_at_close"),
               [(v, v) for v in range(0, 201, 50)], lambda v: LEFT + span * v / 200)
    recovery_plot("e04_recovery.svg", rows)


if __name__ == "__main__":
    main()
