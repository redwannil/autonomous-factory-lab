"""Regenerate results/w20_* for E70-E72: python3 -m experiments.w20_planners (about @MIN@ minutes).

Do the floor findings survive established multi-robot path planners? factory/planners.py has two:
PIBT and windowed cooperative A* (WHCA*). Both let a robot follow directly into a cell that another
is leaving, which W9 to W19 did not allow. So our own routes are also run with following, to
separate what the rule gives from what the planner gives.

Two floors (one-way, two-way), W14's and W19's two larger fleets, W1's failure rate and one ten
times lower, as published figures suggest. Rules, written before the published seeds 0-29 were
run (trials on seeds 1000 and up only):

B  With the same staff, moving first beats repairing on site: both planners, 4 fleets, 1 or 2
   people, 16 comparisons. "holds" if all are clear, "no" if any is clearly the other way,
   otherwise "unclear".
C  One person moving first against two on site, for each planner and fleet: "better" or "worse" if
   the whole 95% interval lies beyond 3% of the output of two on site, "tie" if it lies within,
   otherwise "unclear".
D  Failures cost at least 5 times the share of output that they cost in robot time, two staff on
   site: both planners, 4 fleets. "holds" if all do.
A  Output peaks and then falls: the best fleet clearly beats the largest tried (260 robots on 400
   cells, 160 on 256), on each floor for each planner, without failures.

The planning window was chosen on seeds 1000-1009: the shortest whose total output on both floors
is within 1% of the best, since long windows cost much computing time. All tried are published.
"""
from math import ceil
from multiprocessing import Pool

from experiments.w01_staffing import write_csv
from experiments.w03_line import lane_plot
from experiments.w13_robustness import paired, verdict
from factory.fleet import TICKS, WARMUP
from factory.plant import FAILURE, simulate_plant
from factory.planners import PLANNERS, WINDOW
from factory.twoway import TWO_WAY

SEEDS, FEWER_SEEDS, TUNING_SEEDS = range(30), range(10), range(1000, 1010)
FLOORS = {"one-way": 20, "two-way": TWO_WAY}
FLEETS = [("one-way", 60), ("one-way", 80), ("two-way", 38), ("two-way", 51)]
SIZES = {"one-way": (60, 100, 140, 200, 260), "two-way": (40, 60, 90, 120, 160)}
WINDOWS = (8, 16, 32)
MODES = {"queues, no following": {"route": "queues"}, "fixed": {"route": "fixed", "follow": True},
         "queues": {"route": "queues", "follow": True}, "pibt": {"planner": "pibt"},
         "windowed": {"planner": "windowed"}}
CREWS = [(1, "on_site"), (1, "move_first"), (2, "on_site"), (2, "move_first")]
RARE = FAILURE / 10
HOURS = (TICKS - WARMUP) / 1800
TIE = 3


def run(job):
    floor, robots, staff, clear, rate, mode, seed, window = job
    planning = {}
    p = simulate_plant(robots, staff or None, ceil(robots / 4), clear, seed, failure=rate, window=window,
                       size=FLOORS[floor], causes=planning, **MODES[mode])
    share = 100 / robots / (TICKS - WARMUP)
    down = p.used["waiting_for_staff"] + p.used["in_repair"]
    lost = 100 * planning["no_path"] / planning["plans"] if mode == "windowed" else ""
    return [round(p.done / HOURS, 1), round(share * p.used["blocked"], 2), round(share * down, 3),
            round(lost, 2) if lost != "" else ""]


def mean(values):
    return sum(values) / len(values)


def main():
    tuning = [(floor, n, *crew, FAILURE, "windowed", seed, w) for w in WINDOWS
              for floor, n in (FLEETS[1], FLEETS[3]) for crew in (CREWS[1], CREWS[2]) for seed in TUNING_SEEDS]
    cases = [(*fleet, *crew, FAILURE, mode) for fleet in FLEETS for mode in MODES
             for crew in ((0, "on_site"), *CREWS)]
    cases += [(*fleet, *crew, RARE, mode) for fleet in FLEETS for mode in MODES for crew in CREWS[1:3]]
    sizes = [(floor, n, 0, "on_site", FAILURE, mode) for floor in FLOORS for n in SIZES[floor]
             for mode in ("queues, no following", "fixed", "queues", *PLANNERS)]
    jobs = dict.fromkeys(tuning + [(*c, s, WINDOW) for c in cases for s in SEEDS]
                         + [(*c, s, WINDOW) for c in sizes for s in FEWER_SEEDS])
    order = sorted(jobs, key=lambda j: (j[5] != "windowed", -j[1], str(j)))     # long ones first
    with Pool() as pool:
        got = dict(zip(order, pool.imap(run, order, chunksize=2)))

    total = {w: [mean([got[j][0] for j in tuning if j[7] == w and j[0] == floor]) for floor in FLOORS]
             for w in WINDOWS}
    write_csv("w20_windows.csv", ["window", "one_way", "two_way", "total"],
              [[w, *(round(v, 1) for v in total[w]), round(sum(total[w]), 1)] for w in WINDOWS])
    best = max(sum(v) for v in total.values())
    assert min(w for w in WINDOWS if sum(total[w]) >= .99 * best) == WINDOW
    key = ["floor", "robots", "staff", "clear", "failure_rate", "mode"]
    write_csv("w20_shifts.csv", [*key, "seed", "per_hour", "blocked_pct", "down_pct", "no_path_pct"],
              [[*j[:7], *got[j]] for j in jobs if j[7] == WINDOW and j[6] < 1000])

    def output(case, seeds=SEEDS, k=0):
        return [got[(*case, s, WINDOW)][k] for s in seeds]

    clearing, costs, summary, growth = [], [], [], []
    for fleet in FLEETS:
        for mode in MODES:
            free = output((*fleet, 0, "on_site", FAILURE, mode))
            for rate in (FAILURE, RARE):
                for name, a, b in (("same staff, 1", CREWS[1], CREWS[0]), ("same staff, 2", CREWS[3], CREWS[2]),
                                   ("1 moving first, 2 on site", CREWS[1], CREWS[2])):
                    if rate == RARE and name[0] == "s":
                        continue
                    x, y = (output((*fleet, *c, rate, mode)) for c in (a, b))
                    gain, margin = paired(y, x)
                    low, high = (100 * (gain + s * margin) / mean(y) for s in (-1, 1))
                    clearing.append([*fleet, mode, rate, name, round(mean(x), 1), round(mean(y), 1), round(gain, 1),
                                     round(margin, 1), round(100 * gain / mean(y), 1), verdict(gain, margin),
                                     "better" if low > TIE else "worse" if high < -TIE else
                                     "tie" if low >= -TIE and high <= TIE else "unclear"])
                two = (*fleet, *CREWS[2], rate, mode)
                lost = 100 * (1 - mean(output(two)) / mean(free))
                down = mean(output(two, k=2))
                costs.append([*fleet, mode, rate, round(mean(free), 1), round(mean(output(two)), 1), round(lost, 1),
                              round(down, 3), round(lost / down, 1), "yes" if lost >= 5 * down else
                              "unclear" if lost > down else "no", round(mean(output(two, k=1)), 1),
                              round(mean(output(two, k=3)), 2) if mode == "windowed" else ""])
    write_csv("w20_clearing.csv", ["floor", "robots", "mode", "failure_rate", "comparison", "first", "second", "gain",
                                   "margin", "gain_pct", "first_better", "size"], clearing)
    write_csv("w20_costs.csv", ["floor", "robots", "mode", "failure_rate", "no_failures", "two_on_site", "lost_pct",
                                "down_pct", "times", "at_least_5_times", "blocked_pct", "no_path_pct"], costs)
    for floor in FLOORS:
        sizes_here = SIZES[floor]
        for mode in MODES:
            curve = {n: output((floor, n, 0, "on_site", FAILURE, mode), FEWER_SEEDS) for n in sizes_here}
            best = max(sizes_here, key=lambda n: mean(curve[n]))
            fall = paired(curve[sizes_here[-1]], curve[best])
            result = verdict(*fall) if best != sizes_here[-1] else "no"
            growth += [[floor, mode, n, round(mean(curve[n]), 1), round(mean(curve[n]) / n, 1)] for n in sizes_here]
            summary.append([floor, mode, best, *(round(v, 1) for v in fall), result])
    write_csv("w20_sizes.csv", ["floor", "mode", "robots", "per_hour", "per_robot"], growth)
    write_csv("w20_peaks.csv", ["floor", "mode", "best", "above_largest", "margin", "falls"], summary)

    def judge(values):
        return "holds" if set(values) == {"yes"} else "no" if "no" in values else "unclear"
    planned = [r for r in clearing if r[2] in PLANNERS and r[3] == FAILURE]
    same = [r[10] for r in planned if r[4].startswith("same")]
    cost = [r[9] for r in costs if r[2] in PLANNERS and r[3] == FAILURE]
    falls = [r[-1] for r in summary if r[1] in PLANNERS]
    write_csv("w20_claims.csv", ["claim", "cases", "yes", "verdict"],
              [["A output falls beyond the best fleet", len(falls), falls.count("yes"), judge(falls)],
               ["B same staff: moving first wins", len(same), same.count("yes"), judge(same)],
               *([f"C one moving first against two on site: {s}", sum(r[4][0] == "1" for r in planned),
                  sum(r[4][0] == "1" and r[11] == s for r in planned), ""]
                 for s in ("better", "tie", "worse", "unclear")),
               ["D failures cost at least 5 times their down time", len(cost), cost.count("yes"), judge(cost)]])
    label = {"one-way": "單", "two-way": "雙"}
    rows = {f"{label[f]} {n} 台": (f, n) for f, n in FLEETS}
    value = {(r[0], r[1], r[2]): r[6] for r in costs if r[3] == FAILURE}
    lane_plot("w20_costs.svg", "路線規劃越好，故障的代價越小嗎？ · Do better planners absorb failures?",
              "2 人原地修理，比沒有故障少掉的產量 · Two on site, output lost to failures",
              "少掉的產量 · Output lost", list(rows), "",
              [("我們的避塞車 ours", "a"), ("PIBT", "b"), ("WHCA*", "c")], 200,
              lambda name, k: value[(*rows[name], ("queues", *PLANNERS)[k])],
              [(v, f"{v}%") for v in range(0, 26, 5)], 25, -2)


if __name__ == "__main__":
    main()
