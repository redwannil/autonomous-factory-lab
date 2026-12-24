"""Two vendors on W9's floor, sharing or not sharing jobs and traffic information."""
from random import Random

from fleet import SIZE, TICKS, assign, make_jobs, simulate_fleet

MODES = ("separate", "overflow", "shared")
HELP = 300            # ticks for a person to reach a ring across vendors (10 min, as W1's repair)


def vendor(robot):
    return robot % 2                # half each; W9's starting cells are random


def vendor_jobs(robots, load, share, seed, ticks=TICKS, size=SIZE):
    """W9's jobs, each contracted to vendor 0 with probability `share`."""
    if not 0 <= share <= 1:
        raise ValueError("Share must be between 0 and 1")
    draw = Random(f"vendor-{seed}")
    return [(*job, int(draw.random() >= share)) for job in make_jobs(robots, load, seed, ticks, size)]


def own_first(rule, waiting, idle, distance, draw):
    """W9's rule among jobs and robots of the same vendor. None if no vendor has both."""
    free = {vendor(r) for r in idle}
    jobs = [j for j, job in enumerate(waiting) if job[3] in free]
    if not jobs:
        return None
    if rule == "pair":
        _, job, robot = min((distance(cell, waiting[j][1]), j, r) for j in jobs
                            for r, cell in idle.items() if vendor(r) == waiting[j][3])
        return job, robot
    job = jobs[0]
    own = {r: c for r, c in idle.items() if vendor(r) == waiting[job][3]}
    return job, assign(rule, [waiting[job]], own, distance, draw)[1]


def own_then_lend(rule, waiting, idle, distance, draw):
    """Lending starts only when no vendor can serve its own jobs any more."""
    return own_first(rule, waiting, idle, distance, draw) or assign(rule, waiting, idle, distance, draw)


DISPATCH = {"separate": own_first, "overflow": own_then_lend, "shared": assign}


def simulate_interop(mode, robots, load, share=.5, seed=0, shared_traffic=True, rule="pair",
                     help_ticks=HELP, **options):
    """Returns W9's Fleet, a list of (job, wait) and the number of jobs done by the other vendor.

    job[3] is the vendor a job was given to.

    Without shared traffic each vendor still clears its own rings, but a ring with robots of
    both waits for a person.
    """
    if mode not in MODES or help_ticks < 0:
        raise ValueError("Check mode and help time")

    def delay(ring):
        return help_ticks if len({vendor(r) for r in ring}) > 1 else 0

    log, lent = [], 0
    size, ticks = options.get("size", SIZE), options.get("ticks", TICKS)

    def dispatch(rule, waiting, idle, distance, draw):
        nonlocal lent
        chosen = DISPATCH[mode](rule, waiting, idle, distance, draw)
        if chosen is not None:
            lent += waiting[chosen[0]][3] != vendor(chosen[1])
        return chosen

    jobs = options.pop("jobs", None) or vendor_jobs(robots, load, share, seed, ticks, size)
    fleet = simulate_fleet(rule, robots, jobs=jobs, seed=seed, release=True, dispatch=dispatch,
                           delay=None if shared_traffic else delay, log=log, **options)
    return fleet, log, lent
