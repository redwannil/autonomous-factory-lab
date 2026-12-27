"""E70: is our planner code right, and does output still peak with better ways of moving?

Run: python3 -m experiments.w20_planners          (about 15 minutes on 4 cores)

Fixed before the published seeds were run; layout and rules were tried on seeds 1000 and up.
Check: 100 runs of our PIBT code on a public map against published values.
Claim A, for each floor and way of moving: "falls" if at the largest fleet output is clearly lower
than at the best size, "still rising" if the largest fleet is the best, else "level".
"""
from multiprocessing import Pool
from statistics import mean

from experiments.w01_staffing import write_csv
from experiments.w12_plant import curve_plot
from experiments.w13_robustness import paired
from factory.benchmark import PUBLISHED, throughput
from factory.fleet import TICKS, WARMUP, roads
from factory.incident import FLOORS, HOUR, simulate_incident

SEEDS = range(10)
RUNS = range(100)
FLEETS = {"one-way, stops on the road": (20, 40, 60, 80, 100, 120, 150, 190),
          "two-way, stops on the road": (13, 26, 38, 51, 64, 80, 100, 127),
          "two-way, stops beside the road": (20, 30, 60, 90, 120, 150, 180)}
MOVES = {"PIBT": "pibt", "windowed A*": "windowed", "no following, fixed routes": "fixed"}


def public(job):
    return throughput(*job)


def run(job):
    floor, move, robots, seed = job
    x = simulate_incident(robots, staff=0, floor=FLOORS[floor], plan=MOVES[move], seed=seed)
    return x.done / ((TICKS - WARMUP) / HOUR)


def main():
    jobs = [(f, m, n, s) for f, sizes in FLEETS.items() for m in MOVES for n in sizes for s in SEEDS]
    with Pool() as pool:
        goals = pool.map(public, [(n, s) for n in PUBLISHED for s in RUNS], 4)
        rates = dict(zip(jobs, pool.map(run, jobs, 1)))
    table = []
    for i, (n, theirs) in enumerate(PUBLISHED.items()):
        ours = goals[i * len(RUNS):(i + 1) * len(RUNS)]
        m, margin = paired([0] * len(RUNS), ours)
        table.append([n, len(RUNS), round(m, 2), round(margin, 2), theirs, round(100 * (m / theirs - 1))])
    write_csv("w20_benchmark.csv", ["robots", "runs", "ours", "margin", "published_about",
                                    "difference_pct"], table)
    sizes, shapes = [], []
    for floor, fleets in FLEETS.items():
        cells = len(roads(FLOORS[floor]))
        for move in MOVES:
            rate = {n: [rates[floor, move, n, s] for s in SEEDS] for n in fleets}
            sizes += [[floor, move, n, round(100 * n / cells, 1), round(mean(rate[n]), 1)] for n in fleets]
            best, last = max(fleets, key=lambda n: mean(rate[n])), fleets[-1]
            drop, margin = paired(rate[best], rate[last])
            shape = "still rising" if best == last else "falls" if drop + margin < 0 else "level"
            shapes.append([floor, move, best, round(100 * best / cells, 1), last,
                           round(100 * last / cells, 1), round(mean(rate[best]), 1), round(drop, 1),
                           round(margin, 1), shape])
    write_csv("w20_sizes.csv", ["floor", "moving", "robots", "per_100_cells", "jobs_per_hour"], sizes)
    write_csv("w20_shapes.csv", ["floor", "moving", "best_size", "per_100_cells", "largest_tried",
                                 "largest_per_100", "best_jobs_per_hour", "largest_minus_best",
                                 "margin", "shape"], shapes)
    floor = "two-way, stops beside the road"
    at = {(r[1], r[2]): r[4] for r in sizes if r[0] == floor}
    names = {"PIBT": "PIBT", "windowed A*": "視窗規劃 windowed A*",
             "no following, fixed routes": "不可緊跟 no following"}
    curve_plot("w20_sizes.svg", "可緊跟時沒看到高峰 · No peak when robots may follow",
               "每小時完成任務，雙向道、停在路邊、沒有故障 · Mean jobs per hour, no failures",
               list(zip(names.values(), "abc")), lambda n, k: at[list(names)[k], n],
               FLEETS[floor][1:], 7000)


if __name__ == "__main__":
    main()
