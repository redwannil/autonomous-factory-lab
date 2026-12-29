"""A site of 1,000 robots: W1's failures and crew, W2's charging, W5-W6's updates, and new faults.

There is no map: traffic, and failed robots that block others (W12), are left out. One tick is a
minute. With every limit off this is W1 without an update, W5 and W6 with one.
"""
from collections import deque
from heapq import heapify, heapreplace
from math import ceil, exp, log
from random import Random
from typing import NamedTuple

from factory.charging import DOCKING, FULL_CHARGE, LOW, RUNTIME, charge_after, charge_minutes
from factory.gap import binomial
from factory.ota import ALPHA, START, UPDATE, looks_worse
from factory.recovery import FALLBACK, OUTAGE, REFLASH, ROLLBACK
from factory.reliability import REPAIR

# U1 everyone at once. U2 batches on a timetable with checks (W5's C). U3 each robot at its next
# charge, no checks. U4 as U3 in batches with checks: robots already on a charger when a batch
# opens, in order of their number, then whoever plugs in next. U5 as U4, but the
# robots of each batch are chosen beforehand. U6 as U5, but compares with robots still on the old
# version at the same time (W8's side by side) instead of the nominal rate. U7 as U6, and goes on
# checking every WATCH minutes after the rollout, against the site before the update. U8 as U7, but
# HELD robots chosen beforehand keep the old version for good; the last batch and all later checks
# compare with them only.
STRATEGIES = ("none", "U1", "U2", "U3", "U4", "U5", "U6", "U7", "U8")
AT_CHARGE = ("U3", "U4", "U5", "U6", "U7", "U8")
SIDE_BY_SIDE = ("U6", "U7", "U8")
HELD = 30
WATCH = 120
BUFFER = 15           # minutes of work a robot holds when it loses its connection
AREAS = 10            # areas that lose their connection as a whole
CONFLICT = 2          # minutes lost when a job was also given to another robot
FALSE_STOP = .05      # chance per minute that a robot with a nervous sensor stops for that minute
BLIND = 5             # failure rate multiplier of a robot with a blind sensor
DAY = 1440            # the site opens at minute 0 with the day; nights are the second 12 hours
CHARGER_REPAIR = 240  # minutes until a broken charger works again
PART = 240            # minutes until a missing part arrives
OLDEST = .2           # share of robots that count as old, by the same age as their batteries
HAZARD = 120          # minutes of dust, spills or heat in one area
HAZARD_RATE = 20      # failure rate multiplier there
BUG = 20              # failure rate multiplier of the new version on the hardware it does not suit
LATE = 720            # minutes after its installation that a late bug appears
BUSY = .7             # jobs per robot and minute on average when demand is limited
STATES = ("working", "waiting_for_staff", "in_repair", "updating", "charging", "charger_queue",
          "offline", "conflict", "false_stop", "waiting_for_part", "idle")


class Limits(NamedTuple):
    """What can go wrong. The defaults switch everything off."""
    charging: bool = False
    aging: float = 0.         # batteries keep between 1 - aging and all of their capacity
    sensors: float = 0.       # share of robots with a bad sensor, half nervous and half blind
    conflicts: float = 0.     # share of jobs given to two robots
    install_fail: float = 0.
    rollback_fail: float = 0.
    offline: float = 0.       # share of time each robot is without connection by itself
    area_offline: float = 0.  # share of time each area is without connection
    server_cuts: int = 0      # times the whole site loses its connection for OUTAGE minutes
    chargers_out: float = 0.  # share of time each charger is broken
    power_cut: int = 0        # minutes that all chargers stop, once at a random moment
    night_staff: float = 0.   # share of the crew that is away at night
    parts: float = 0.         # share of repairs that first wait for a part
    old: float = 1.           # failure rate multiplier of the oldest robots
    hazard: float = 0.        # share of time each area is hazardous
    variant: float = 0.       # share of robots on which the new version fails BUG times as often
    late: float = 1.          # failure rate multiplier of the new version once LATE has passed
    swing: float = 0.         # demand by day BUSY * (1 + swing), at night BUSY * (1 - swing)


NORMAL = Limits(True, .3, .02, .005, .01, .01, .05, OUTAGE / (AREAS * DAY))
# W16's further scenarios, on top of NORMAL. The two bugs are in a new version only.
MORE = {"server_cuts": 1, "chargers_out": .05, "power_cut": 60, "night_staff": .5, "parts": .1,
        "old": 3., "hazard": HAZARD / (AREAS * DAY)}
BUGS = {"variant": .1, "late": 5.}


class Faults(NamedTuple):
    """Failures closer to published measurements (docs/references/fulltext-reliability.md).

    Without it every repair takes REPAIR minutes and failures are independent. The failure rate
    counts all failures, those that come in clusters included.
    """
    hardware: float = 1 / 11    # share of failures: one per 200 h against one small stop per 20 h
    small: float = 5.           # mean minutes to clear a small stop
    long: float = 60.           # mean minutes of a hardware repair
    varied: bool = True         # lognormal with standard deviation equal to the mean, or fixed
    cluster: float = 2.         # robots of one area that fail together, on average
    respond: int = 2            # minutes until a person reaches the robot
    gap: int = 2                # minutes that robots and areas are without connection


REAL_RATE = 1 / 1200 + 1 / 12000    # failures per minute of work with the default Faults


class Bug(NamedTuple):
    """What is wrong with the new version, instead of new_failure or Limits.variant and late."""
    ratio: float = 2.           # its failure rate over the old one's
    onset: int = 0              # minutes after its installation that this begins
    share: float = 1.           # robots affected, chosen at random


class Plan(NamedTuple):
    """U9: replaces U8's batches and tests by one test for the rollout and all time after it.

    The test is ter Schure et al.'s anytime-valid logrank test (2011.06931), with a fresh start every
    WATCH minutes for faults that appear late. Each failure is compared with the robots at work in
    the same area, old robots and others apart. A version no worse than the old is ever stopped with
    a chance of at most alpha, if failures are independent.
    """
    batches: tuple = (100, 300, 500)
    held: int = 30              # keep the old version for good
    alpha: float = ALPHA
    observe: int = 60           # jobs per robot of a batch before the next batch opens
    incidents: bool = True      # failures in one area and minute count as one, picked at random


class Extra(NamedTuple):
    """People called in to help the crew. They take over the queue in its order."""
    people: int = 13
    delay: int = 60             # minutes from the call until they start
    queue: int = 0              # called when so many robots wait for a person; 0: when an update stops
    stay: int = 480             # minutes; they may be called again afterwards


class Floor(NamedTuple):
    """Robots that stop on the floor hold up the others of their area. Measured with incident.py.

    share: pairs (robots standing, output left per working robot), a straight line in between. Those
    that wait for a person or a part, are offline or install away from a charger stand in the way.
    tow: the crew first takes the robot away, CLEAR minutes after someone is free for it.
    """
    share: tuple
    tow: bool = False

    def left(self, standing):
        for (a, x), (b, y) in zip(self.share, self.share[1:]):
            if standing <= b:
                return x + (y - x) * (standing - a) / (b - a)
        return self.share[-1][1]


# W26's curves, results/w26_curves.csv: about 80 robots of an area at work.
ON_SITE = Floor((
    (0, 1), (0.05, 0.996), (0.47, 0.969), (1.08, 0.931), (2.2, 0.876), (4.19, 0.796), (8.04, 0.681),
    (12.35, 0.548), (18.66, 0.359), (25.8, 0.24), (35.2, 0.143), (47.34, 0.118), (64.77, 0.109)))
TOW = Floor((
    (0, 1), (0.06, 0.997), (0.44, 0.981), (1.06, 0.961), (2.1, 0.923), (4.17, 0.86), (7.85, 0.746),
    (12.29, 0.586), (18.76, 0.41), (25.68, 0.241), (35.15, 0.157), (47.62, 0.108), (64.94, 0.085)), True)
CLEAR = 4                       # minutes to reach a robot and take it off the floor
IN_THE_WAY = ("repair", "part", "offline", "install", "rollback", "fallback")


class Evidence:
    """Evidence that the new version fails more often. Never reset."""
    RATIOS = (1.5, 2, 3, 5, 10)

    def __init__(self):
        self.runs, self.level = [], 1.

    def start(self):
        """At the order and then regularly. The weights 1/2, 1/6, 1/12 ... add up to at most 1."""
        k = len(self.runs) + 1
        self.runs.append([1 / (k * (k + 1) * len(self.RATIOS))] * len(self.RATIOS))

    def failure(self, new, share):
        """One failure, on the new version or not, when it had this share of comparable robots."""
        factors = [(ratio if new else 1) / (1 + (ratio - 1) * share) for ratio in self.RATIOS]
        self.runs = [[e * f for e, f in zip(run, factors)] for run in self.runs]
        self.level = sum(map(sum, self.runs))


class SiteRun(NamedTuple):
    attempts: int
    failures: int
    waits: list          # queue wait per human job
    waiting: int         # at closing: human job not started
    in_repair: int       # at closing: human job started, not finished
    exposed: int         # robots that ever started installing the new version
    stop_batch: int
    stop_minute: int
    reflashes: int
    on_new: int          # robots on the new version at closing
    updated_at: int      # minute when 95% first ran the new version, 0 if never
    hourly: tuple        # successes per hour
    used: dict           # robot-minutes by STATES

    @property
    def successes(self):
        return self.attempts - self.failures


def outages(rng, share, minutes, length=OUTAGE):
    """Starts of gaps of this length in something that is lost for this share of the time."""
    starts, mean = [], length * (1 - share) / share
    # Between two outages the time is exponential; the first may already be under way.
    t = -rng.random() * length if rng.random() < share else -log(1 - rng.random()) * mean
    while t < minutes:
        starts.append(max(1, ceil(t)))
        t += length - log(1 - rng.random()) * mean
    return starts


def worse_than(new, old, alpha=ALPHA):
    """Whether so many failures on the new version would be rarer than alpha at equal rates.

    new and old are (jobs, failures). Given all failures, each falls on the new version in
    proportion to its jobs.
    """
    total, share = new[1] + old[1], new[0] / max(1, new[0] + old[0])
    if not new[1] or not 0 < share < 1:
        return False
    return sum(binomial(total, k, share) for k in range(new[1], total + 1)) < alpha


def at_night(t):
    return t % DAY >= DAY / 2


def simulate_site(strategy="none", new_failure=.001, limits=Limits(), design="R1", *,
                  trial=(30, 100), observe=120, robots=1000, staff=12, chargers=240, failure=.001,
                  buffer=BUFFER, minutes=2880, start=START, seed=42, nominal=None,
                  trace=None, newcomers=False, faults=None,
                  bug=None, plan=None, extra=None, visits=None,
                  floor=None, leave=None):
    """design: R1 single system, R2 dual, as in W6. Outages stop a robot after buffer minutes.

    nominal: failure rate that U2, U4 and U5 take for the old version; failure if not given.
    trace: a list that receives the number of robots on the new version at the end of each hour.
    faults: a Faults to replace W1's failures. Only hardware repairs can then lack a part.
    bug: a Bug of the new version. plan: a Plan, with strategy U8, makes it U9.
    floor: a Floor. Robots that it holds up count as idle.
    leave: robots leave the charger at this level, on W22's curve that is slower above 80%. If not
    given they charge fully on W2's straight line.
    extra: an Extra crew. Not together with fewer staff at night. visits: a list that receives the
    minutes at which it comes and goes.
    newcomers: U4 passes over robots that were on a charger before their batch opened.
    """
    checks = strategy in ("U2", "U4", "U5", *SIDE_BY_SIDE)
    held = plan.held if plan else HELD if strategy == "U8" else 0    # the last ones, at random
    if plan:
        trial, observe = plan.batches, plan.observe
    batches = [] if strategy == "none" else [*trial, robots - held] if checks else [robots]
    shares = (failure, new_failure, *limits[2:6], limits.night_staff, limits.parts, limits.variant,
              limits.swing)
    if (strategy not in STRATEGIES or design not in ("R1", "R2")
            or min(robots, staff, chargers, minutes, observe, start) < 1 or buffer < 0
            or not all(0 <= p <= 1 for p in shares)
            or not all(0 <= p < 1 for p in (limits.aging, limits.offline, limits.area_offline,
                                              limits.chargers_out, limits.hazard))
            or min(limits.old, limits.late) < 1 or min(limits.server_cuts, limits.power_cut) < 0
            or not limits.charging and (limits.aging or limits.chargers_out or limits.power_cut)
            or strategy in AT_CHARGE and not limits.charging
            or any(a >= b for a, b in zip([0, *batches], batches))):
        raise ValueError("Check strategy, design, limits, batches, fleet, staff and duration")
    if faults and (not 0 <= faults.hardware <= 1 or min(faults.small, faults.long) <= 0
                   or faults.cluster < 1 or faults.respond < 0 or faults.gap < 1):
        raise ValueError("Check faults")
    if (plan and (strategy != "U8" or not 0 < plan.alpha < 1 or plan.held < 1)
            or bug and (bug.ratio < 1 or bug.onset < 0 or not 0 < bug.share <= 1)):
        raise ValueError("Check bug and plan")
    if extra and (min(extra.people, extra.stay) < 1 or min(extra.delay, extra.queue) < 0
                  or limits.night_staff):
        raise ValueError("Check extra")
    if leave is not None and not (limits.charging and LOW < leave <= 1):
        raise ValueError("Check leave")
    draw = Random(seed).random
    # Separate streams, so that switching one limit never changes the draws of another.
    fault = Random(f"fault-{seed}").random
    nervous_draw = Random(f"nervous-{seed}").random
    clash = Random(f"conflict-{seed}").random

    bad = Random(f"sensor-{seed}").sample(range(robots), round(robots * limits.sensors))
    nervous, blind = sorted(bad[::2]), set(bad[1::2])
    rates = (failure, new_failure, min(1, failure * BLIND), min(1, new_failure * BLIND))
    lead = 1 / faults.cluster if faults else 1   # share of failures that are the first of a cluster
    rates = tuple(rate * lead for rate in rates)
    kinds, crowd = Random(f"kind-{seed}"), Random(f"cluster-{seed}")
    gap, length_of = faults.gap if faults else OUTAGE, {}

    active = [[], [], [], []]            # robots attempting this minute, by kind: see kind()
    version = [0] * robots               # what the robot runs
    want = [0] * robots                  # last instruction the robot knows
    target = [0] * robots                # what the server wants
    told = [0] * robots                  # minute of that instruction
    up = [True] * robots                 # working, or back next minute
    inside = [False] * robots            # in one of the active lists
    job = [None] * robots                # why it is down
    gave_up = [False] * robots           # failed install: stays on the old version
    started = [False] * robots
    stamp = [0] * robots                 # orders same-minute returns exactly as ota.py does
    clock = 0
    back, done, low = {}, {}, {}
    state, since = ["working"] * robots, [0] * robots
    used = dict.fromkeys(STATES, 0)
    hourly = [0] * ceil(minutes / 60)
    workers = [0] * staff
    waits = []
    attempts = failures = waiting = in_repair = reflashes = 0
    stop_batch = stop_minute = updated_at = on_new = 0
    seen = [0, 0]                        # jobs and failures, new version since the batch opened
    control = [0, 0]                     # the same for robots still on the old version
    before = [0, 0]                      # the same for the site before the update
    batch, check_at = 0, None
    quota, cleared = 0, False            # places left in the open batch; every check passed

    # Batteries: fuel is the number of work minutes left before LOW.
    full, fuel, refill, capacity = ([0.] * robots for _ in range(4))
    active_from = [0] * robots
    reach = 1 if leave is None else (leave - LOW) / (1 - LOW)    # share of full that a charge restores
    line, free, plugged = deque(), chargers, {}   # plugged: robot -> minute it began to charge

    # Connections: dark_until and dark_from describe the robot's latest outage.
    dark_from, dark_until = [0] * robots, [0] * robots
    lost, strand, contact = {}, {}, {}
    for r in range(robots) if limits.offline else ():
        for t in outages(Random(f"link-{seed}-{r}"), limits.offline, minutes, gap):
            lost.setdefault(t, []).append((r, gap))
    for a in range(AREAS) if limits.area_offline else ():
        for t in outages(Random(f"area-{seed}-{a}"), limits.area_offline, minutes, gap):
            lost.setdefault(t, []).extend((r, gap) for r in range(a, robots, AREAS))

    cuts = Random(f"server-{seed}")
    for _ in range(limits.server_cuts):
        lost.setdefault(cuts.randint(1, minutes), []).extend((r, OUTAGE) for r in range(robots))

    # Failures beyond the usual rate come from their own stream, for these robots only.
    ages = Random(f"age-{seed}")
    age = [ages.random() for _ in range(robots)]
    old = set(sorted(range(robots), key=age.__getitem__)[round(robots * (1 - OLDEST)):]
              if limits.old > 1 else ())
    unsuited = set(Random(f"variant-{seed}").sample(range(robots), round(robots * limits.variant)))
    hazards = {}
    for a in range(AREAS) if limits.hazard else ():
        for t in outages(Random(f"hazard-{seed}-{a}"), limits.hazard, minutes, HAZARD):
            for m in range(t, min(t + HAZARD, minutes + 1)):
                hazards.setdefault(m, set()).add(a)
    more = Random(f"more-{seed}").random
    part = Random(f"part-{seed}").random
    installed = [0] * robots
    affected = set(Random(f"bug-{seed}").sample(range(robots), round(robots * bug.share)) if bug else ())
    new_bug = limits.late > 1 or bool(unsuited) or bool(affected)
    evidence, pick = Evidence(), Random(f"pick-{seed}")
    by_age = set(sorted(range(robots), key=age.__getitem__)[round(robots * (1 - OLDEST)):])

    def added(robot, t):
        """Failure rate on top of the usual one."""
        rate = failure * (limits.old - 1) if robot in old else 0
        if robot % AREAS in hazards.get(t, ()):
            rate += failure * (HAZARD_RATE - 1)
        if version[robot]:
            if robot in unsuited:
                rate += new_failure * (BUG - 1)
            if limits.late > 1 and t - installed[robot] > LATE:
                rate += new_failure * (limits.late - 1)
            if robot in affected and t - installed[robot] > bug.onset:
                rate += new_failure * (bug.ratio - 1)
        return rate * lead

    def weigh(hits, t):
        """Compare the versions of these robots, which failed this minute, with those at work."""
        if plan.incidents:
            by_area = {}
            for robot in sorted(hits):
                by_area.setdefault(robot % AREAS, []).append(robot)
            hits = [pick.choice(group) for group in by_area.values()]
        def like(robot):
            return robot % AREAS, robot in by_age
        present = {}
        for robot in at_work:
            if dark_until[robot] <= t:
                present.setdefault(like(robot), []).append(version[robot])
        for robot in hits:
            if dark_until[robot] <= t:
                group = present[like(robot)]
                evidence.failure(version[robot], sum(group) / len(group))

    def repair(robot, t, again=False):
        """A person mends the robot, unless a part is missing."""
        if not faults:
            if not again and limits.parts and part() < limits.parts:
                go_down(robot, "part", "waiting_for_part", t, t + PART)
            else:
                call_human(robot, "repair", t, REPAIR)
            return
        if not again:
            hard = kinds.random() < faults.hardware
            mean = faults.long if hard else faults.small
            took = mean * exp(kinds.gauss(0, log(2) ** .5) - log(2) / 2) if faults.varied else mean
            length_of[robot] = faults.respond + max(1, round(took))
            if hard and limits.parts and part() < limits.parts:
                go_down(robot, "part", "waiting_for_part", t, t + PART)
                return
        call_human(robot, "repair", t, length_of[robot])

    down, held_up = set(), Random(f"floor-{seed}").random      # down: robots standing on the floor

    away = round(staff * limits.night_staff)     # the first so many of the crew work days only

    def next_human(t):
        """The person who can begin first, and when."""
        def begin(k):
            at = max(t, workers[k])
            return ceil((at + 1) / DAY) * DAY if k < away and at_night(at) else at
        k = min(range(staff), key=lambda k: (begin(k), k))
        return k, begin(k)

    # Chargers: broken ones leave the count of free ones, below zero while still in use.
    broken, mended = {}, {}
    for c in range(chargers) if limits.chargers_out else ():
        for t in outages(Random(f"charger-{seed}-{c}"), limits.chargers_out, minutes, CHARGER_REPAIR):
            broken[t] = broken.get(t, 0) + 1
            mended[t + CHARGER_REPAIR] = mended.get(t + CHARGER_REPAIR, 0) + 1
    dead_from = Random(f"power-{seed}").randint(1, minutes) if limits.power_cut else minutes + 1
    paused = {}                                  # robot -> minutes its charge was held up
    rest_draw = Random(f"rest-{seed}")
    backlog = 0.

    def tally(k, t):
        """Where jobs of robots of this kind are counted for the next check, if anywhere."""
        if k % 2:
            return seen if checks and batch and (check_at is None or t > check_at - observe) else None
        if strategy in SIDE_BY_SIDE:
            return control if batch else before
        return None

    def heard(k, t, members):
        """How many of these robots count for the next check: connected, and fit to compare."""
        if held and k % 2 == 0 and batch == len(batches):
            members = [r for r in members if r >= robots - held]
        return sum(dark_until[r] <= t for r in members) if lost or contact else len(members)

    def kind(robot):
        return version[robot] + 2 * (robot in blind)

    def enter(robot, new, t):
        used[state[robot]] += max(0, min(t, minutes) - min(since[robot], minutes))
        state[robot], since[robot] = new, t

    def tick(robot):
        nonlocal clock
        clock += 1
        stamp[robot] = clock

    def go_down(robot, reason, new_state, t, finish=None):
        if inside[robot]:
            inside[robot] = False
            fuel[robot] -= t - active_from[robot] + 1
        up[robot], job[robot] = False, reason
        if floor:
            (down.add if reason in IN_THE_WAY else down.discard)(robot)
        enter(robot, new_state, t)
        if finish is not None:
            done.setdefault(finish, []).append(robot)

    calls = {}                                   # robot -> [asked, length, begin], in order of asking
    come = go = None                             # minutes at which the extra crew comes and goes

    def crew(t, people):
        """From now on so many people: everything that has not begun is planned again."""
        nonlocal waiting, in_repair
        for robot in [r for r, (_, length, begin) in calls.items() if begin + length <= t]:
            del calls[robot]
        ends = sorted(begin + length for _, length, begin in calls.values() if begin <= t)[:people]
        workers[:] = ends + [t] * (people - len(ends))
        heapify(workers)
        for robot, call in calls.items():
            asked, length, before_ = call
            if before_ <= t:
                continue
            begin = max(t, workers[0])
            heapreplace(workers, begin + length)
            if begin == before_:
                continue
            waits[waits_at[robot]] = begin - asked
            waiting += (begin > minutes) - (before_ > minutes)
            in_repair += ((begin <= minutes < begin + length)
                          - (before_ <= minutes < before_ + length))
            used["waiting_for_staff"] += min(begin, minutes) - min(before_, minutes)
            since[robot] = call[2] = begin
            done[before_ + length].remove(robot)
            done.setdefault(begin + length, []).append(robot)

    waits_at = {}

    def call_human(robot, reason, t, length):
        nonlocal waiting, in_repair
        if away:
            k, begin = next_human(t)
            workers[k] = begin + length
        else:
            begin = max(t, workers[0])
            heapreplace(workers, begin + length)
        waits.append(begin - t)
        if extra:
            calls.pop(robot, None)
            calls[robot], waits_at[robot] = [t, length, begin], len(waits) - 1
        waiting += begin > minutes
        in_repair += begin <= minutes < begin + length
        tick(robot)
        go_down(robot, reason, "waiting_for_staff", t, begin + length)
        enter(robot, "in_repair", begin)

    def reconcile(robot, t):
        """A free robot starts the change it was told to make, if any."""
        if want[robot] == version[robot] or want[robot] and strategy in AT_CHARGE:
            return False
        if want[robot]:
            started[robot] = started[robot] or t < minutes
            go_down(robot, "install", "updating", t, t + UPDATE)
        else:
            go_down(robot, "rollback", "updating", t, t + ROLLBACK[design])
        return True

    def instruct(robot, t, value):
        tick(robot)
        want[robot] = value and not gave_up[robot]
        told[robot] = t
        if robot in plugged and want[robot] > version[robot]:
            started[robot] = started[robot] or t < minutes
        if up[robot]:
            reconcile(robot, t)

    def offer(robot, t):
        """U3, U4: a connected robot on a charger takes a place in the open batch."""
        nonlocal quota
        if quota and strategy in ("U3", "U4") and not target[robot] and dark_until[robot] <= t:
            quota -= 1
            target[robot] = 1
            instruct(robot, t, 1)

    def roll_back(t):
        nonlocal quota
        quota = 0
        for robot in range(robots):
            if target[robot]:
                target[robot] = 0
                if dark_until[robot] <= t:
                    instruct(robot, t, 0)

    def switch(robot, value):
        nonlocal on_new
        on_new += value - version[robot]
        version[robot] = value
        installed[robot] = minute

    def finish_charge(robot, t):
        """True once the battery is full and any change made on the charger is over."""
        nonlocal free, reflashes
        begun = plugged[robot]
        if held := paused.pop(robot, 0):
            done.setdefault(t + held, []).append(robot)
            return False
        change = want[robot] != version[robot]
        if change:
            ready = max(begun, told[robot]) + (UPDATE if want[robot] else ROLLBACK[design])
            if ready > t:
                done.setdefault(ready, []).append(robot)
                return False
        del plugged[robot]
        free += 1
        fuel[robot] = full[robot] * reach
        if change:
            chance = limits.install_fail if want[robot] else limits.rollback_fail
            if chance and fault() < chance:
                if want[robot]:
                    gave_up[robot], want[robot] = True, 0
                if design == "R1" or version[robot]:
                    reflashes += 1
                    call_human(robot, "reflash", t, REFLASH)
                    return False
            else:
                switch(robot, int(want[robot]))
        return True

    def release(robot, t):
        """The robot is free again: update, charge, wait for a connection, or work."""
        job[robot] = None
        down.discard(robot)
        if reconcile(robot, t):
            return
        if limits.charging and fuel[robot] <= 0:
            line.append(robot)
            go_down(robot, "charge", "charger_queue", t)
        elif dark_until[robot] > t >= dark_from[robot] + buffer:
            go_down(robot, "offline", "offline", t)
        else:
            up[robot] = True
            enter(robot, "working", t)
            back.setdefault(t + 1, []).append(robot)

    def plug_in(t):
        nonlocal free
        while line and free > 0 and not dead_from <= t < dead_from + limits.power_cut:
            robot = line.popleft()
            free -= 1
            plugged[robot] = t
            enter(robot, "charging", t)
            share = max(0., fuel[robot]) / full[robot]
            wait = max(1, round((DOCKING if t else 0) + (
                refill[robot] * (1 - share) if leave is None
                else capacity[robot] * charge_minutes(LOW + (1 - LOW) * share, leave))))
            done.setdefault(t + wait, []).append(robot)
            offer(robot, t)
            if want[robot] > version[robot]:
                started[robot] = started[robot] or t < minutes

    if limits.charging:
        # Every robot starts at a random point of its own cycle of work and charging.
        wear = Random(f"battery-{seed}")
        for r in range(robots):
            capacity[r] = 1 - limits.aging * age[r]
            full[r] = (1 - LOW) * RUNTIME * capacity[r] / wear.uniform(.9, 1.1)
            refill[r] = (1 - LOW) * FULL_CHARGE * capacity[r]
            work, plug = full[r] * reach, (
                refill[r] if leave is None else capacity[r] * charge_minutes(LOW, leave))
            at = wear.random() * (work + DOCKING + plug)
            if at < work:
                fuel[r] = work - at
            elif leave is None:
                fuel[r] = full[r] * max(0., at - work - DOCKING) / plug
            else:
                level = charge_after(LOW, max(0., at - work - DOCKING) / capacity[r])
                fuel[r] = full[r] * (level - LOW) / (1 - LOW)
            if at >= work:
                line.append(r)
                go_down(r, "charge", "charger_queue", 0)
        free -= broken.pop(1, 0)
        plug_in(0)
    back[1] = [r for r in range(robots) if up[r]]
    minute = idle_minutes = 0
    skip = int(log(1 - clash()) / log(1 - limits.conflicts)) if 0 < limits.conflicts < 1 else 0

    for t in range(1, minutes + 1):
        minute = t
        for robot in sorted(back.pop(t, ()), key=stamp.__getitem__):
            if up[robot] and not inside[robot]:
                active[kind(robot)].append(robot)
                inside[robot], active_from[robot] = True, t
                if limits.charging:
                    low.setdefault(t + max(1, ceil(fuel[robot])) - 1, []).append(robot)

        resting = set()                          # no job for them this minute
        if limits.swing:
            backlog += robots * BUSY * (1 + (-1 if at_night(t - 1) else 1) * limits.swing)
            present = [r for group in active for r in group]
            if len(present) > int(backlog):
                resting = set(rest_draw.sample(present, len(present) - int(backlog)))
            backlog -= len(present) - len(resting)

        if down:                                 # so much of the others' work is lost to traffic
            standing = [0] * AREAS
            for robot in down:
                if not (floor.tow and state[robot] == "in_repair" and since[robot] + CLEAR <= t):
                    standing[robot % AREAS] += 1
            left = [floor.left(n) for n in standing]
            for group in active:
                for robot in group:
                    share = left[robot % AREAS]
                    if share < 1 and held_up() >= share:
                        resting.add(robot)

        # A minute lost before the attempt: false stops and jobs that someone else already did.
        aside = []
        if nervous:
            aside = [(r, "false_stop", t) for r in nervous
                     if inside[r] and nervous_draw() < FALSE_STOP]
        if limits.conflicts:
            present = sum(map(len, active))
            taken = {r for r, *_ in aside}
            while skip < present:
                k = skip
                for group in active:
                    if k < len(group):
                        break
                    k -= len(group)
                if group[k] not in taken and group[k] not in resting:
                    aside.append((group[k], "conflict", t + CONFLICT - 1))
                skip += 1 + (int(log(1 - clash()) / log(1 - limits.conflicts))
                             if limits.conflicts < 1 else 0)
            skip -= present
        for robot, why, finish in aside:
            active[kind(robot)].remove(robot)
            go_down(robot, why, why, t - 1, finish)
            fuel[robot] -= finish - t + 1        # it moves about all the same
            if why == "false_stop":
                resting.discard(robot)

        failed, good = [], 0
        changed = False
        if resting:                              # they keep their place, but do not attempt
            idle_minutes += len(resting)
            everyone = active
            active = [[r for r in group if r not in resting] for group in active]
        for k, (group, rate) in enumerate(zip(active, rates)):
            hits = [(u, i) for i in range(len(group)) if (u := draw()) < rate]
            attempts += len(group)
            good += len(group) - len(hits)
            count = tally(k, t)
            if count is not None:
                count[0] += heard(k, t, group)
                count[1] += heard(k, t, [group[i] for _, i in hits])
            failed += [(u / rate, group[i]) for u, i in hits]
            for _, i in reversed(hits):
                group[i] = group[-1]
                group.pop()
        if old or t in hazards or new_bug and on_new:
            for k, group in enumerate(active):
                for robot in group:              # none of these has failed yet this minute
                    rate = added(robot, t)
                    if rate and (u := more()) < rate:
                        good -= 1
                        failed.append((u / rate, robot))
                        changed = True
                        count = tally(k, t)
                        if count is not None:
                            count[1] += heard(k, t, [robot])
        if lead < 1 and failed:                 # others of the same area fail with them
            hit = {robot for _, robot in failed}
            for place, robot in sorted(failed):
                others = int(log(1 - crowd.random()) / log(1 - lead))
                near = [(k, r) for k, group in enumerate(active) for r in group
                        if r % AREAS == robot % AREAS and r not in hit] if others else ()
                for k, other in crowd.sample(near, min(others, len(near))) if near else ():
                    hit.add(other)
                    failed.append((place, other))
                    good -= 1
                    changed = True
                    count = tally(k, t)
                    if count is not None:
                        count[1] += heard(k, t, [other])
        if plan and batch and not stop_batch:
            if (t - start) % WATCH == 0:
                evidence.start()
            if failed and on_new:
                hit = {robot for _, robot in failed}
                at_work = hit.union(*active)
                weigh(hit, t)
        if resting:
            active, changed = everyone, True
        hourly[(t - 1) // 60] += good
        for _, robot in sorted(failed):
            failures += 1
            repair(robot, t)

        for robot in done.pop(t, ()):
            reason = job[robot]
            if reason == "part":
                repair(robot, t, again=True)
                continue
            if reason == "charge":
                if not finish_charge(robot, t):
                    continue
            elif reason == "install":
                if limits.install_fail and fault() < limits.install_fail:
                    gave_up[robot], want[robot] = True, 0
                    if design == "R1":
                        reflashes += 1
                        call_human(robot, "reflash", t, REFLASH)
                    else:
                        go_down(robot, "fallback", "updating", t, t + FALLBACK)
                    continue
                switch(robot, 1)
            elif reason == "rollback":
                if limits.rollback_fail and fault() < limits.rollback_fail:
                    reflashes += 1
                    call_human(robot, "reflash", t, REFLASH)
                    continue
                switch(robot, 0)
            elif reason == "reflash":
                switch(robot, 0)
            release(robot, t)

        for robot, length in lost.pop(t, ()):
            if dark_until[robot] < t:
                dark_from[robot] = t
            dark_until[robot] = max(dark_until[robot], t + length)
            strand.setdefault(t + buffer, []).append(robot)
            contact.setdefault(t + length, []).append(robot)
        for robot in contact.pop(t, ()):
            if dark_until[robot] == t:
                if want[robot] != target[robot]:
                    instruct(robot, t, target[robot])
                    changed = True
                if job[robot] == "offline":
                    release(robot, t)
                elif robot in plugged:
                    offer(robot, t)
        for robot in strand.pop(t, ()):
            if up[robot] and dark_until[robot] > t >= dark_from[robot] + buffer:
                go_down(robot, "offline", "offline", t)
                changed = True
        for robot in low.pop(t, ()):
            if inside[robot] and fuel[robot] - (t - active_from[robot] + 1) <= 0:
                line.append(robot)
                go_down(robot, "charge", "charger_queue", t)
                changed = True

        order = t == start
        if check_at == t or (strategy in AT_CHARGE and checks and batch and not stop_batch
                             and not cleared
                             and seen[0] >= batches[batch - 1] * observe):
            check_at = None
            if (False if plan else worse_than(seen, control) if strategy in SIDE_BY_SIDE
                    else looks_worse(*seen, failure if nominal is None else nominal)):
                stop_batch, stop_minute = batch, t
                roll_back(t)
                changed, batch = True, len(batches)
            elif batch < len(batches):
                order = True
            else:
                cleared, watch_from, seen, control = True, t, [0, 0], [0, 0]
        elif plan and batch and not stop_batch and evidence.level >= 1 / plan.alpha:
            stop_batch, stop_minute = batch + cleared, t
            roll_back(t)
            changed, batch = True, len(batches)
        elif strategy in ("U7", "U8") and not plan and cleared and not stop_batch and (t - watch_from) % WATCH == 0:
            # Many looks, so each may raise a false alarm only a share of ALPHA.
            if worse_than(seen, control if held else before, ALPHA * WATCH / DAY):
                stop_batch, stop_minute = len(batches) + 1, t
                roll_back(t)
                changed = True
            seen, control = [0, 0], [0, 0]
        if order and batch < len(batches):
            first, last = batches[batch - 1] if batch else 0, batches[batch]
            batch += 1
            if plan and batch == 1:
                evidence.start()
            seen, control = [0, 0], [0, 0]
            if strategy in ("U3", "U4"):
                quota += last - first
                for robot in () if newcomers else sorted(plugged):
                    offer(robot, t)
            else:
                for robot in range(first, last):
                    target[robot] = 1
                    if dark_until[robot] <= t:
                        instruct(robot, t, 1)
                if strategy == "U2":
                    check_at = t + UPDATE + observe
            changed = True
        if extra:
            if go == t:
                crew(t, staff)
                go = None
            if come == t:
                crew(t, staff + extra.people)
                come, go = None, t + extra.stay
                if visits is not None:
                    visits.append((t, min(go, minutes)))
            elif come is None and go is None and (
                    stop_minute == t if not extra.queue
                    else sum(begin > t for *_, begin in calls.values()) >= extra.queue):
                come = t + max(1, extra.delay)
        if t == dead_from:
            for robot in plugged:
                paused[robot] = paused.get(robot, 0) + limits.power_cut
        free += mended.pop(t, 0) - broken.pop(t + 1, 0)
        plug_in(t)
        if not updated_at and on_new >= .95 * robots:
            updated_at = t
        if changed:
            active = [[r for r in group if up[r]] for group in active]
        if trace is not None and (t % 60 == 0 or t == minutes):
            trace.append(on_new)
    for robot in range(robots):
        enter(robot, None, minutes)
    used["working"] -= idle_minutes
    used["idle"] = idle_minutes
    return SiteRun(attempts, failures, waits, waiting, in_repair, sum(started), stop_batch,
                   stop_minute, reflashes, on_new, updated_at, tuple(hourly), used)
