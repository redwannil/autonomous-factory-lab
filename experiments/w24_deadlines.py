"""E75: jobs that cannot be swapped for others. What does avoiding closed stops cost then?

Run: python3 -m experiments.w24_deadlines     (about 15 minutes on 4 cores)

W21's floor: 100 robots, 108 stops beside the road, 2 staff, PIBT, 1 cell closed round people. But
jobs now arrive at random and each must be done. A job is late if it is not done 15 minutes after it
arrived. "send": robots go to closed stops all the same. "wait": jobs there wait until the stop opens.
"wait, 4 at a time": and never more than 4 robots are on their way to one stop.

The claims were written after trials on seeds 1000-1007, before seeds 0-29 were run; each is about
3,200 jobs an hour and repairs of 10 minutes on average unless it says otherwise. "Clearly" means
that the paired 95% interval excludes 0.
A  Repairing on site, "wait" has clearly fewer late jobs than "send".
B  "wait, 4 at a time" has clearly fewer late jobs than "wait".
C  With "wait, 4 at a time", towing still clearly cuts late jobs, but by less than the better
   dispatch did.
D  At 2,500 jobs an hour, dispatch changes the number of jobs done by less than 1%, though the share
   of late jobs clearly changes: output alone hides the problem.
"""
from multiprocessing import Pool
from statistics import mean

from experiments.w01_staffing import write_csv
from experiments.w03_line import lane_plot
from experiments.w13_robustness import paired, verdict
from factory.fleet import TICKS, WARMUP
from factory.incident import HOUR, MINUTE, simulate_incident

SEEDS = range(30)
LOADS = (2500, 3200, 3800)
REPAIRS = (10, 40)
LATE = 15                                  # minutes
RULES = {"send": ("unaware", None), "wait": ("later", None), "wait, 4 at a time": ("later", 4)}
WAYS = ("on_site", "tow")


def run(job):
    """way "none": no failures."""
    load, repair, rule, way, seed = job
    dispatch, limit = RULES[rule]
    jobs = []
    x = simulate_incident(100, "on_site" if way == "none" else way, 0 if way == "none" else 2, between=50.,
                          repair=float(repair or 1), dispatch=dispatch, limit=limit, demand=load,
                          delivered=jobs, seed=seed)
    # Jobs that arrived after warm-up and early enough to be late before the end.
    took = [t for at, t in jobs if WARMUP <= at < TICKS - LATE * MINUTE]
    late = [t is None or t > LATE * MINUTE for t in took]
    done = sorted(t for t in took if t is not None)
    return (x.done / ((TICKS - WARMUP) / HOUR), 100 * mean(late), mean(done) / MINUTE,
            done[int(.95 * len(done))] / MINUTE)


def main(seeds=SEEDS, write=write_csv, plot=lane_plot):
    cases = [(load, 0, rule, "none") for load in LOADS for rule in ("wait", "wait, 4 at a time")]
    cases += [(load, repair, rule, way) for load in LOADS for repair in REPAIRS for rule in RULES
              for way in WAYS]
    jobs = [(*case, seed) for case in cases for seed in seeds]
    with Pool() as pool:
        got = dict(zip(jobs, pool.map(run, jobs, 1)))
    write("w24_shifts.csv", ["jobs_per_hour", "repair_min", "dispatch", "way", "seed", "done_per_hour",
                             "late_pct", "mean_min", "p95_min"],
          [[*job, *(round(v, 3) for v in got[job])] for job in jobs])

    def column(case, k):
        return [got[(*case, seed)][k] for seed in seeds]

    rows = []
    for case in cases:
        late, margin = paired([0] * len(seeds), column(case, 1))
        rows.append([*case, round(mean(column(case, 0)), 1), round(late, 2), round(margin, 2),
                     round(max(column(case, 1)), 1), round(mean(column(case, 2)), 2),
                     round(mean(column(case, 3)), 2)])
    write("w24_summary.csv", ["jobs_per_hour", "repair_min", "dispatch", "way", "done_per_hour", "late_pct",
                              "margin", "worst_shift_pct", "mean_min", "p95_min"], rows)

    def fewer(a, b, load=3200):
        """Late jobs of a minus those of b, in percentage points: positive if b is better."""
        return paired(column((load, 10, *b), 1), column((load, 10, *a), 1))

    four = "wait, 4 at a time"
    wait = fewer(("send", "on_site"), ("wait", "on_site"))
    meter = fewer(("wait", "on_site"), (four, "on_site"))
    tow = fewer((four, "on_site"), (four, "tow"))
    both = fewer(("send", "on_site"), (four, "on_site"))
    light = fewer(("send", "on_site"), (four, "on_site"), 2500)
    output = [mean(column((2500, 10, rule, "on_site"), 0)) for rule in RULES]
    write("w24_claims.csv", ["claim", "result", "detail", "margin"], [
        ["A", verdict(*wait), round(wait[0], 2), round(wait[1], 2)],
        ["B", verdict(*meter), round(meter[0], 2), round(meter[1], 2)],
        ["C", "yes" if verdict(*tow) == "yes" and tow[0] < both[0] else "no",
         f"towing {tow[0]:.2f}; dispatch {both[0]:.2f}", round(tow[1], 2)],
        ["D", "yes" if max(output) / min(output) < 1.01 and verdict(*light) == "yes" else "no",
         f"output {100 * (max(output) / min(output) - 1):.2f}%; late {light[0]:.2f}", round(light[1], 2)]])
    late = {(r[0], r[1], r[2], r[3]): r[5] for r in rows}
    plot("w24_late.svg", "先管好派工，遲到的任務少最多 · Dispatch cuts late jobs most",
         "超過 15 分鐘的任務，維修平均 10 分鐘 · Jobs over 15 minutes, repairs of 10 min on average",
         "遲到的任務 · Late jobs", LOADS, " /h",
         [("照派 send", "a"), ("等開放 wait", "b"), ("再限 4 台 max 4", "c"), ("再加拖走 and tow", "d")], 165,
         lambda load, k: late[(load, 10, [*RULES, four][k], "tow" if k == 3 else "on_site")],
         [(v, f"{v}%") for v in range(0, 61, 10)], 65)


if __name__ == "__main__":
    main()
