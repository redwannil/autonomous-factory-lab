"""Regenerate results/w15_* for E60: python3 -m experiments.w15_site (about 15 seconds).

Each limit of factory/site.py alone against what a formula expects. Failures are off, except where
they are what is counted, so that nothing else takes a robot's time.
"""
from multiprocessing import Pool

from experiments.w01_staffing import write_csv
from factory.charging import DOCKING, FULL_CHARGE, LOW, RUNTIME
from factory.ota import START
from factory.site import (BLIND, BUFFER, CONFLICT, FALSE_STOP, NORMAL, OUTAGE, Limits,
                          simulate_site)

SEEDS = range(30)
STEPS = 200


def charging_share(aging):
    """Mean share of time on a charger, over consumption and capacity."""
    total = 0
    for i in range(STEPS):
        for j in range(STEPS if aging else 1):
            capacity = 1 - aging * (j + .5) / STEPS if aging else 1
            work = (1 - LOW) * RUNTIME * capacity / (.9 + .2 * (i + .5) / STEPS)
            charge = DOCKING + (1 - LOW) * FULL_CHARGE * capacity
            total += charge / (work + charge)
    return 100 * total / STEPS / (STEPS if aging else 1)


def share(state):
    return lambda run: 100 * run.used[state] / sum(run.used.values())


def failure_rate(run):
    return 100 * run.failures / run.attempts


def first_time_failures(run):
    return 100 * run.reflashes / run.exposed


def stopped(offline):
    """Work stops once the buffer is used up; overlapping outages are rare enough to ignore."""
    return 100 * offline * (1 - BUFFER / OUTAGE)


# name: (limits, other settings, what is measured, what a formula expects)
CHECKS = {
    "charging": (Limits(charging=True), {"failure": 0, "chargers": 1000}, share("charging"),
                 charging_share(0)),
    "aging": (Limits(charging=True, aging=NORMAL.aging), {"failure": 0, "chargers": 1000},
              share("charging"), charging_share(NORMAL.aging)),
    "false stops": (Limits(sensors=NORMAL.sensors), {"failure": 0}, share("false_stop"),
                    100 * NORMAL.sensors / 2 * FALSE_STOP),
    "blind sensors": (Limits(sensors=NORMAL.sensors), {"staff": 100}, failure_rate,
                      .1 * (1 + NORMAL.sensors / 2 * (BLIND - 1))),
    "conflicts": (Limits(conflicts=NORMAL.conflicts), {"failure": 0}, share("conflict"),
                  100 * CONFLICT * NORMAL.conflicts / (1 + (CONFLICT - 1) * NORMAL.conflicts)),
    "lost links": (Limits(offline=NORMAL.offline), {"failure": 0}, share("offline"),
                   stopped(NORMAL.offline)),
    "lost areas": (Limits(area_offline=NORMAL.area_offline), {"failure": 0}, share("offline"),
                   stopped(NORMAL.area_offline)),
    "failed installs": (Limits(install_fail=NORMAL.install_fail),
                        {"strategy": "U1", "failure": 0, "new_failure": 0, "minutes": START + 1000},
                        first_time_failures, 100 * NORMAL.install_fail),
}


def run(job):
    name, seed = job
    limits, settings, measure, _ = CHECKS[name]
    return measure(simulate_site(limits=limits, seed=seed, **settings))


def main():
    jobs = [(name, seed) for name in CHECKS for seed in SEEDS]
    with Pool() as pool:
        values = dict(zip(jobs, pool.map(run, jobs)))
    rows = []
    for name, (*_, expected) in CHECKS.items():
        v = [values[name, seed] for seed in SEEDS]
        mean = sum(v) / len(v)
        margin = 1.96 * (sum((x - mean) ** 2 for x in v) / (len(v) - 1) / len(v)) ** .5
        rows.append([name, len(v), round(expected, 4), round(mean, 4), round(margin, 4),
                     "yes" if abs(mean - expected) <= 2 * margin else "no"])
    write_csv("w15_checks.csv", ["limit", "shifts", "expected_pct", "simulated_pct", "margin_pct",
                                 "agrees"], rows)


if __name__ == "__main__":
    main()
