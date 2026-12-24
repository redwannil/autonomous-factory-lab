"""Over-the-air update during one shift of the W1 fleet. Times in whole minutes."""
from heapq import heapreplace
from math import exp
from random import Random
from typing import NamedTuple

from factory.reliability import REPAIR

UPDATE = 10          # minutes offline for an update or a rollback; always succeeds
START = 120          # minute the first batch is told to update
ALPHA = .01          # stop when this many failures would be rarer than 1% on the old version
STRATEGIES = ("none", "A", "B", "C")


class OtaShift(NamedTuple):
    attempts: int
    failures: int
    waits: list          # queue wait per human intervention
    waiting: int         # at closing: repair not started
    in_repair: int       # at closing: repair started, not finished
    exposed: int         # robots that ever started installing the new version
    stop_batch: int      # batch whose check stopped the rollout, 0 if none
    stop_minute: int     # 0 if never stopped

    @property
    def successes(self):
        return self.attempts - self.failures


def poisson_tail(mean, count):
    """P(X >= count) for a Poisson count."""
    term = exp(-mean)
    below = 0.
    for k in range(count):
        below += term
        term *= mean / (k + 1)
    return max(0., 1 - below)


def looks_worse(attempts, failures, old_failure):
    return failures > 0 and poisson_tail(attempts * old_failure, failures) < ALPHA


def simulate_ota(strategy="C", new_failure=.005, trial=(10, 100), observe=60, robots=1000,
                 staff=10, failure=.001, minutes=1200, seed=42):
    """none: no update. A: everyone at once. B: batches on a timetable. C: B plus checks.

    `trial` holds cumulative batch sizes before the final, full-fleet batch.
    """
    batches = [] if strategy == "none" else [robots] if strategy == "A" else [*trial, robots]
    if (strategy not in STRATEGIES or min(robots, staff, minutes, observe) < 1
            or not 0 <= failure <= 1 or not 0 <= new_failure <= 1
            or any(a >= b for a, b in zip([0, *batches], batches))):
        raise ValueError("Check strategy, batches, fleet, staff, duration and probabilities")
    draw = Random(seed).random
    rates = (failure, new_failure)
    active = [list(range(robots)), []]       # robots attempting this minute, by version
    version = [0] * robots
    ready = [1] * robots                     # next attempt minute of robots that are down
    returning = {}                           # minute -> robots due back
    installing = [None] * robots             # start minute of the new version's install
    workers = [0] * staff
    waits = []
    attempts = failures = waiting = in_repair = 0
    stop_batch = stop_minute = 0
    seen = [0, 0]                            # new-version attempts and failures this window
    batch, order_at, check_at = 0, START, None

    def send_back(robot, minute):
        ready[robot] = minute
        returning.setdefault(minute, []).append(robot)

    for t in range(1, minutes + 1):
        for robot in returning.pop(t, ()):
            if ready[robot] == t:            # otherwise rescheduled by an update
                ready[robot] = 0             # a cancelled install can list it twice
                active[version[robot]].append(robot)
        failed = []
        for v in (0, 1):
            group, rate = active[v], rates[v]
            hits = [(u, i) for i in range(len(group)) if (u := draw()) < rate]
            attempts += len(group)
            if v and check_at is not None and t > check_at - observe:
                seen[0] += len(group)
                seen[1] += len(hits)
            # u / rate is uniform for either version, so same-minute order is fair.
            failed += [(u / rate, group[i]) for u, i in hits]
            for _, i in reversed(hits):
                group[i] = group[-1]
                group.pop()
        for _, robot in sorted(failed):
            failures += 1
            start = max(t, workers[0])
            waits.append(start - t)
            waiting += start > minutes
            in_repair += start <= minutes < start + REPAIR
            heapreplace(workers, start + REPAIR)
            send_back(robot, start + REPAIR + 1)

        if t == check_at:
            check_at = None
            if strategy == "C" and looks_worse(*seen, failure):
                stop_batch, stop_minute = batch, t
                batch = len(batches)
                for robot in range(robots):
                    if not version[robot]:
                        continue
                    version[robot] = 0
                    if installing[robot] > t:      # still in repair: cancel the install
                        installing[robot] = None
                        send_back(robot, ready[robot] - UPDATE)
                    else:
                        send_back(robot, max(t + 1, ready[robot]) + UPDATE)
                active[1] = []
            else:
                order_at = t
        if t == order_at and batch < len(batches):
            for robot in range(batches[batch - 1] if batch else 0, batches[batch]):
                version[robot] = 1
                # Robots being repaired or queueing update once repaired.
                back = max(t + 1, ready[robot])
                installing[robot] = back - 1
                send_back(robot, back + UPDATE)
            active[0] = [r for r in active[0] if not version[r]]
            batch += 1
            seen = [0, 0]
            check_at = t + UPDATE + observe
    exposed = sum(start is not None and start < minutes for start in installing)
    return OtaShift(attempts, failures, waits, waiting, in_repair, exposed,
                    stop_batch, stop_minute)
