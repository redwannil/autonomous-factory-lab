"""Regenerate results/w14_* for E55-E56: python3 -m experiments.w14_detour (about 13 minutes).

Does "one person clearing the road first beats two repairing on site" (C1) survive when robots
can go round? Rules fixed in the approved draft, before these seeds were run: C1 "holds" if it is
clear (outside the 95% interval of paired differences) for every route and fleet size, is
"conditional" if only some are clear, and "overturned" if any is clearly the other way. Pairs
that are unclear with 30 seeds are run with 100.

The weight of a queue on route "queues" was chosen on seeds 1000-1009, never used elsewhere, for
the largest output of two people on site: the strictest choice for C1.
"""
from math import ceil
from multiprocessing import Pool

from experiments.w01_staffing import write_csv
from experiments.w03_line import lane_plot
from experiments.w13_robustness import paired, verdict
from factory.detour import ROUTES
from factory.fleet import TICKS, WARMUP
from factory.plant import CAUSES, CLEAR, QUEUE, simulate_plant

SEEDS, MORE_SEEDS, TUNING_SEEDS = range(30), range(100), range(1000, 1010)
SIZES = (40, 60, 80)
WEIGHTS = (1, 2, 5, 10, 20)
HOURS = (TICKS - WARMUP) / 1800
KEY = ["robots", "staff", "clear", "route"]
HEADER = [*KEY, "seed", "per_hour", *(f"{c}_pct" for c in CAUSES)]
ONE, TWO = (1, "move_first"), (2, "on_site")


def run(job):
    robots, staff, clear, route, weight, seed = job
    causes = {}
    p = simulate_plant(robots, staff or None, ceil(robots / 4), clear, seed, route=route,
                       queue=weight, causes=causes)
    share = 100 / robots / (TICKS - WARMUP)
    return [robots, staff, clear, route, seed, round(p.done / HOURS, 1),
            *(round(share * causes.get(c, 0), 3) for c in CAUSES)]


def mean(values):
    return sum(values) / len(values)


def main():
    with Pool() as pool:
        def rows_for(cases, seeds, weights=(QUEUE,)):
            jobs = [(*c, w, s) for c in cases for w in weights for s in seeds]
            return list(zip(jobs, pool.imap(run, jobs, chunksize=1)))

        tuning = {}
        for job, row in rows_for([(n, *TWO, "queues") for n in SIZES], TUNING_SEEDS, WEIGHTS):
            tuning.setdefault((job[4], job[0]), []).append(row[5])
        table = [[w, *(round(mean(tuning[w, n]), 1) for n in SIZES),
                  round(sum(mean(tuning[w, n]) for n in SIZES), 1)] for w in WEIGHTS]
        write_csv("w14_tuning.csv", ["queue_weight", *(f"robots_{n}" for n in SIZES), "total"], table)
        assert max(table, key=lambda r: r[-1])[0] == QUEUE

        crews = [(0, "on_site"), *((s, c) for s in (1, 2) for c in CLEAR)]
        cases = [(n, s, c, r) for n in SIZES for s, c in crews for r in ROUTES]
        rows = [row for _, row in rows_for(cases, SEEDS)]
        shifts = {}
        for r in rows:
            shifts.setdefault(tuple(r[:4]), []).append(r)

        def compare(n, route, first, second):
            return paired(*([r[5] for r in shifts[n, *crew, route]] for crew in (second, first)))

        unclear = [(n, *crew, route) for n in SIZES for route in ROUTES
                   if verdict(*compare(n, route, ONE, TWO)) == "unclear" for crew in (ONE, TWO)]
        for _, row in rows_for(unclear, MORE_SEEDS[len(SEEDS):]):
            shifts[tuple(row[:4])].append(row)
            rows.append(row)
    write_csv("w14_shifts.csv", HEADER, sorted(rows, key=lambda r: (*r[:3], ROUTES.index(r[3]), r[4])))

    pairs = {"one_clearing_vs_two_on_site": (ONE, TWO),
             "clearing_vs_on_site_1_person": ((1, "move_first"), (1, "on_site")),
             "clearing_vs_on_site_2_people": ((2, "move_first"), (2, "on_site"))}
    out = []
    for name, (a, b) in pairs.items():
        for n in SIZES:
            for route in ROUTES:
                count = min(len(shifts[n, *c, route]) for c in (a, b))
                x, y = ([r[5] for r in shifts[n, *c, route][:count]] for c in (a, b))
                gain = paired(y, x)
                out.append([name, n, route, count, round(mean(x), 1), round(mean(y), 1),
                            *(round(v, 1) for v in gain), verdict(*gain)])
    write_csv("w14_verdicts.csv", ["comparison", "robots", "route", "shifts", "first", "second",
                                   "gain", "margin", "first_better"], out)

    summary = []
    for case in cases:
        # Same 30 seeds everywhere, so rows can be compared with each other.
        columns = [mean(c) for c in zip(*(r[5:] for r in shifts[case][:len(SEEDS)]))]
        free = mean([r[5] for r in shifts[case[0], 0, "on_site", case[3]]])
        summary.append([*case, round(columns[0], 1), round(free - columns[0], 1),
                        *(round(v, 2) for v in columns[1:])])
    write_csv("w14_summary.csv", [*KEY, "per_hour", "lost_to_failures",
                                  *(f"{c}_pct" for c in CAUSES)], summary)
    label = {"fixed": "不繞路", "around": "繞故障", "queues": "避塞車"}
    c1 = {f"{r[1]} 台{label[r[2]]}": r[4:6] for r in out[:len(SIZES) * len(ROUTES)]}
    lane_plot("w14_clearing.svg", "會繞路時，先清路還贏嗎？ · Does clearing first win with detours?",
              "每小時完成任務，平均 · Mean jobs per hour", "每小時完成 · Jobs per hour",
              list(c1), "", [("1 人先移開 1, move first", "a"), ("2 人原地 2, on site", "b")], 230,
              lambda name, k: c1[name][k], [(v, f"{v:,}") for v in range(0, 3501, 500)], 3500)


if __name__ == "__main__":
    main()
