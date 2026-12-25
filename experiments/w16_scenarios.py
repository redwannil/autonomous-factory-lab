"""Regenerate results/w16_* for E61-E62: python3 -m experiments.w16_scenarios (about 7 minutes).

What each scenario costs alone, what all cost together, and what removing one wins. The normal
site charges new batteries and has W1's failures. Two levels of staff and chargers were chosen
before running: ample, W15's, and tight, just above what a normal site needs on average (7.9
people and 208 chargers).
"""
from multiprocessing import Pool

from experiments.w01_staffing import write_csv
from experiments.w03_line import lane_plot
from experiments.w13_robustness import paired
from factory.ota import START, UPDATE
from factory.reliability import REPAIR
from factory.site import (BUFFER, BUG, BUGS, BUSY, HAZARD_RATE, LATE, MORE, NORMAL, OLDEST, OUTAGE, PART,
                          STATES, Limits, simulate_site)

SEEDS = range(30)
MINUTES = 2880
SITES = {"ample": {"staff": 12, "chargers": 240}, "tight": {"staff": 8, "chargers": 210}}
# Changes to the normal site. The update is to an equally good version, everyone at once.
UPDATE_ALL = {"strategy": "U1", "install_fail": NORMAL.install_fail}
SCENARIOS = {
    "aging batteries": {"aging": NORMAL.aging},
    "bad sensors": {"sensors": NORMAL.sensors},
    "job conflicts": {"conflicts": NORMAL.conflicts},
    "lost links": {"offline": NORMAL.offline},
    "lost areas": {"area_offline": NORMAL.area_offline},
    "server cut": {"server_cuts": MORE["server_cuts"]},
    "broken chargers": {"chargers_out": MORE["chargers_out"]},
    "power cut": {"power_cut": MORE["power_cut"]},
    "few staff at night": {"night_staff": MORE["night_staff"]},
    "missing parts": {"parts": MORE["parts"]},
    "old robots": {"old": MORE["old"]},
    "area hazards": {"hazard": MORE["hazard"]},
    "update": UPDATE_ALL,
}
# Measured alone only: a site without failures, and updates to a version with a bug.
EXTRA = {"no failures": {"failure": 0},
         "update, hardware bug": {**UPDATE_ALL, "variant": BUGS["variant"]},
         "update, late bug": {**UPDATE_ALL, "late": BUGS["late"]}}
CASES = {"normal": {}, **SCENARIOS, **EXTRA,
         "all": {k: v for change in SCENARIOS.values() for k, v in change.items()},
         **{f"all but {name}": {k: v for other, change in SCENARIOS.items() if other != name
                                for k, v in change.items()} for name in SCENARIOS}}
# When do problems that use the crew grow together? From too few people to plenty.
CREWS = (8, 9, 10, 11, 12, 14, 16, 20)
CREW_PROBLEMS = ("few staff at night", "old robots", "area hazards")
LABEL = {"aging batteries": "電池老化", "bad sensors": "感測器", "job conflicts": "任務衝突",
         "lost links": "單台斷線", "lost areas": "整區斷線", "server cut": "伺服器斷",
         "broken chargers": "充電樁壞", "power cut": "停電", "few staff at night": "夜班減員",
         "missing parts": "缺零件", "old robots": "老機器人", "area hazards": "環境異常",
         "update": "一次更新"}


def rate(run):
    return 100 * run.failures / run.attempts


def share(state):
    return lambda run: 100 * run.used[state] / sum(run.used.values())


def mixed_rate(usual, parts):
    """Failures per 100 attempts when these (share of time and robots, rate) differ from usual.

    A robot that often fails attempts less, being in repair for 10 minutes each time.
    """
    parts = [*parts, (1 - sum(s for s, _ in parts), usual)]
    attempts = [s / (1 + REPAIR * r) for s, r in parts]
    return 100 * sum(a * r for a, (_, r) in zip(attempts, parts)) / sum(attempts)


# name: (limits, other settings, what is measured, what a formula expects). Plenty of staff.
CHECKS = {
    "server cut": ({"server_cuts": 1}, {"failure": 0}, share("offline"),
                   # Uniform over the run, so a cut near the end is cut short.
                   100 * (OUTAGE - BUFFER) / MINUTES * (1 - (OUTAGE + BUFFER) / 2 / MINUTES)),
    "missing parts": ({"parts": 1}, {}, lambda run: 100 * run.used["waiting_for_part"] / run.failures / PART,
                      100 * (1 - PART / 2 / MINUTES)),
    "old robots": ({"old": MORE["old"]}, {}, rate, mixed_rate(.001, [(OLDEST, .001 * MORE["old"])])),
    "area hazards": ({"hazard": MORE["hazard"]}, {}, rate,
                     mixed_rate(.001, [(MORE["hazard"], .001 * HAZARD_RATE)])),
    "hardware bug": ({"variant": BUGS["variant"]}, {"strategy": "U1"}, rate,
                     mixed_rate(.001, [((1 - (START + UPDATE) / MINUTES) * BUGS["variant"], .001 * BUG)])),
    "late bug": ({"late": BUGS["late"]}, {"strategy": "U1"}, rate,
                 mixed_rate(.001, [(1 - (START + UPDATE + LATE) / MINUTES, .001 * BUGS["late"])])),
    "limited demand": ({"swing": .3}, {"failure": 0}, share("idle"), 100 * (1 - BUSY)),
}


def check(job):
    name, seed = job
    limits, settings, measure, _ = CHECKS[name]
    return measure(simulate_site(limits=Limits(**limits), seed=seed, staff=200, **settings))


def run(job):
    site, case, seed = job
    change = dict(CASES[case])
    failure, strategy = change.pop("failure", .001), change.pop("strategy", "none")
    s = simulate_site(strategy, failure, Limits(charging=True, **change), failure=failure, seed=seed,
                      **SITES.get(site) or {"staff": site, "chargers": 240})
    total = sum(s.used.values())
    return [s.successes, s.hourly, *(100 * s.used[state] / total for state in STATES)]


def mean(values):
    return sum(values) / len(values)


def main():
    checks = [(name, seed) for name in CHECKS for seed in SEEDS]
    jobs = [(site, case, seed) for site in SITES for case in CASES for seed in SEEDS]
    crew_cases = ["normal", "all", *CREW_PROBLEMS, *(f"all but {name}" for name in CREW_PROBLEMS)]
    jobs += [(crew, case, seed) for crew in CREWS for case in crew_cases for seed in SEEDS]
    with Pool() as pool:
        measured = dict(zip(checks, pool.map(check, checks, chunksize=2)))
        runs = dict(zip(jobs, pool.map(run, jobs, chunksize=4)))
    rows = []
    for name, (*_, expected) in CHECKS.items():
        got, margin = paired([0] * len(SEEDS), [measured[name, s] for s in SEEDS])
        rows.append([name, round(expected, 4), round(got, 4), round(margin, 4),
                     "yes" if abs(got - expected) <= 2 * margin + 5e-5 else "no"])
    write_csv("w16_checks.csv", ["scenario", "expected_pct", "simulated_pct", "margin_pct", "agrees"], rows)

    shifts, summary, lost = [], [], {}
    for site in SITES:
        for case in CASES:
            worst = []
            for seed in SEEDS:
                good, hourly, *states = runs[site, case, seed]
                normal, usual, *_ = runs[site, "normal", seed]
                lost[site, case, seed] = 100 * (1 - good / normal)
                worst.append(100 * max(1 - a / b for a, b in zip(hourly, usual)))
                shifts.append([site, case, seed, good, round(lost[site, case, seed], 3),
                               round(worst[-1], 2), *(round(v, 3) for v in states)])
            cost = paired([0] * len(SEEDS), [lost[site, case, s] for s in SEEDS])
            columns = [mean(c) for c in zip(*(runs[site, case, seed][2:] for seed in SEEDS))]
            summary.append([site, case, *(round(v, 3) for v in cost), round(mean(worst), 2),
                            *(round(v, 2) for v in columns)])
    states = [f"{s}_pct" for s in STATES]
    write_csv("w16_shifts.csv", ["site", "case", "seed", "successes", "lost_pct", "worst_hour_pct",
                                 *states], shifts)
    write_csv("w16_summary.csv", ["site", "case", "lost_pct", "margin_pct", "worst_hour_pct",
                                  *states], summary)

    # Together against multiplying what each leaves over, seed by seed.
    out = []
    for site in SITES:
        alone = []
        for seed in SEEDS:
            left = 1
            for name in SCENARIOS:
                left *= 1 - lost[site, name, seed] / 100
            alone.append(100 * (1 - left))
        pairs = [("all", alone, [lost[site, "all", s] for s in SEEDS])]
        pairs += [(name, [lost[site, name, s] for s in SEEDS],
                   [lost[site, "all", s] - lost[site, f"all but {name}", s] for s in SEEDS])
                  for name in SCENARIOS]
        out += [[site, name, round(mean(a), 3), round(mean(b), 3),
                 *(round(v, 3) for v in paired(a, b))] for name, a, b in pairs]
    write_csv("w16_together.csv", ["site", "scenario", "alone_pct", "within_all_pct",
                                   "difference", "margin"], out)
    crews = []
    for crew in CREWS:
        def cost(case, seed):
            return 100 * (1 - runs[crew, case, seed][0] / runs[crew, "normal", seed][0])
        for name in CREW_PROBLEMS:
            alone = [cost(name, s) for s in SEEDS]
            removed = [cost("all", s) - cost(f"all but {name}", s) for s in SEEDS]
            crews.append([crew, name, round(mean(alone), 3), round(mean(removed), 3),
                          *(round(v, 3) for v in paired(alone, removed)),
                          round(mean([cost("all", s) for s in SEEDS]), 3)])
    write_csv("w16_crews.csv", ["staff", "scenario", "alone_pct", "within_all_pct", "difference",
                                "margin", "all_pct"], crews)
    value = {(r[0], r[1]): r[2:4] for r in out}
    names = sorted(SCENARIOS, key=lambda n: -value["ample", n][1])
    lane_plot("w16_scenarios.svg", "要靠人修的問題，合在一起會放大 · Problems that need people grow together",
              "少掉的產量，人與樁充足 · Share of output lost, ample staff and chargers",
              "占正常產量 · Share of normal output", [LABEL[n] for n in names], "",
              [("單獨發生 alone", "a"), ("在全部之中 within all", "b")], 230,
              lambda label, k: value["ample", names[[LABEL[n] for n in names].index(label)]][k],
              [(v, f"{v}%") for v in range(0, 10, 2)], 9, -.5)


if __name__ == "__main__":
    main()
