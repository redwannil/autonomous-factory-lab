"""When a whole fleet must run one version: what does the stop cost?

A site of 1,000 robots in fleets of equal size. All robots of a fleet and its server change version
together, so the fleet stops. One tick is a minute. Failures are W22's; robots leave the charger at
80% (W27); there are enough chargers and no map. How to tell a good version from a bad one is not
part of this model.
"""
from collections import deque
from heapq import heapify, heapreplace
from math import exp, log
from random import Random
from typing import NamedTuple

from factory.charging import DOCKING, LOW, RUNTIME, charge_minutes
from factory.recovery import REFLASH
from factory.site import DAY, REAL_RATE, Faults

LEAVE = .8
RUN, PLUG = (LEAVE - LOW) * RUNTIME, DOCKING + charge_minutes(LOW, LEAVE)
INSTALL, FLIP = 10, 2           # minutes: install now, or start the version loaded while charging
LATE = 15                       # a job is late if it is done more than so many minutes after it came


class Switch(NamedTuple):
    start: int = 600             # minute at which the first fleet stops
    together: bool = True        # all fleets at once, or one after the other
    gap: int = 0                 # minutes from the restart of one fleet to the stop of the next
    prepared: bool = False       # new version loaded beforehand, during normal charging
    server: int = 15             # minutes to update a server, before its robots can change
    help: float = .03            # share of robots that need a person to get going again
    aid: int = 5                 # minutes that this takes, W22's walk not included
    broken: float = .01          # share of installs that fail: a person installs by hand


class SwitchRun(NamedTuple):
    jobs: int                    # came
    done: int                    # by closing
    late: int                    # done later than LATE, or not by closing though due
    worst_wait: int              # minutes, of any job done
    stopped: int                 # minutes from the first stop to the last restart
    staff_wait: float            # mean minutes that the robots of a restart wait for a person


def rate(t, busy, swing):
    """Jobs per robot and minute. The day shift is the first half of each day."""
    return busy * (1 + (swing if (t - 1) % DAY < DAY / 2 else -swing))


def simulate_switch(switch=None, *, fleets=10, robots=1000, staff=13, busy=.65, swing=.15, shared=False,
                    minutes=2880, seed=0, faults=Faults()):
    """shared: robots without a job of their own fleet take jobs from the fleet that is most behind."""
    if (robots % fleets or min(fleets, staff, minutes) < 1 or not 0 < busy or not 0 <= swing < 1
            or switch and (min(switch.start, switch.server) < 1 or switch.gap < 0
                           or not 0 <= switch.help <= 1 or not 0 <= switch.broken <= 1)):
        raise ValueError("Check fleets, staff, demand and switch")
    size = robots // fleets
    draw, kind = Random(f"switch-fail-{seed}"), Random(f"switch-kind-{seed}")
    wear, restart = Random(f"switch-battery-{seed}"), Random(f"switch-restart-{seed}")
    run = [RUN / wear.uniform(.9, 1.1) for _ in range(robots)]
    floor = [set() for _ in range(fleets)]       # robots that can work, by fleet
    empty = [0.] * robots                        # minute at which the battery is down to LOW
    events = {}                                  # minute -> [(what, robot)]
    left = [0.] * robots                         # work minutes left while off the floor
    workers = [0] * staff
    heapify(workers)
    halted = [False] * fleets
    owed = [0] * fleets                          # jobs that came and are not done
    part = [0.] * fleets
    came, made = [[0] for _ in range(fleets)], [[0] for _ in range(fleets)]      # totals by minute
    waits, first, last = [], 0, 0
    lead = 1 / faults.cluster

    def at(t, what, robot):
        events.setdefault(t, []).append((what, robot))

    def person(t, length):
        """Minute at which a person is done with it."""
        begin = max(t, workers[0])
        heapreplace(workers, begin + length)
        return begin, begin + length

    def back(robot, t):
        floor[robot // size].add(robot)
        empty[robot] = t + left[robot]
        at(max(t + 1, round(empty[robot])), "low", robot)

    def off(robot, t):
        floor[robot // size].discard(robot)
        left[robot] = max(0., empty[robot] - t)

    def fail(robot, t):
        hard = kind.random() < faults.hardware
        average = faults.long if hard else faults.small
        length = average * exp(kind.gauss(0, log(2) ** .5) - log(2) / 2)
        off(robot, t)
        at(person(t, faults.respond + max(1, round(length)))[1], "back", robot)

    for r in range(robots):
        point = wear.random() * (run[r] + PLUG)
        left[r] = run[r]
        if point < run[r]:
            left[r] = run[r] - point
            back(r, 0)
        else:
            at(max(1, round(run[r] + PLUG - point)), "charged", r)

    order = deque(range(fleets))
    stops = {}                                   # minute -> fleets that stop
    if switch:
        stops[switch.start] = list(order) if switch.together else [order.popleft()]
        first = switch.start
    held = {}                                    # robot of a halted fleet that got ready meanwhile

    for t in range(1, minutes + 1):
        for f in stops.pop(t, ()):
            halted[f] = True
            for r in sorted(floor[f]):
                off(r, t)
                held[r] = True
            stop = switch.server + (FLIP if switch.prepared else INSTALL)
            at(t + stop, "restart", f)
        for what, r in events.pop(t, ()):
            if what == "restart":
                f, halted[r] = r, False
                last = t - first
                for q in range(f * size, (f + 1) * size):
                    if not held.pop(q, False):
                        continue                 # at the charger or in repair, where it changes too
                    u = restart.random()
                    if u < switch.broken + switch.help:
                        length = REFLASH if u < switch.broken else faults.respond + switch.aid
                        begin, end = person(t, length)
                        waits.append(begin - t)
                        at(end, "back", q)
                    else:
                        back(q, t)
                if not switch.together and order:
                    stops.setdefault(t + 1 + switch.gap, []).append(order.popleft())
            elif what == "low":
                if r in floor[r // size] and empty[r] <= t + .5:
                    floor[r // size].discard(r)
                    at(t + round(PLUG), "charged", r)
            else:
                if what == "charged":
                    left[r] = run[r]
                if halted[r // size]:
                    held[r] = True
                else:
                    back(r, t)
        free = []
        for f in range(fleets):
            part[f] += size * rate(t, busy, swing)
            new = int(part[f])
            part[f] -= new
            owed[f] += new
            came[f].append(came[f][-1] + new)
            work = min(owed[f], len(floor[f]))
            owed[f] -= work
            made[f].append(made[f][-1] + work)
            free.append(len(floor[f]) - work)
        if shared:
            spare = sum(free)
            while spare and max(owed):
                f = max(range(fleets), key=owed.__getitem__)
                others = sorted(owed)[-2] if fleets > 1 else 0
                take = min(spare, owed[f], max(1, owed[f] - others))
                owed[f] -= take
                made[f][-1] += take
                spare -= take
        for f in range(fleets):
            work = made[f][-1] - made[f][-2]
            failures = sum(draw.random() < REAL_RATE * lead for _ in range(min(work, len(floor[f]))))
            for _ in range(failures):
                others = int(log(1 - draw.random()) / log(1 - lead)) if lead < 1 else 0
                for r in draw.sample(sorted(floor[f]), min(1 + others, len(floor[f]))):
                    fail(r, t)

    late = worst = 0
    for f in range(fleets):
        done = 0
        for t in range(1, minutes + 1):
            total, before = came[f][t], came[f][t - 1]
            while done <= minutes and made[f][done] < total:
                done += 1
                if done > minutes:
                    break
            if done - t > LATE and t + LATE <= minutes:
                in_time = made[f][t + LATE]
                late += total - max(before, min(total, in_time))
            if done <= minutes and total > before:
                worst = max(worst, done - t)
    return SwitchRun(sum(c[-1] for c in came), sum(m[-1] for m in made), late, worst, last,
                     sum(waits) / len(waits) if waits else 0.)
