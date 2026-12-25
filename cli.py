"""Run any model with chosen parameters: python3 cli.py staffing --staff 11 --seeds 0-9.

Prints one CSV row per seed, rounded like the files in results/.
"""
import argparse
import csv
import sys

from factory.charging import simulate_charging
from factory.line import STATIONS, simulate_line
from factory.reliability import percentile, simulate_shift


def staffing_row(seed, robots=1000, staff=10, failure_pct=.1, minutes=1200,
                 recovery_pct=0, recovery_minutes=2):
    s = simulate_shift(robots, staff, failure_pct / 100, minutes, seed,
                       recovery_pct / 100, recovery_minutes)
    return {"seed": seed, "successes": s.successes, "failures": s.failures,
            "interventions": len(s.waits), "mean_wait_min": round(s.mean_wait, 2),
            "p95_incident_wait_min": round(percentile(s.waits, 95), 2),
            "waiting_at_close": s.waiting, "in_repair_at_close": s.in_repair,
            "recovering_at_close": s.recovering}


def charging_row(seed, strategy="A", chargers=210, robots=1000, minutes=1200,
                 spread_pct=10, start="full"):
    s = simulate_charging(strategy, chargers, robots, minutes, seed, spread_pct / 100,
                          start == "random")
    return {"seed": seed, "visits": len(s.waits),
            "mean_wait_min": round(sum(s.waits) / max(1, len(s.waits)), 2),
            "p95_visit_wait_min": round(percentile(s.waits, 95), 2),
            "longest_queue": s.longest_queue, "waiting_at_close": s.waiting,
            "work_robot_min": round(s.work),
            "closing_charge_pct": round(100 * s.closing_charge, 2)}


def line_row(seed, robots=12, variation="medium", stations=STATIONS, minutes=1200):
    warmup = 120
    s = simulate_line(robots, variation, stations, minutes, warmup, seed)
    row = {"seed": seed, "jobs": s.jobs,
           "per_hour": round(s.jobs / ((minutes - warmup) / 60), 2),
           "mean_lap_min": round(sum(s.laps) / max(1, len(s.laps)), 2)}
    for i, share in enumerate(s.utilization, 1):
        row[f"utilization_pct_s{i}"] = round(100 * share, 1)
    for i, queue in enumerate(s.queues, 1):
        row[f"mean_queue_s{i}"] = round(queue, 2)
    return row


def seed_range(text):
    first, _, last = text.partition("-")
    seeds = range(int(first), int(last or first) + 1)
    if not seeds:
        raise ValueError
    return seeds


def station_list(text):
    """1x1,4x3 means 1 minute on 1 machine, then 4 minutes on 3 machines."""
    pairs = [part.split("x") for part in text.split(",")]
    return tuple((float(minutes), int(machines)) for minutes, machines in pairs)


def parser():
    top = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    models = top.add_subparsers(dest="model", required=True)
    staffing = models.add_parser("staffing", help="W1 human intervention queue")
    staffing.add_argument("--robots", type=int, default=1000)
    staffing.add_argument("--staff", type=int, default=10)
    staffing.add_argument("--failure-pct", type=float, default=.1)
    staffing.add_argument("--recovery-pct", type=float, default=0)
    staffing.add_argument("--recovery-minutes", type=float, default=2)
    staffing.set_defaults(row=staffing_row)
    charging = models.add_parser("charging", help="W2 charging demand")
    charging.add_argument("--robots", type=int, default=1000)
    charging.add_argument("--strategy", choices="ABC", default="A")
    charging.add_argument("--chargers", type=int, default=210)
    charging.add_argument("--start", choices=("full", "random"), default="full")
    charging.add_argument("--spread-pct", type=float, default=10)
    charging.set_defaults(row=charging_row)
    line = models.add_parser("line", help="W3 workstation bottleneck")
    line.add_argument("--robots", type=int, default=12)
    line.add_argument("--variation", choices=("none", "medium", "high"), default="medium")
    line.add_argument("--stations", type=station_list, default=STATIONS,
                      help="minutes x machines per station, e.g. 1x1,4x3,2x2,1x1")
    line.set_defaults(row=line_row)
    for model in (staffing, charging, line):
        model.add_argument("--minutes", type=int, default=1200)
        model.add_argument("--seeds", type=seed_range, default=range(42, 43),
                           help="one seed or an inclusive range such as 0-9")
    return top


def main(argv=None):
    top = parser()
    options = vars(top.parse_args(argv))
    row, seeds = options.pop("row"), options.pop("seeds")
    del options["model"]
    try:
        rows = [row(seed, **options) for seed in seeds]
    except ValueError as error:
        top.error(str(error))
    writer = csv.DictWriter(sys.stdout, rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    main()
