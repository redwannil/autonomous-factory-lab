"""Finite fleet, one shift, FIFO human intervention. Times in minutes."""
from heapq import heapify, heapreplace
from math import ceil
from random import Random
from typing import NamedTuple

REPAIR = 10


class Shift(NamedTuple):
    attempts: int
    failures: int
    waits: list       # queue wait of every human intervention, in arrival order
    waiting: int      # at closing: requested a human, repair not started
    in_repair: int    # at closing: repair started, not finished
    recovering: int   # at closing: autonomous recovery still running

    @property
    def successes(self):
        return self.attempts - self.failures

    @property
    def mean_wait(self):
        return sum(self.waits) / max(1, len(self.waits))


def percentile(values, percent):
    """Nearest-rank percentile (integer percent); 0 for an empty list."""
    ordered = sorted(values)
    return ordered[max(1, ceil(percent * len(ordered) / 100)) - 1] if ordered else 0


def simulate_shift(robots=1000, staff=10, failure=.001, minutes=1200, seed=42,
                   recovery=0, recovery_minutes=2):
    """Run one shift. `recovery` is the share of failures cleared without a human.

    With recovery > 0 every failure first spends `recovery_minutes` on the
    autonomous attempt; unsuccessful ones then join the human queue.
    """
    if (min(robots, staff, minutes) < 1 or not 0 <= failure <= 1
            or not 0 <= recovery <= 1 or recovery_minutes < 0):
        raise ValueError("Check fleet, staff, duration, probability and recovery")
    rng = Random(seed)
    # Separate stream, so recovery never changes the failure draw sequence.
    recovery_rng = Random(f"recovery-{seed}")
    workers = [0] * staff
    # Each active robot completes one attempt per minute.
    events = [1] * robots
    heapify(events)
    failures = attempts = waiting = in_repair = recovering = 0
    waits = []
    while events[0] <= minutes:
        t = events[0]
        attempts += 1
        if rng.random() < failure:
            failures += 1
            recovered = False
            if recovery:
                t += recovery_minutes
                recovered = recovery_rng.random() < recovery
                recovering += t > minutes
            if not recovered:
                # The recovery delay is constant, so requests stay in FIFO order.
                start = max(t, workers[0])
                waits.append(start - t)
                waiting += t <= minutes < start
                in_repair += start <= minutes < start + REPAIR
                t = start + REPAIR
                heapreplace(workers, t)
        heapreplace(events, t + 1)
    return Shift(attempts, failures, waits, waiting, in_repair, recovering)


def simulate(robots=1000, staff=10, failure=.001, minutes=1200, seed=42):
    shift = simulate_shift(robots, staff, failure, minutes, seed)
    return shift.successes, shift.failures, round(shift.mean_wait, 2)


if __name__ == "__main__":
    print("staff,successes,failures,mean_wait_min")
    for count in (8, 10, 12):
        print(count, *simulate(staff=count), sep=",")
