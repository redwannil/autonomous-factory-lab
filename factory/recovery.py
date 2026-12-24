"""W5's gated rollout with failing installs, failing rollbacks and lost connections."""
from heapq import heapreplace
from random import Random
from typing import NamedTuple

from factory.ota import START, UPDATE, looks_worse
from factory.reliability import REPAIR

REFLASH = 30         # human minutes to restore a dead robot to the old version
FALLBACK = 5         # dual system: minutes to return by itself after a failed install
OUTAGE = 60          # minutes without connection
CONFIRM = 10         # R3: minutes after a batch's check before an unconfirmed robot reverts
ROLLBACK = {"R1": UPDATE, "R2": 2, "R3": 2}


class RecoveryShift(NamedTuple):
    attempts: int
    failures: int
    waits: list          # queue wait per human job, repairs and reflashes
    waiting: int         # at closing: human job not started
    in_repair: int       # at closing: human job started, not finished
    exposed: int         # robots that ever started installing the new version
    stop_batch: int
    stop_minute: int
    reflashes: int       # robots that needed a human to restore them
    self_reverts: int    # R3 robots that rolled back without being told
    on_new: int          # robots on the new version at closing
    unrecovered: int     # after a stop: robots not yet back on the old version at closing
    recovery: int        # minutes from the stop to the last return to the old version

    @property
    def successes(self):
        return self.attempts - self.failures

    @property
    def human_minutes(self):
        return self.failures * REPAIR + self.reflashes * REFLASH


def simulate_recovery(design="R1", new_failure=.005, install_fail=0., rollback_fail=0.,
                      offline=0., trial=(30, 100), observe=120, robots=1000, staff=10,
                      failure=.001, minutes=1200, seed=42, start=START):
    """R1: single system. R2: dual system. R3: dual system that needs confirmation."""
    batches = [*trial, robots]
    if (design not in ROLLBACK or min(robots, staff, minutes, observe, start) < 1
            or not all(0 <= p <= 1 for p in (failure, new_failure, install_fail,
                                             rollback_fail, offline))
            or any(a >= b for a, b in zip([0, *batches], batches))):
        raise ValueError("Check design, batches, fleet, staff, duration and probabilities")
    draw = Random(seed).random
    # Separate streams, so faults never change the attempt draws.
    fault = Random(f"fault-{seed}").random
    link = Random(f"link-{seed}").random
    rates = (failure, new_failure)

    active = [list(range(robots)), []]   # robots attempting this minute, by version
    version = [0] * robots               # what the robot runs
    want = [0] * robots                  # last instruction the robot knows
    target = [0] * robots                # what the server wants
    up = [True] * robots                 # working, or back next minute
    job = [None] * robots                # why it is down: repair, install, fallback, ...
    gave_up = [False] * robots           # failed install: stays on the old version
    confirmed = [False] * robots
    passed = [False] * robots            # server: this robot's batch passed its check
    dark_until = [0] * robots
    stamp = [0] * robots                 # orders same-minute returns exactly as ota.py does
    clock = 0
    back, done, contact, deadline = {}, {}, {}, {}
    workers = [0] * staff
    waits = []
    started = [False] * robots
    attempts = failures = waiting = in_repair = reflashes = self_reverts = 0
    stop_batch = stop_minute = last_return = 0
    window = [[0, 0] for _ in range(robots)] if offline else None
    seen = [0, 0]
    batch, check_at = 0, None

    def tick(robot):
        nonlocal clock
        clock += 1
        stamp[robot] = clock

    def go_down(robot, reason, finish):
        up[robot], job[robot] = False, reason
        done.setdefault(finish, []).append(robot)

    def call_human(robot, reason, t, length):
        nonlocal waiting, in_repair
        begin = max(t, workers[0])
        waits.append(begin - t)
        waiting += begin > minutes
        in_repair += begin <= minutes < begin + length
        heapreplace(workers, begin + length)
        tick(robot)
        go_down(robot, reason, begin + length)

    def reconcile(robot, t):
        """A free robot starts the change it was told to make, if any."""
        if want[robot] == version[robot]:
            return False
        if want[robot]:
            started[robot] = started[robot] or t < minutes
            go_down(robot, "install", t + UPDATE)
        else:
            go_down(robot, "rollback", t + ROLLBACK[design])
        return True

    def instruct(robot, t, value):
        tick(robot)
        want[robot] = value and not gave_up[robot]
        if up[robot]:
            reconcile(robot, t)

    def lose_links(t):
        for robot in range(robots):
            if link() < offline:
                dark_until[robot] = t + OUTAGE
                contact.setdefault(t + OUTAGE, []).append(robot)

    for t in range(1, minutes + 1):
        for robot in sorted(back.pop(t, ()), key=stamp.__getitem__):
            if up[robot]:
                active[version[robot]].append(robot)
        failed = []
        for v in (0, 1):
            group, rate = active[v], rates[v]
            hits = [(u, i) for i in range(len(group)) if (u := draw()) < rate]
            attempts += len(group)
            if v and check_at is not None and t > check_at - observe:
                seen[0] += len(group)
                seen[1] += len(hits)
                if window:
                    for robot in group:
                        window[robot][0] += 1
                    for _, i in hits:
                        window[group[i]][1] += 1
            failed += [(u / rate, group[i]) for u, i in hits]
            for _, i in reversed(hits):
                group[i] = group[-1]
                group.pop()
        for _, robot in sorted(failed):
            failures += 1
            call_human(robot, "repair", t, REPAIR)

        changed = False
        for robot in done.pop(t, ()):
            reason = job[robot]
            if reason == "install":
                if install_fail and fault() < install_fail:
                    gave_up[robot], want[robot] = True, 0
                    if design == "R1":
                        reflashes += 1
                        call_human(robot, "reflash", t, REFLASH)
                    else:
                        go_down(robot, "fallback", t + FALLBACK)
                    continue
                version[robot] = 1
            elif reason == "rollback":
                if rollback_fail and fault() < rollback_fail:
                    reflashes += 1
                    call_human(robot, "reflash", t, REFLASH)
                    continue
                version[robot] = 0
            elif reason == "reflash":
                version[robot] = 0
            if stop_minute and reason in ("rollback", "reflash", "fallback"):
                last_return = t
            job[robot] = None
            if not reconcile(robot, t):
                up[robot] = True
                back.setdefault(t + 1, []).append(robot)

        for robot in contact.pop(t, ()):
            if dark_until[robot] == t:
                confirmed[robot] = confirmed[robot] or passed[robot]
                if want[robot] != target[robot]:
                    instruct(robot, t, target[robot])
                    changed = True
        for robot in deadline.pop(t, ()):
            if want[robot] and not confirmed[robot]:
                self_reverts += started[robot]
                instruct(robot, t, 0)
                changed = True

        order = t == start
        if t == check_at:
            check_at = None
            lose_links(t)
            if window:                       # unreachable robots cannot report
                heard = [window[r] for r in range(batches[batch - 1]) if dark_until[r] <= t]
                seen = [sum(w[0] for w in heard), sum(w[1] for w in heard)]
            members = range(batches[batch - 2] if batch > 1 else 0, batches[batch - 1])
            if design == "R3":
                deadline[t + CONFIRM] = members
            if looks_worse(*seen, failure):
                stop_batch, stop_minute = batch, t
                for robot in range(batches[batch - 1]):
                    target[robot] = 0
                    if dark_until[robot] <= t:
                        instruct(robot, t, 0)
                changed, batch = True, len(batches)
            else:
                order = True
                for robot in members:
                    passed[robot] = True
                    confirmed[robot] = dark_until[robot] <= t
        elif order:
            lose_links(t)
        if order and batch < len(batches):
            for robot in range(batches[batch - 1] if batch else 0, batches[batch]):
                target[robot] = 1
                if dark_until[robot] <= t:
                    instruct(robot, t, 1)
            changed = True
            batch += 1
            seen = [0, 0]
            if window:
                window = [[0, 0] for _ in range(robots)]
            check_at = t + UPDATE + observe
        if changed:
            active = [[r for r in group if up[r]] for group in active]

    unrecovered = sum(version[r] or job[r] in ("install", "rollback", "reflash", "fallback")
                      for r in range(robots)) if stop_minute else 0
    recovery = (minutes if unrecovered else last_return) - stop_minute if stop_minute else 0
    return RecoveryShift(attempts, failures, waits, waiting, in_repair, sum(started),
                         stop_batch, stop_minute, reflashes, self_reverts, sum(version),
                         unrecovered, max(0, recovery))
