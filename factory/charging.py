"""Finite fleet, one shift, FIFO charging. Times in minutes, charge as a 0-1 share."""
from collections import deque
from heapq import heapify, heappop, heappush, heapreplace
from random import Random
from typing import NamedTuple

RUNTIME = 480       # work minutes on a full battery at nominal consumption
FULL_CHARGE = 120   # minutes from 0% to 100%, linear
DOCKING = 5         # per visit, occupies the charger
LOW = .2
# name: (charge target, stagger the first visit by robot number)
STRATEGIES = {"A": (1, False), "B": (.6, False), "C": (1, True)}


# Closer to lithium cells: 20% to 80% in 60 minutes, half as fast above 80%.
FULL_BELOW, SLOW_ABOVE = 100, .8


def charge_minutes(level, target):
    """Minutes on the tapered curve, docking not included."""
    return (max(0., min(target, SLOW_ABOVE) - level) * FULL_BELOW
            + max(0., target - max(level, SLOW_ABOVE)) * 2 * FULL_BELOW)


def charge_after(level, minutes):
    """Level after so many minutes on the tapered curve; it does not stop at 1."""
    fast = max(0., SLOW_ABOVE - level) * FULL_BELOW
    return level + min(minutes, fast) / FULL_BELOW + max(0., minutes - fast) / (2 * FULL_BELOW)


class ChargingShift(NamedTuple):
    waits: list           # queue wait per visit, in arrival order
    longest_queue: int
    waiting: int          # still queued at closing
    work: float           # robot-minutes worked before closing
    closing_charge: float  # fleet mean at closing


def simulate_charging(strategy="A", chargers=210, robots=1000, minutes=1200, seed=42,
                      spread=.1, random_start=False, tapered=False, target=None):
    """Each robot keeps one consumption factor, uniform in 1 +/- spread, all shift.

    tapered: charge on charge_minutes' curve instead of a straight line. target: level at which
    robots leave the charger, instead of the strategy's.
    """
    if (strategy not in STRATEGIES or min(chargers, robots, minutes) < 1
            or not 0 <= spread < 1):
        raise ValueError("Check strategy, chargers, fleet, duration and spread")
    target, staggered = target or STRATEGIES[strategy][0], STRATEGIES[strategy][1]
    if not LOW < target <= 1:
        raise ValueError("Check target")
    rng = Random(seed)
    drain = [rng.uniform(1 - spread, 1 + spread) / RUNTIME for _ in range(robots)]
    levels = [rng.uniform(LOW, 1) if random_start else 1. for _ in range(robots)]
    window = (1 - LOW) * RUNTIME
    visits = []
    work = closing = 0
    for i in range(robots):
        t = (levels[i] - LOW) / drain[i]
        if staggered:
            t = min(t, window * (i + 1) / robots)
        work += min(t, minutes)
        if t <= minutes:
            visits.append((t, i, levels[i] - t * drain[i]))
        else:
            closing += levels[i] - minutes * drain[i]
    heapify(visits)
    free = [0.] * chargers
    queue = deque()       # start times of visits not yet on a charger
    waits, longest = [], 0
    while visits:
        t, i, level = heappop(visits)
        while queue and queue[0] <= t:
            queue.popleft()
        start = max(t, free[0])
        waits.append(start - t)
        if start > t:
            queue.append(start)
            longest = max(longest, len(queue))
        done = start + DOCKING + (charge_minutes(level, target) if tapered
                                  else (target - level) * FULL_CHARGE)
        heapreplace(free, done)
        if done > minutes:
            spent = max(0, minutes - start - DOCKING)
            closing += charge_after(level, spent) if tapered else level + spent / FULL_CHARGE
            continue
        again = done + (target - LOW) / drain[i]
        work += min(again, minutes) - done
        if again <= minutes:
            heappush(visits, (again, i, LOW))
        else:
            closing += target - (minutes - done) * drain[i]
    return ChargingShift(waits, longest, sum(s > minutes for s in queue), work,
                         closing / robots)
