"""Regenerate results/w13_* for E50: python3 -m experiments.w13_robustness (about 5 minutes).

Do W12's conclusions survive other assumptions? One assumption changes at a time. Rules, fixed
before the results were seen ("clear" means outside the 95% interval of paired differences):

C1  At 60 robots, one person moving failed robots first beats two repairing on site.
C2  At 60 robots with on-site repair and two staff, failures cost a larger share of output than
    the share of time robots are out of work for failure and repair, at least 5 times.
C3  Output falls again for the largest fleet: 120 robots do clearly less than the best size.

C1 and C3 are "unclear" when the difference is not clear and "no" when clearly the other way.
C2 is "unclear" between 1 and 5 times and "no" below 1.
"""
from math import ceil
from multiprocessing import Pool

from factory.charging import DOCKING, FULL_CHARGE, LOW, RUNTIME
from experiments.w01_staffing import write_csv
from factory.fleet import HANDLE, TICKS, WARMUP
from experiments.w03_line import lane_plot
from factory.plant import FAILURE, MINUTE, WALK, simulate_plant
from factory.reliability import REPAIR

SEEDS = range(30)
SIZES = (40, 60, 80, 100, 120)
HOURS = (TICKS - WARMUP) / 1800
# name: (Chinese label, changed argument)
CHANGES = {
    "base": ("W12 原設定", {}),
    "failures x0.5": ("故障減半", {"failure": FAILURE / 2}),
    "failures x2": ("故障加倍", {"failure": FAILURE * 2}),
    "repair 5 min": ("維修 5 分", {"repair": REPAIR // 2}),
    "repair 20 min": ("維修 20 分", {"repair": REPAIR * 2}),
    "walk 1 min": ("到場 1 分", {"walk": WALK // 2}),
    "walk 5 min": ("到場 5 分", {"walk": 5 * MINUTE}),
    "battery 240 min": ("電量 240 分", {"runtime": RUNTIME // 2}),
    "battery 720 min": ("電量 720 分", {"runtime": RUNTIME * 3 // 2}),
    "handling 4 s": ("裝卸 4 秒", {"handling": 2}),
    "handling 20 s": ("裝卸 20 秒", {"handling": HANDLE * 2}),
}


def enough(robots, runtime=RUNTIME):
    """20% more chargers than the long run needs; W12's one per 4 robots for its battery."""
    charge = DOCKING + (1 - LOW) * FULL_CHARGE
    return ceil(1.2 * robots * charge / (charge + (1 - LOW) * runtime))


def run(job):
    name, robots, staff, clear, seed = job
    change = CHANGES[name][1]
    p = simulate_plant(robots, staff or None, enough(robots, change.get("runtime", RUNTIME)), clear,
                       seed, **change)
    share = 100 / robots / (TICKS - WARMUP)
    down = p.used["waiting_for_staff"] + p.used["in_repair"]
    return [name, robots, staff, clear, seed, round(p.done / HOURS, 1),
            round(share * p.used["blocked"], 2), round(share * down, 2)]


def paired(a, b):
    """Mean of b - a over seeds and its 95% half-width."""
    d = [y - x for x, y in zip(a, b)]
    mean = sum(d) / len(d)
    return mean, 1.96 * (sum((x - mean) ** 2 for x in d) / (len(d) - 1) / len(d)) ** .5


def verdict(gain, margin):
    return "yes" if gain > margin else "no" if gain < -margin else "unclear"


def main():
    cases = [(60, 1, "move_first"), (60, 2, "on_site"), (60, 0, "on_site"),
             *((n, 2, "move_first") for n in SIZES)]
    jobs = [(name, *c, s) for c in sorted(cases, reverse=True) for name in CHANGES for s in SEEDS]
    with Pool() as pool:
        rows = sorted(pool.imap(run, jobs, chunksize=4),
                      key=lambda r: (list(CHANGES).index(r[0]), *r[1:5]))
    write_csv("w13_shifts.csv", ["change", "robots", "staff", "clear", "seed", "per_hour",
                                 "blocked_pct", "down_pct"], rows)
    groups = {}
    for r in rows:
        groups.setdefault(tuple(r[:4]), []).append(r[5:])

    def column(name, case, k=0):
        return [v[k] for v in groups[(name, *case)]]

    def mean(values):
        return sum(values) / len(values)

    table = []
    for name in CHANGES:
        one, two, none = (column(name, c) for c in cases[:3])
        c1 = paired(two, one)
        lost = 100 * (1 - mean(two) / mean(none))
        blocked, down = (mean(column(name, cases[1], k)) for k in (1, 2))
        sizes = {n: column(name, (n, 2, "move_first")) for n in SIZES}
        best = max(SIZES, key=lambda n: mean(sizes[n]))
        c3 = paired(sizes[SIZES[-1]], sizes[best])
        table.append([name, round(mean(one), 1), round(mean(two), 1), *(round(v, 1) for v in c1),
                      verdict(*c1), round(lost, 1), round(blocked, 1), round(down, 2),
                      "yes" if lost >= 5 * down else "unclear" if lost > down else "no",
                      *(round(mean(sizes[n]), 1) for n in SIZES), best,
                      *(round(v, 1) for v in c3), verdict(*c3)])
    write_csv("w13_verdicts.csv", ["change", "one_person_move_first", "two_people_on_site", "c1_gain",
                                   "c1_margin", "c1", "output_lost_pct", "blocked_pct", "down_pct",
                                   "c2", *(f"robots_{n}" for n in SIZES), "best_size", "c3_drop",
                                   "c3_margin", "c3"], table)
    rate = {CHANGES[t[0]][0]: t[1:3] for t in table}
    top = 3000
    lane_plot("w13_clearing.svg", "先清路是否仍勝過多一個人 · Does clearing first still win?",
              "60 台，每小時完成任務，平均 · 60 robots, mean jobs per hour",
              "每小時完成 · Jobs per hour", list(rate), "",
              [("1 人先移開 1, move first", "a"), ("2 人原地 2, on site", "b")], 230,
              lambda label, k: rate[label][k], [(v, f"{v:,}") for v in range(0, top + 1, 500)], top)


if __name__ == "__main__":
    main()
