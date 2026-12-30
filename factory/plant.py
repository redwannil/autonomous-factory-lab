"""One floor with W9's traffic, W1's failures and staff, and W2's charging together."""
from collections import deque
from random import Random
from typing import NamedTuple

from factory.charging import DOCKING, FULL_CHARGE, LOW, RUNTIME
from factory.detour import ROUTES, around, cheapest
from factory.fleet import (CHECK, HANDLE, SIZE, TICKS, WARMUP, closest, draw_job, rings, roads, routes,
                   travel)
from factory.planners import FAR, PLANNERS, WINDOW, Windowed, pibt, resolve
from factory.reliability import REPAIR
from factory.twoway import STREETS, TURNS, TWO_WAY, gates as two_way_gates, street_gates

MINUTE = 30           # ticks
FAILURE = .001        # per job, W1's rate per attempt; half at pickup, half at drop-off
NOTICE = 15           # ticks from a failure to its alarm (30 s, W11)
WALK = 2 * MINUTE     # a person's way to the robot
MOVE = 1 * MINUTE     # taking a failed robot off the floor
POOL = 50             # jobs always waiting, as in W9
CLEAR = ("on_site", "move_first")
QUEUE = 5             # extra moves that a standing robot counts for on route "queues"
CAUSES = ("not_noticed", "at_destination", "no_way_round", "other")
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
    if size in (TWO_WAY, TURNS):
        return two_way_gates()
    if size in STREETS:
        return street_gates(size)
    return (size // 4) * size, (size * 3 // 4) * size


def simulate_plant(robots, staff=None, chargers=None, clear="on_site", seed=0, *, failure=FAILURE,
                   handling=HANDLE, repair=REPAIR, walk=WALK, runtime=RUNTIME, route="fixed",
                   queue=QUEUE, ticks=TICKS, warmup=WARMUP, size=SIZE, trace=None, levels=None,
                   causes=None, follow=False, planner=None, window=WINDOW):
    """staff=None: nothing fails. chargers=None: batteries last for ever. Both None is W9.

    A robot goes to charge when it finishes a job at LOW or below. Rings of blocked robots are
    released as in W9. handling and walk are in ticks, repair and runtime in minutes.

    route "fixed" is W12: robots never go round anything. "around" avoids cells where a robot is
    known to have failed. "queues" also counts a standing robot as queue extra moves, and plans
    again when such a failure appears or ends and after every CHECK ticks of standing still.
    causes, a dictionary, collects blocked robot-ticks by CAUSES.
    follow: a robot may enter a cell in the tick in which another leaves it, so rings move on by
    themselves. planner: one of PLANNERS instead of a route; it always follows. With "windowed",
    causes receives the number of plans and of those that found no path at all.
    """
    if (clear not in CLEAR or route not in ROUTES or queue < 0 or window < 2
            or planner not in (None, *PLANNERS) or not 0 < robots <= len(roads(size))
            or not 0 <= warmup < ticks
            or min(handling, repair, walk, runtime) < 1
            or (staff is not None and staff < 1) or (chargers is not None and chargers < 1)):
        raise ValueError("Check fleet, staff, chargers and clearing")
    more, chance = Random(f"jobs-{seed}"), Random(f"failures-{seed}")
    battery = Random(f"battery-{seed}")
    out, away, gates = roads(size), travel(size), doors(size)
    position = Random(f"starts-{seed}").sample(range(len(roads(size))), robots)
    drain = [0.] * robots
    level = [1.] * robots
    outside = []                                         # charging or queueing when the shift starts
    if chargers is not None:
        # W2's spread, and a random point of each robot's own cycle of work, queueing and charging.
        # With too few chargers the queue is there from the start, as it would be in the long run.
        for r in range(robots):
            drain[r] = battery.uniform(.9, 1.1) / (runtime * MINUTE)
            work, charge = (1 - LOW) / drain[r], (DOCKING + (1 - LOW) * FULL_CHARGE) * MINUTE
            line = max(0., robots * charge / chargers - work - charge)
            at = battery.random() * (work + line + charge)
            if levels is not None:
                level[r] = levels[r]
            elif at < work:
                level[r] = 1 - at * drain[r]
            else:
                level[r] = min(1., LOW + max(0., at - work - line - DOCKING * MINUTE) / (FULL_CHARGE * MINUTE))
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
    failed_at = frozenset()                              # cells of failed robots that are known
    plans = {}                                           # robot: (goal, failed_at, {cell: next})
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

    def ahead(r, goal):
        """Cells that the robot would go to next, best first."""
        cell = position[r]
        if route == "fixed" or route == "around" and not failed_at:
            return routes(goal, size)[1][cell]
        if route == "around":
            return around(goal, failed_at, size)[cell]
        plan = plans.get(r)
        if (plan is None or plan[0] != goal or plan[1] is not failed_at or cell not in plan[2]
                or patience[r] and patience[r] % CHECK == 0):
            slow = {c for c, q in owner.items() if patience[q] or q not in target}
            path = cheapest(cell, goal, failed_at, slow, queue, size)
            if path is None:
                return routes(goal, size)[1][cell]
            plan = plans[r] = goal, failed_at, dict(zip(path, path[1:]))
        return (plan[2][cell],)

    plans_ahead = Windowed(size, window, handling) if planner == "windowed" else None

    def moves(now):
        """One tick in which robots may follow each other."""
        def rank(r):
            return patience[r], -r

        def order(r):
            return now - since[r], -r

        if planner == "pibt":
            wants = pibt(target, position, owner, order, failed_at, size)
        elif planner == "windowed":
            def free_at(r):
                if position[r] in failed_at:
                    return FAR
                return max(now + 1, since[r] + handling)    # looks like handling until it is known
            wants = plans_ahead.next_cells(target, position, owner, order, failed_at, now, free_at,
                                           going_out)
        else:
            wants = {}
            for r, goal in target.items():
                cells = ahead(r, goal)
                wants[r] = next((c for c in cells if c not in owner), cells[0])
        for gate, line in entering.items():
            if line:
                wants[line[0]] = gate
        return resolve(wants, owner, rank, position)

    def cause(r):
        """Why the robot stands: follow the robots in front of it to the first that is not waiting."""
        seen = set()
        while r in target and r not in seen:
            seen.add(r)
            goal, cell = target[r], ahead(r, target[r])[0]
            if cell not in owner:
                return "other"                           # lost a free cell to another robot
            r = owner[cell]
        if r in target or state[r] not in ("failed", "walk", "clear", "repair"):
            return "other"
        if cell not in failed_at:
            return "not_noticed"
        return "at_destination" if cell == goal else "no_way_round"

    def leave(r):
        nonlocal failed_at
        failed_at -= {position[r]}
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
        nonlocal done, free_staff, staff_busy, free_chargers, failed_at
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
            failed_at |= {position[r]}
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
                failed_at -= {position[r]}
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

        for r, goal in () if follow or planner else target.items():
            for cell in ahead(r, goal):
                if cell not in owner:                    # longest-blocked robot goes first
                    claim(r, cell)
                    break
        for gate, line in entering.items():
            if line and gate not in owner:
                claim(line[0], gate)
        steps = moves(now) if follow or planner else {r: c for c, r in claims.items()}
        waiters = [r for r in target if r not in steps]
        if waiters and now % CHECK == 0 and not (follow or planner):
            wants = {r: ahead(r, goal) for r, goal in target.items()}
            for ring in rings(wants, owner):
                steps |= ring
        if causes is not None and now >= warmup and not planner:
            for r in waiters:
                if r not in steps:
                    why = cause(r)
                    causes[why] = causes.get(why, 0) + 1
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
    if causes is not None and plans_ahead:
        causes["plans"], causes["no_path"] = plans_ahead.made, plans_ahead.failed
    for r in range(robots):
        become(r, state[r], ticks)
    used["working"] -= blocked
    used["to_charger"] -= blocked_out
    used["blocked"] = blocked + blocked_out
    return Plant(done, failures, used, staff_busy, lowest)
