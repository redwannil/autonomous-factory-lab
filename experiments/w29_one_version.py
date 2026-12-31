"""E85: a fleet and its server must run the same version, so the fleet stops. How to stop least?

Run: python3 -m experiments.w29_one_version     (about 8 minutes on 4 cores)

1,000 robots in 10 fleets, factory/switch.py. By day 0.75 and by night 0.55 jobs per robot and minute
come in, 13 people. All robots of a fleet stop for 25 minutes: 15 for the server, 10 to install. 3% then
need a person, 1% of installs fail. A job is late if it is done more than 15 minutes after it came. All
of these are assumptions. How to tell whether the new version is good is not part of this.

The claims were written after trials on seeds 1000-1005, before seeds 5000-5099 were run. "Clearly"
means that the paired 95% interval lies on one side.
A  In the two days nobody loses output: at most 0.1% of the jobs are left undone in every setting with
   this demand.
B  If fleets cannot take each other's jobs, stopping one after the other does not make clearly less
   than nine tenths as many jobs late as stopping all together, at night.
C  If they can, one after the other makes clearly less than a tenth as many late, at night.
D  Loading the new version beforehand makes clearly less than half as many late, all together at night.
E  All together, a stop by day makes clearly more than 3 times as many late as one at night.
"""
from multiprocessing import Pool
from statistics import mean

from experiments.w01_staffing import write_csv
from experiments.w03_line import lane_plot
from experiments.w13_robustness import paired
from factory.switch import Switch, simulate_switch

SEEDS = range(5000, 5100)
DAY, NIGHT = 300, 900                    # minutes at which the first fleet stops
WAYS = {"all, by day": Switch(DAY), "all, at night": Switch(NIGHT),
        "all, at night, loaded before": Switch(NIGHT, prepared=True),
        "one by one, by day": Switch(DAY, False), "one by one, at night": Switch(NIGHT, False),
        "one by one, at night, loaded before": Switch(NIGHT, False, prepared=True)}
SHARING = {"no": False, "yes": True}
# Changes of the setting: how the site is, how the switch is
CHANGES = {"base": ({}, {}), "server 5 min": ({}, {"server": 5}), "server 60 min": ({}, {"server": 60}),
           "10% need a person": ({}, {"help": .1}), "20% need a person": ({}, {"help": .2}),
           "7 people": ({"staff": 7}, {}), "less work": ({"busy": .55}, {}), "more work": ({"busy": .7}, {})}


def run(job):
    site, switch, seed = job
    return simulate_switch(switch, seed=seed, **dict(site))


def main(seeds=SEEDS, write=write_csv, plot=lane_plot):
    cases = {}
    for name, (site, change) in CHANGES.items():
        for share, shared in SHARING.items():
            for way, switch in {"no update": None, **WAYS}.items():
                key = tuple(sorted((site | {"shared": shared}).items()))
                cases[name, share, way] = key, switch and switch._replace(**change)
    unique = list(dict.fromkeys(cases.values()))
    with Pool() as pool:
        flat = pool.map(run, [(*c, s) for c in unique for s in seeds], 8)
    size = len(seeds)
    got = {c: flat[i * size:(i + 1) * size] for i, c in enumerate(unique)}

    def late(name, share, way):
        """Late jobs beyond those of the same shifts without an update."""
        return [a.late - b.late for a, b in zip(got[cases[name, share, way]],
                                                got[cases[name, share, "no update"]])]

    rows, undone = [], 0
    for name, share, way in cases:
        runs = got[cases[name, share, way]]
        left = 100 * mean(1 - x.done / x.jobs for x in runs)
        if name not in ("less work", "more work"):
            undone = max(undone, left)
        n, margin = paired([0] * size, late(name, share, way))
        rows.append([name, share, way, round(n), round(margin), round(100 * n / runs[0].jobs, 2),
                     round(mean(x.worst_wait for x in runs), 1), round(mean(x.stopped for x in runs)),
                     round(mean(x.staff_wait for x in runs), 1), round(left, 3)])
    write("w29_ways.csv", ["setting", "fleets_share_jobs", "way", "late_jobs", "margin", "late_pct",
                           "longest_wait_min", "first_stop_to_last_restart_min", "wait_for_a_person_min",
                           "undone_pct"], rows)

    def below(share, way, other, factor):
        """Is way below factor times other? Mean and margin of the difference."""
        return paired([factor * v for v in late("base", share, other)], late("base", share, way))

    b = below("no", "one by one, at night", "all, at night", .9)
    c = below("yes", "one by one, at night", "all, at night", .1)
    d = below("no", "all, at night, loaded before", "all, at night", .5)
    e = below("no", "all, by day", "all, at night", 3)
    write("w29_claims.csv", ["claim", "result", "detail"], [
        ["A", "yes" if undone <= .1 else "no", f"at most {undone:.3f}% undone"],
        ["B", "yes" if not -b[0] > b[1] else "no", f"{b[0]:+.0f} +-{b[1]:.0f} jobs from nine tenths"],
        ["C", "yes" if -c[0] > c[1] else "no", f"{c[0]:+.0f} +-{c[1]:.0f} jobs from a tenth"],
        ["D", "yes" if -d[0] > d[1] else "no", f"{d[0]:+.0f} +-{d[1]:.0f} jobs from half"],
        ["E", "yes" if e[0] > e[1] else "no", f"{e[0]:+.0f} +-{e[1]:.0f} jobs from 3 times"]])
    names = {"白天全停": "all, by day", "夜班全停": "all, at night", "夜班先載好": "all, at night, loaded before",
             "夜班逐隊": "one by one, at night"}
    value = {(r[1], r[2]): r[3] / 1000 for r in rows if r[0] == "base"}
    plot("w29_late.svg", "挑時間、先載好、能互相支援 · When, loaded before, and shared jobs",
         "由上而下 Rows: all by day; all at night; at night, loaded before; at night, one by one",
         "遲到任務，千件 · Late jobs, thousands", list(names), "",
         [("各做各的 not shared", "a"), ("互相支援 shared", "b")], 220,
         lambda n, k: value[list(SHARING)[k], names[n]], [(v, str(v)) for v in range(0, 101, 20)], 100)


if __name__ == "__main__":
    main()
