"""E78-E82: five questions that earlier weeks left open.

Run: python3 -m experiments.w27_loose_ends     (about 35 minutes on 4 cores)

The claims were written after trials on seeds 1000-1023 and before the published seeds were run.
"Clearly" means that the paired 95% interval lies on one side.
A  E78, W22 and W23: at the 1,000-robot site, 180 chargers do clearly more work if robots leave at
   80% than 240 chargers do if they leave at 100%, on the same curve.
B  E79, W20: on the public map with 400 robots, PIBT comes to a halt because of dead ends. In the last
   100 of 1,000 ticks it reaches less than a tenth of the goals of the first 100 if any cell can be a
   goal, and more than nine tenths if dead ends cannot.
C  E80, W19: with turning at every cell, one person moving first still clearly beats two on site, for
   all 3 fleets. (W19 suspected that cells with a single way out were the reason.)
D  E81, W14: on the one-way floor with robots that avoid queues, 120 robots do clearly more than 80,
   and 150 are less than 3% below the best fleet, for both ways of clearing.
E  E82, W21: in the second model, one person towing does as much as two repairing on site: the interval
   lies within 3% for repairs of 2 and 10 minutes and all 3 fleets.
"""
from math import ceil
from multiprocessing import Pool
from statistics import mean

from experiments.w01_staffing import write_csv
from experiments.w03_line import lane_plot
from experiments.w13_robustness import paired
from experiments.w23_update_tests import NORMAL
from factory.benchmark import PUBLISHED, dead_ends, reached
from factory.fleet import SIZE, TICKS, WARMUP
from factory.incident import HOUR, simulate_incident
from factory.plant import simulate_plant
from factory.site import REAL_RATE, Bug, Faults, Plan, simulate_site
from factory.twoway import TURNS, TWO_WAY

HOURS = (TICKS - WARMUP) / HOUR
SITES, UPDATES, MAPS = range(4400, 4430), range(4400, 4500), range(4500, 4600)
TIES, LARGE, CREWS = range(4600, 4700), range(4700, 4730), range(4800, 4860)
LEAVE = {"straight line, 100%": None, "slower above 80%, 100%": 1, "slower above 80%, 80%": .8,
         "slower above 80%, 60%": .6}
CHARGERS = (150, 180, 210, 240, 270)
BUGS = {"good": None, "twice": Bug(2), "late bug": Bug(5, 720)}
FLEETS, SIZES = (26, 38, 51), (60, 80, 100, 120, 150)
FLOORS = {"turning at marked cells": TWO_WAY, "turning at every cell": TURNS}
CLEARING = {"on site": "on_site", "move first": "move_first"}
WAYS = {"2 on site": (2, "on_site"), "1 towing": (1, "tow"), "2 towing": (2, "tow")}


def site(job):
    leave, chargers, version, seed = job
    way = dict(strategy="U8", bug=BUGS[version], plan=Plan()) if version else {}
    x = simulate_site(new_failure=REAL_RATE, limits=NORMAL, design="R2", failure=REAL_RATE, faults=Faults(),
                      staff=13, chargers=chargers, leave=LEAVE[leave], seed=seed, **way)
    return x.successes, x.used["charger_queue"], x.updated_at / 60


def public(job):
    robots, ends, seed = job
    return reached(robots, seed, avoid=frozenset() if ends else dead_ends())


def plant(job):
    robots, staff, clear, size, seed = job
    x = simulate_plant(robots, staff, ceil(robots / 4), clear, seed, route="queues", size=size)
    return x.done / HOURS


def crew(job):
    robots, repair, way, seed = job
    staff, how = WAYS[way]
    return simulate_incident(robots, how, staff, between=50., repair=repair, seed=seed).done / HOURS


def main(write=write_csv, plot=lane_plot, sites=SITES, updates=UPDATES, maps=MAPS, ties=TIES, large=LARGE,
         crews=CREWS):
    with Pool() as pool:
        def each(run, cases, seeds):
            got = pool.map(run, [(*c, s) for c in cases for s in seeds], 1)
            return {c: got[i * len(seeds):(i + 1) * len(seeds)] for i, c in enumerate(cases)}

        works = each(site, [(v, c, "") for v in LEAVE for c in CHARGERS], sites)
        checks = each(site, [(v, 240, b) for v in LEAVE for b in ("", *BUGS)], updates)
        halts = each(public, [(n, ends) for n in PUBLISHED for ends in (True, False)], maps)
        turns = each(plant, [(n, *c, f) for f in FLOORS.values() for n in FLEETS
                             for c in ((2, "on_site"), (1, "move_first"))], ties)
        big = each(plant, [(n, 2, c, SIZE) for c in CLEARING.values() for n in SIZES], large)
        few = each(crew, [(n, m, w) for n in (60, 100, 140) for m in (2., 10., 40.) for w in WAYS], crews)

    def against(old, new):
        """Difference and margin, in % of the old mean."""
        base = mean(old)
        return [100 * v / base for v in paired(old, new)]

    def work(plan, chargers):
        return [x[0] for x in works[plan, chargers, ""]]

    base = work("slower above 80%, 100%", 240)
    write("w27_charging.csv", ["charging", "chargers", "jobs", "against_100pct_240_pct", "margin",
                               "waiting_robot_hours"],
          [[v, c, round(mean(work(v, c))), *(round(x, 2) for x in against(base, work(v, c))),
            round(mean(x[1] for x in works[v, c, ""]) / 60)] for v in LEAVE for c in CHARGERS])
    rows = []
    for v in LEAVE:
        for b in BUGS:
            runs = checks[v, 240, b]
            change = against([x[0] for x in checks[v, 240, ""]], [x[0] for x in runs])
            done = [x[2] for x in runs if x[2]]
            rows.append([v, b, round(-change[0], 2), round(change[1], 2),
                         round(mean(done), 1) if b == "good" else ""])
    write("w27_updates.csv", ["charging", "version", "lost_pct", "margin", "hours_to_95pct"], rows)

    time = {(n, e): [mean(r[k] for r in halts[n, e]) / 100 for k in range(10)] for n, e in halts}
    write("w27_halt.csv", ["robots", "dead_ends_can_be_goals", *(f"to_{k}00" for k in range(1, 11)), "mean",
                           "published", "runs_at_a_standstill"],
          [[n, "yes" if e else "no", *(round(v, 2) for v in time[n, e]), round(mean(time[n, e]), 2),
            PUBLISHED[n], sum(r[-1] == 0 for r in halts[n, e])] for n, e in halts])

    tie = {(f, n): against(turns[n, 2, "on_site", size], turns[n, 1, "move_first", size])
           for f, size in FLOORS.items() for n in FLEETS}
    write("w27_turning.csv", ["floor", "robots", "two_on_site_per_hour", "one_moving_first_pct", "margin"],
          [[f, n, round(mean(turns[n, 2, "on_site", FLOORS[f]])), *(round(v, 1) for v in tie[f, n])]
           for f, n in tie])
    write("w27_large.csv", ["clearing", *(f"robots_{n}" for n in SIZES)],
          [[name, *(round(mean(big[n, 2, c, SIZE])) for n in SIZES)] for name, c in CLEARING.items()])
    gain = {(n, m, w): against(few[n, m, "2 on site"], few[n, m, w]) for n, m, w in few if w != "2 on site"}
    write("w27_crew.csv", ["robots", "repair_min", "way", "against_2_on_site_pct", "margin"],
          [[n, round(m), w, *(round(v, 2) for v in gain[n, m, w])] for n, m, w in gain])

    a = against(base, work("slower above 80%, 80%", 180))
    end = {e: time[400, e][-1] / time[400, e][0] for e in (True, False)}
    c = [tie["turning at every cell", n] for n in FLEETS]
    rise, best = [], []
    for way in CLEARING.values():
        rate = {n: big[n, 2, way, SIZE] for n in SIZES}
        rise.append(against(rate[80], rate[120]))
        best.append(100 * (1 - mean(rate[150]) / max(map(mean, rate.values()))))
    e = [gain[n, m, "1 towing"] for n in (60, 100, 140) for m in (2., 10.)]
    write("w27_claims.csv", ["claim", "result", "detail"], [
        ["A", "yes" if a[0] > a[1] else "no", f"{a[0]:+.1f} +-{a[1]:.1f}%"],
        ["B", "yes" if end[True] < .1 and end[False] > .9 else "no",
         f"{100 * end[True]:.0f}% and {100 * end[False]:.0f}% of the start"],
        ["C", "yes" if all(x > m for x, m in c) else "no", "; ".join(f"{x:+.1f} +-{m:.1f}%" for x, m in c)],
        ["D", "yes" if all(x > m for x, m in rise) and max(best) < 3 else "no",
         "; ".join(f"120 robots {x:+.1f} +-{m:.1f}%, 150 {-b:+.1f}% from best"
                   for (x, m), b in zip(rise, best))],
        ["E", "yes" if all(abs(x) + m < 3 for x, m in e) else "no",
         "; ".join(f"{x:+.1f} +-{m:.1f}%" for x, m in e)]])

    names = {"straight line, 100%": ("充滿，舊曲線 full, old", "a"),
             "slower above 80%, 100%": ("充滿 full", "b"), "slower above 80%, 80%": ("到 80%", "c")}
    plot("w27_charging.svg", "充到 80% 就走，180 座樁勝過 240 座 · Leave at 80%: 180 beat 240",
         "1,000 台兩天完成的任務，千件 · Thousand jobs of 1,000 robots in two days",
         "任務，千件 · Thousand jobs", CHARGERS, " 座", list(names.values()), 205,
         lambda n, k: mean(work(list(names)[k], n)) / 1000, [(v, f"{v:,}") for v in range(0, 2501, 500)], 2500)
    plot("w27_halt.svg", "死路讓整場卡死 · Dead ends bring everyone to a halt",
         "公開地圖，400 台，每步到達的目標 · Public map, 400 robots, goals per tick",
         "每步到達的目標 · Goals per tick", range(100, 1001, 100), " 步",
         [("死路可當目標 dead ends as goals", "a"), ("不可 not", "b")], 260,
         lambda k, i: time[400, i == 0][k // 100 - 1], [(v, str(v)) for v in range(0, 13, 3)], 12)


if __name__ == "__main__":
    main()
