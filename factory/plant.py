"""One floor with W9's traffic, W1's failures and staff, and W2's charging together."""
from collections import deque
from random import Random
from typing import NamedTuple

from factory.charging import DOCKING, FULL_CHARGE, LOW, RUNTIME
from factory.fleet import (CHECK, HANDLE, SIZE, TICKS, WARMUP, closest, draw_job, rings, roads, routes,
                   travel)
from factory.reliability import REPAIR

MINUTE = 30           # ticks
FAILURE = .001        # per job, W1's rate per attempt; half at pickup, half at drop-off
NOTICE = 15           # ticks from a failure to its alarm (30 s, W11)
WALK = 2 * MINUTE     # a person's way to the robot
MOVE = 1 * MINUTE     # taking a failed robot off the floor
POOL = 50             # jobs always waiting, as in W9
CLEAR = ("on_site", "move_first")
USES = ("working", "blocked", "to_charger", "charging", "charger_queue", "returning",
        "waiting_for_staff", "in_repair")


class Plant(NamedTuple):
    done: int             # jobs dropped off after warm-up
    failures: int         # after warm-up
    used: dict            # robot-ticks after warm-up by USES
    staff_busy: int       # person-ticks after warm-up, walking included
    lowest_charge: float  # of any robot on the floor


def doors(size=SIZE):
    """Two cells on the left edge through which robots leave the floor and come back."""
    return (size // 4) * size, (size * 3 // 4) * size


def simulate_plant(robots, staff=None, chargers=None, clear="on_site", seed=0, *, failure=FAILURE,
                   handling=HANDLE,
                   repair=REPAIR, walk=WALK, runtime=RUNTIME, ticks=TICKS, warmup=WARMUP, size=SIZE,
                   trace=None, levels=None):
    """staff=None: nothing fails. chargers=None: batteries last for ever. Both None is W9.

    A robot goes to charge when it finishes a job at LOW or below. Rings of blocked robots are
    released as in W9. handling and walk are in ticks, repair and runtime in minutes.
    """
    if (clear not in CLEAR or not 0 < robots <= size * size or not 0 <= warmup < ticks
            or min(handling, repair, walk, runtime) < 1
            or (staff is not None and staff < 1) or (chargers is not None and chargers < 1)):
        raise ValueError("Check fleet, staff, chargers and clearing")
    more, chance = Random(f"jobs-{seed}"), Random(f"failures-{seed}")
    battery = Random(f"battery-{seed}")
    out, away, gates = roads(size), travel(size), doors(size)
    position = Random(f"starts-{seed}").sample(range(size * size), robots)
    drain = [0.] * robots
    level = [1.] * robots
    outside = []                                         # charging or queueing when the shift starts
    if chargers is not None:
        # W2's spread, and a random point of each robot's own cycle of work, queueing and charging.
        # With too few chargers the queue is there from the start, as it would be in the long run.
        for r in range(robots):
            drain[r] = battery.uniform(.9, 1.1) / (runtime * MINUTE)
            work, charge = (1 - LOW) / drain[r], (DOCKING + (1 - LOW) * FULL_CHARGE) * MINUTE
            queue = max(0., robots * charge / chargers - work - charge)
            at = battery.random() * (work + queue + charge)
            if levels is not None:
                level[r] = levels[r]
            elif at < work:
                level[r] = 1 - at * drain[r]
            else:
                level[r] = min(1., LOW + max(0., at - work - queue - DOCKING * MINUTE) / (FULL_CHARGE * MINUTE))
                outside.append(r)
    state = ["idle"] * robots
    owner = {c: r for r, c in enumerate(position)}
    for r in outside:
        del owner[position[r]]
        position[r] = None
    exit_gate = [gates[r % 2] for r in range(robots)]
    idle = {r: c for r, c in enumerate(position) if c is not None}
    target, task, loaded = {}, [None] * robots, [False] * robots
    going_out = set()                                    # travelling to a gate, not to a job
    fixed = set()                                        # repaired outside, not yet back at work
    until = {}                                           # tick -> robots whose timed step ends
    patience = [0] * robots
    waiting = []
    charger_queue, free_chargers = deque(), chargers or 0
    repair_queue, free_staff = deque(), staff or 0
    entering = {g: deque() for g in gates}
    since = [0] * robots                                 # tick the current state began
    used = dict.fromkeys(USES, 0)
    use = {"idle": "working", "travel": "working", "handle": "working", "out": "to_charger",
           "charge": "charging", "queue": "charger_queue", "enter": "returning",
           "failed": "waiting_for_staff", "walk": "waiting_for_staff", "clear": "waiting_for_staff",
           "repair": "in_repair"}
    done = failures = staff_busy = blocked = blocked_out = 0
    lowest = 1.

    def become(r, new, now):
        nonlocal lowest
        spent = now - since[r]
        if state[r] in ("idle", "travel", "handle", "out"):
            level[r] -= spent * drain[r]
            lowest = min(lowest, level[r])
        used[use[state[r]]] += max(0, now - max(since[r], warmup))
        state[r], since[r] = new, now

    def later(r, tick):
        until.setdefault(tick, []).append(r)

    def handle(r, now):
        """At a job cell: work, unless the robot fails here."""
        nonlocal failures
        target.pop(r, None)
        if r in fixed:                                   # the step it failed at now succeeds
            fixed.discard(r)
            fails = False
        else:
            fails = staff is not None and chance.random() < failure / 2
        if fails:
            failures += now > warmup
            become(r, "failed", now)
            later(r, now + NOTICE)
        else:
            become(r, "handle", now)
            later(r, now + handling)

    def leave(r):
        del owner[position[r]]
        position[r] = None

    def arrive(r, now):
        if r not in going_out:
            return handle(r, now)
        going_out.discard(r)
        exit_gate[r] = target.pop(r)
        leave(r)
        become(r, "queue", now)
        charger_queue.append(r)

    def start_travel(r, goal, now):
        become(r, "out" if r in going_out else "travel", now)
        target[r] = goal
        if position[r] == goal:
            arrive(r, now)

    def finished_job(r, now):
        """Idle on the floor, or on the way to a charger."""
        if level[r] - (now - since[r]) * drain[r] <= LOW:
            going_out.add(r)
            start_travel(r, min(gates, key=lambda g: (away[position[r]][g], g)), now)
        else:
            become(r, "idle", now)
            idle[r] = position[r]

    def step_ends(r, now):
        nonlocal done, free_staff, staff_busy, free_chargers
        if state[r] == "handle":
            if loaded[r]:
                loaded[r], task[r] = False, None
                done += now > warmup
                finished_job(r, now)
            else:
                loaded[r] = True
                start_travel(r, task[r][1], now)
        elif state[r] == "failed":                       # noticed
            repair_queue.append(r)
        elif state[r] == "walk":                         # someone has arrived
            if clear == "on_site":
                become(r, "repair", now)
                later(r, now + repair * MINUTE)
            else:
                become(r, "clear", now)
                later(r, now + MOVE)
        elif state[r] == "clear":
            exit_gate[r] = min(gates, key=lambda g: (away[g][position[r]], g))
            leave(r)
            become(r, "repair", now)
            later(r, now + repair * MINUTE)
        elif state[r] == "repair":
            free_staff += 1
            if position[r] is None:                      # goes back to the cell where it failed
                fixed.add(r)
                become(r, "enter", now)
                entering[exit_gate[r]].append(r)
            else:
                become(r, "handle", now)
                later(r, now + handling)
        else:                                            # charged
            free_chargers += 1
            level[r] = 1.
            become(r, "enter", now)
            entering[exit_gate[r]].append(r)

    charger_queue.extend(sorted(outside, key=lambda r: -level[r]))
    for r in outside:
        state[r] = "queue"
    for now in range(ticks + 1):
        for r in until.pop(now, ()):
            step_ends(r, now)
        while charger_queue and free_chargers:
            r = charger_queue.popleft()
            free_chargers -= 1
            become(r, "charge", now)
            docking = 0 if now == 0 and level[r] > LOW else DOCKING
            later(r, now + max(1, round((docking + (1 - level[r]) * FULL_CHARGE) * MINUTE)))
        while repair_queue and free_staff:
            r = repair_queue.popleft()
            free_staff -= 1
            become(r, "walk", now)
            later(r, now + walk)
            busy = walk + repair * MINUTE + (MOVE if clear == "move_first" else 0)
            staff_busy += max(0, min(now + busy, ticks) - max(now, warmup))
        while idle:
            while len(waiting) < POOL:
                waiting.append(draw_job(more, size))
            _, j, r = closest([job[0] for job in waiting], idle, away)
            task[r] = waiting.pop(j)
            del idle[r]
            start_travel(r, task[r][0], now)
        if trace is not None:
            trace.append(tuple(position))
        if now == ticks:
            break

        claims, waiters = {}, []

        def claim(r, cell):
            rival = claims.get(cell)
            if rival is None or (patience[r], -r) > (patience[rival], -rival):
                claims[cell] = r

        for r, goal in target.items():
            for cell in routes(goal, size)[1][position[r]]:
                if cell not in owner:                    # longest-blocked robot goes first
                    claim(r, cell)
                    break
        for gate, line in entering.items():
            if line and gate not in owner:
                claim(line[0], gate)
        steps = {r: c for c, r in claims.items()}
        waiters = [r for r in target if r not in steps]
        if waiters and now % CHECK == 0:
            wants = {r: routes(goal, size)[1][position[r]] for r, goal in target.items()}
            for ring in rings(wants, owner):
                steps |= ring
        for r in waiters:
            if r not in steps:
                patience[r] += 1
                if now >= warmup:
                    if r in going_out:
                        blocked_out += 1
                    else:
                        blocked += 1
        for line in entering.values():
            if line and line[0] not in steps:
                patience[line[0]] += 1
        for r in steps:
            if position[r] is not None:
                owner.pop(position[r], None)
        for r, c in steps.items():
            came_in = position[r] is None
            position[r] = c
            owner[c] = r
            patience[r] = 0
            if came_in:
                entering[c].popleft()
                if task[r] is None:
                    finished_job(r, now + 1)
                else:                                    # repaired outside with a job in hand
                    start_travel(r, task[r][loaded[r]], now + 1)
            elif c == target[r]:
                arrive(r, now + 1)
    for r in range(robots):
        become(r, state[r], ticks)
    used["working"] -= blocked
    used["to_charger"] -= blocked_out
    used["blocked"] = blocked + blocked_out
    return Plant(done, failures, used, staff_busy, lowest)
