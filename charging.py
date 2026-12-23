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


class ChargingShift(NamedTuple):
    waits: list           # queue wait per visit, in arrival order
    longest_queue: int
    waiting: int          # still queued at closing
    work: float           # robot-minutes worked before closing
    closing_charge: float  # fleet mean at closing


def simulate_charging(strategy="A", chargers=210, robots=1000, minutes=1200, seed=42,
                      spread=.1, random_start=False):
    """Each robot keeps one consumption factor, uniform in 1 +/- spread, all shift."""
    if (strategy not in STRATEGIES or min(chargers, robots, minutes) < 1
            or not 0 <= spread < 1):
        raise ValueError("Check strategy, chargers, fleet, duration and spread")
    target, staggered = STRATEGIES[strategy]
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
        done = start + DOCKING + (target - level) * FULL_CHARGE
        heapreplace(free, done)
        if done > minutes:
            closing += level + max(0, minutes - start - DOCKING) / FULL_CHARGE
            continue
        again = done + (target - LOW) / drain[i]
        work += min(again, minutes) - done
        if again <= minutes:
            heappush(visits, (again, i, LOW))
        else:
            closing += target - (minutes - done) * drain[i]
    return ChargingShift(waits, longest, sum(s > minutes for s in queue), work,
                         closing / robots)
