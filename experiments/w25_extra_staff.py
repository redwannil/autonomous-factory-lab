"""E76: a bad update swamps the repair crew. When to call for help, and how much?

Run: python3 -m experiments.w25_extra_staff     (about 25 minutes on 4 cores)

W23's normal site with U9, 13 people and 30 robots held back. Extra people start some minutes after
the call, take over the queue in its order and stay 8 hours; they may be called again. The call comes
when the update is stopped, or when a number of robots wait for a person.

The claims were written after trials on seeds 1000-1015, before seeds 4000-4299 were run. "Clearly"
means that the 95% interval lies on one side. The late bug fails 5 times as often from 12 hours after
installation; the usual call is 26 people within 60 minutes.
A  Called when the update stops, the late bug still costs clearly more than 10% of output.
B  Called when 40 robots wait, it costs clearly less than 5%.
C  Without a bug, 40 robots waiting call people in clearly fewer than 5% of runs.
D  Taking 4 hours instead of 1 to arrive costs clearly more output.
E  Called when 40 robots wait, a version failing twice as often costs clearly less than without help.
"""
from multiprocessing import Pool
from statistics import mean

from experiments.w01_staffing import write_csv
from experiments.w03_line import lane_plot
from experiments.w13_robustness import paired
from experiments.w17_strategies import interval
from experiments.w23_update_tests import NORMAL
from factory.site import REAL_RATE, Bug, Extra, Faults, Plan, simulate_site

SEEDS, FEW = range(4000, 4300), range(4000, 4100)
STAFF = 13
CALLS = {"no help": None,
         **{f"update stops, {n} people, 60 min": Extra(n, 60) for n in (13, 26, 52)},
         **{f"{q} waiting, 26 people, 60 min": Extra(26, 60, q) for q in (20, 40, 80)},
         **{f"40 waiting, {n} people, 60 min": Extra(n, 60, 40) for n in (13, 52)},
         **{f"40 waiting, 26 people, {d} min": Extra(26, d, 40) for d in (30, 240)}}
USUAL = "40 waiting, 26 people, 60 min"
BUGS = {"late bug": Bug(5, 720), "milder late bug": Bug(3, 720), "twice": Bug(2), "good": None}


def run(job):
    call, version, seed = job
    visits, settings = [], dict(failure=REAL_RATE, faults=Faults(), seed=seed)
    if call == "no update":
        return [simulate_site("none", REAL_RATE, NORMAL, "R2", staff=STAFF, **settings).successes, 0, 0, 0]
    extra, staff = (None, 2 * STAFF) if call == "26 people always" else (CALLS[call], STAFF)
    x = simulate_site("U8", REAL_RATE, NORMAL, "R2", bug=BUGS[version], plan=Plan(), staff=staff, extra=extra,
                      visits=visits, **settings)
    hours = sum(b - a for a, b in visits) / 60
    return [x.successes, x.stop_minute, len(visits), hours * extra.people if extra else 0]


def main(seeds=SEEDS, few=FEW, write=write_csv, plot=lane_plot):
    ways = [*CALLS, "26 people always"]
    jobs = [("no update", "good", s) for s in seeds]
    jobs += [(call, version, s) for call in ways for version in BUGS
             for s in (seeds if version == "good" and call in ("no help", USUAL) else few)]
    with Pool() as pool:
        got = dict(zip(jobs, pool.map(run, jobs, 2)))

    def lost(call, version):
        return [100 * (1 - got[call, version, s][0] / got["no update", "good", s][0]) for s in few]

    write("w25_runs.csv", ["call", "version", "seed", "successes", "stop_minute", "visits", "person_hours"],
          [[*job, *(round(v, 2) for v in got[job])] for job in jobs])
    rows = []
    for call in ways:
        for version in BUGS:
            cost, margin = paired([0] * len(few), lost(call, version))
            runs = [got[call, version, s] for s in few]
            rows.append([call, version, len(few), round(cost, 2), round(margin, 2),
                         round(max(lost(call, version)), 1), sum(r[2] > 0 for r in runs),
                         round(mean(r[3] for r in runs), 1)])
    write("w25_summary.csv", ["call", "version", "runs", "lost_pct", "margin", "worst_pct", "runs_with_a_call",
                              "mean_person_hours"], rows)
    stop, wait = (paired([0] * len(few), lost(c, "late bug")) for c in ("update stops, 26 people, 60 min", USUAL))
    false = sum(got[USUAL, "good", s][2] > 0 for s in seeds)
    low, high = interval(false, len(seeds))
    slow = paired(lost(USUAL, "late bug"), lost("40 waiting, 26 people, 240 min", "late bug"))
    twice = paired(lost(USUAL, "twice"), lost("no help", "twice"))
    write("w25_claims.csv", ["claim", "result", "detail"], [
        ["A", "yes" if stop[0] - stop[1] > 10 else "no", f"{stop[0]:.1f} +-{stop[1]:.1f}% lost"],
        ["B", "yes" if wait[0] + wait[1] < 5 else "no", f"{wait[0]:.1f} +-{wait[1]:.1f}% lost"],
        ["C", "yes" if high < .05 else "no", f"{false} of {len(seeds)} runs; at most {100 * high:.1f}%"],
        ["D", "yes" if slow[0] > slow[1] else "no", f"{slow[0]:.1f} +-{slow[1]:.1f} points more"],
        ["E", "yes" if twice[0] > twice[1] else "no", f"{twice[0]:.1f} +-{twice[1]:.1f} points less"]])
    value = {(r[0], r[1]): r[3] for r in rows}
    names = {"不叫人 no help": "no help", "退版才叫 at the stop": "update stops, 26 people, 60 min",
             "80 台在等 waiting": "80 waiting, 26 people, 60 min", "40 台在等 waiting": USUAL,
             "20 台在等 waiting": "20 waiting, 26 people, 60 min"}
    plot("w25_calls.svg", "看排隊就叫人，不要等退版 · Call when robots queue, not when the update stops",
         "少掉的產量，26 人、1 小時到場 · Output lost, 26 people who start within an hour",
         "少掉的產量 · Output lost", list(names), "", [("延遲錯誤，5 倍 late, 5 times", "a"),
                                                  ("延遲錯誤，3 倍 late, 3 times", "b")], 215,
         lambda label, k: value[names[label], ("late bug", "milder late bug")[k]],
         [(v, f"{v}%") for v in range(0, 26, 5)], 28)


if __name__ == "__main__":
    main()
