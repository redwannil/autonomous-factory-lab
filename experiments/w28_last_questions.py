"""E83-E84: why the tie of W14 is special, and what is left of the PIBT gap.

Run: python3 -m experiments.w28_last_questions     (about 15 minutes on 4 cores)

The claims were written after trials on seeds 1000-1019 and 5000-5299 and before the published seeds
were run. Two earlier guesses failed in those trials: the load of the single person, and the number of
parallel roads.
A  E83, W14 and W19: robots avoid queues. On W14's floor, where every cell is a crossing, one person
   moving first and two repairing on site tie: the 95% interval lies within 3%. With storage between
   the one-way roads, one moving first is clearly better, on all 3 floors.
B  E84, W20 and W27: by the rules of the paper's published program, our mean at 400 robots differs from
   the paper's by no more than both margins together (root of the sum of squares).
"""
from math import ceil
from multiprocessing import Pool
from statistics import mean

from experiments.w01_staffing import write_csv
from experiments.w13_robustness import paired
from factory.benchmark import FIGURE, as_published, throughput
from factory.fleet import SIZE, TICKS, WARMUP, roads
from factory.incident import HOUR
from factory.plant import simulate_plant
from factory.twoway import TWO_WAY

HOURS = (TICKS - WARMUP) / HOUR
SHIFTS, MAPS = range(4900, 5000), range(6000, 6300)
# About one robot per 5 road cells, as W14's largest fleet
FLOORS = {"every cell a crossing (W14)": (SIZE, 80), "one-way roads 2 cells apart": ("one_way_10", 56),
          "one-way roads 4 cells apart": ("one_way_6", 43), "one-way roads 6 cells apart": ("one_way_4", 27),
          "two-way roads (W19)": (TWO_WAY, 51)}
WAYS = {"no failures": (1, "on_site", 0.), "2 on site": (2, "on_site", .001),
        "1 first": (1, "move_first", .001)}


def shift(job):
    floor, way, seed = job
    (size, robots), (staff, clear, failure) = FLOORS[floor], WAYS[way]
    x = simulate_plant(robots, staff, ceil(robots / 4), clear, seed, route="queues", size=size,
                       failure=failure)
    return x.done / HOURS


def ours(job):
    return throughput(*job)


def theirs(job):
    return as_published(*job)


def main(write=write_csv, shifts=SHIFTS, maps=MAPS):
    with Pool() as pool:
        cases = [(f, w) for f in FLOORS for w in WAYS]
        flat = pool.map(shift, [(*c, s) for c in cases for s in shifts], 1)
        goals = [(n, s) for n in FIGURE for s in maps]
        plain, counted = pool.map(ours, goals, 2), pool.map(theirs, goals, 2)
    size = len(shifts)
    rate = {c: flat[i * size:(i + 1) * size] for i, c in enumerate(cases)}
    gain, rows = {}, []
    for floor, (name, robots) in FLOORS.items():
        free, two, one = (rate[floor, w] for w in WAYS)
        gain[floor] = [100 * v / mean(two) for v in paired(two, one)]
        cells = roads(name)
        rows.append([floor, len(cells), round(100 * sum(len(c) == 1 for c in cells) / len(cells)), robots,
                     round(mean(free)), *(round(100 * (1 - mean(x) / mean(free)), 1) for x in (two, one)),
                     *(round(v, 1) for v in gain[floor])])
    write("w28_floors.csv", ["floor", "road_cells", "single_way_out_pct", "robots", "no_failures_per_hour",
                             "two_on_site_lost_pct", "one_first_lost_pct", "one_first_gain_pct", "margin"], rows)
    rows, size, zero = [], len(maps), [0] * len(maps)
    for i, (n, (paper, band)) in enumerate(FIGURE.items()):
        part = slice(i * size, (i + 1) * size)
        a, b, c = (paired(zero, x) for x in (plain[part], *zip(*counted[part])))
        both = (b[1] ** 2 + band ** 2) ** .5
        rows.append([n, *(round(v, 2) for v in (*a, *c, *b, paper, band, b[0] - paper, both)),
                     "yes" if abs(b[0] - paper) <= both else "no"])
    write("w28_benchmark.csv", ["robots", "ours", "margin", "their_rules_without_repeats", "margin_2",
                                "their_rules", "margin_3", "paper", "paper_margin", "difference",
                                "both_margins", "within"], rows)
    tie, *others = list(FLOORS)[:4]
    x, m = gain[tie]
    write("w28_claims.csv", ["claim", "result", "detail"], [
        ["A", "yes" if abs(x) + m < 3 and all(gain[f][0] > gain[f][1] for f in others) else "no",
         "; ".join(f"{gain[f][0]:+.1f} +-{gain[f][1]:.1f}%" for f in (tie, *others))],
        ["B", rows[-1][-1], f"{rows[-1][9]:+.2f} against {rows[-1][10]:.2f}"]])


if __name__ == "__main__":
    main()
