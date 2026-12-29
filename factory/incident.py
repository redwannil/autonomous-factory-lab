"""A failed robot stands in the way: repair it there, or take it off the road first?

Second model of W12's question, built after reading the literature (docs/references/fulltext-*.md).
New against plant.py: robots fail anywhere and after random operating times; repairs differ in
length; people close the road around them; a robot that is towed uses the road; moves can fail;
robots may stop beside the road; robots are not sent where a failure cuts them off. No charging.
"""
from functools import lru_cache
from math import exp, log, sqrt
from random import Random
from typing import NamedTuple

from factory.detour import _into
from factory.fleet import HANDLE, TICKS, WARMUP, closest, rings, roads, travel
from factory.planners import FAR, WINDOW, Windowed, distances, pibt, resolve
from factory.twoway import BAYS, TWO_WAY, bays, gates, places

MINUTE = 30            # ticks
HOUR = 60 * MINUTE
NOTICE = 15            # ticks until a failure is known
WALK = 2 * MINUTE      # a person's way in, and out
STUCK = 2 * MINUTE     # a tow that has not moved for so long gives up
POOL = 50              # jobs always waiting
BREAK = 300            # tick at which broken robots stop
FLOORS = {"one-way, stops on the road": 20, "two-way, stops on the road": TWO_WAY,
          "two-way, stops beside the road": BAYS}
WAYS = ("on_site", "tow", "aside")
PLANS = ("pibt", "windowed", "fixed")
DISPATCH = ("elsewhere", "later", "unaware")
WHOLE = "whole"        # zone: everything stands still while people are on the floor


class Incident(NamedTuple):
    done: int              # jobs dropped off after warm-up
    failures: int
    down: int              # robot-ticks failed, towed, in repair or on the way back in
    blocked: int           # robot-ticks of others that wanted to move and did not
    staff_busy: int        # person-ticks
    gave_up: int           # tows that failed or got stuck
    halves: tuple          # jobs per half hour


def where(floor):
    """(row, column) of every cell."""
    if floor == 20:
        return [divmod(c, 20) for c in range(400)]
    return places() + (list(bays().values()) if floor == BAYS else [])


def duration(rng, mean, varied):
    """Lognormal with standard deviation equal to its mean, or fixed."""
    if not varied:
        return mean
    return mean * exp(rng.gauss(0, sqrt(log(2))) - log(2) / 2)


def reach(start, steps, closed):
    """Cells that can be reached from start."""
    found, todo = {start}, [start]
    while todo:
        for c in steps[todo.pop()]:
            if c not in found and c not in closed:
                found.add(c)
                todo.append(c)
    return found


@lru_cache(maxsize=5000)
def cut_off(floor, closed):
    """Closed cells and those outside the largest area in which robots can go anywhere and back."""
    out = roads(floor)
    rest, best = set(range(len(out))) - closed, set()
    while len(best) < len(rest):
        start = min(rest)
        area = reach(start, out, closed) & reach(start, _into(floor), closed)
        rest -= area
        best = max(best, area, key=len)
    return frozenset(range(len(out))) - best


def simulate_incident(robots, way="on_site", staff=2, *, floor=BAYS, seed=0, between=25., repair=10.,
                      varied=True, zone=1, hitch=1., slow=2, fails=0., plan="pibt", small=0.,
                      window=WINDOW, handling=HANDLE, dispatch="elsewhere",
                      demand=None, limit=None, delivered=None, broken=0, standing=None,
                      ticks=TICKS, warmup=WARMUP, trace=None):
    """staff=0: nothing fails.

    between: mean operating hours of a robot between failures, exponential. repair: mean minutes.
    small: share of failures that take 2 minutes on average instead. way: "on_site"; "tow" to the
    nearest gate and repair outside; "aside" to the nearest free stop beside the road (BAYS only).
    A robot that fails beside the road is always repaired there.
    zone: cells round a person at work or towing that others may not enter, or WHOLE.
    hitch: minutes to get hold of the robot. slow: ticks per cell when towed. fails: chance that a
    robot cannot be moved and is repaired where it stands.
    dispatch: what happens to jobs at stops that a failure has closed. "unaware": robots are sent
    there all the same. "later": not until the stop opens; such jobs pile up meanwhile. "elsewhere":
    new jobs come from the other stops, and those already waiting are done later.
    demand: jobs per hour that arrive at random, oldest first, instead of jobs without end; then
    "elsewhere" is the same as "later", and robots without a job give way. Only with "pibt".
    delivered: with demand, a list that receives (arrival, ticks taken) of each job done, and
    (arrival, None) of those left over.
    broken: so many robots stop where they are at tick BREAK and stay there for good.
    standing: a list that receives, for each tick, the failed robots on the floor and all that are down.
    limit: robots at most that are sent to one stop at the same time. Only with demand.
    plan "fixed" is W9's rule: shortest routes, and a cell must be empty before a robot enters it.
    """
    if (way not in WAYS or plan not in PLANS or dispatch not in DISPATCH
            or floor not in FLOORS.values() or staff < 0 or way == "aside" and floor != BAYS
            or zone != WHOLE and zone < 0 or slow < 1
            or not 0 <= broken < robots or demand is not None and (demand <= 0 or plan != "pibt")
            or limit is not None and (limit < 1 or not demand)
            or not 0 <= fails <= 1 or not 0 <= small <= 1 or min(between, repair, hitch) <= 0
            or not 0 < robots < len(roads(floor)) // 2 or not 0 <= warmup < ticks):
        raise ValueError("Check fleet, floor, staff and way of clearing")
    out, away, at = roads(floor), travel(floor), where(floor)
    lane = len(places()) if floor == BAYS else len(out)           # cells from here on are bays
    stops = range(lane, len(out)) if floor == BAYS else range(lane)
    doors = [5 * 20, 15 * 20] if floor == 20 else list(gates())
    jobs = Random(f"jobs-{seed}")
    clock = Random(f"arrivals-{seed}")
    due = clock.expovariate(demand / HOUR) if demand else float("inf")      # when the next job comes
    luck = [Random(f"failures-{seed}-{r}") for r in range(robots)]
    position = Random(f"starts-{seed}").sample(range(lane), robots)
    owner = {c: r for r, c in enumerate(position)}
    health = [g.expovariate(1 / (between * HOUR)) if staff else float("inf") for g in luck]
    state, goal, task = ["idle"] * robots, [None] * robots, [None] * robots
    loaded, since, patience = [False] * robots, [0] * robots, [0] * robots
    left = [0] * robots                                  # handling ticks to go
    until, queue, free = {}, [], staff
    people = {}                                          # robot -> "walk", "hitch", "work" or "tow"
    leaving = []                                         # ticks at which people are off the floor again
    length, tow_goal, still = [0] * robots, {}, {}
    entering = {d: [] for d in doors}
    waiting, lap = [], {}
    known, closed = set(), frozenset()                   # known failed cells; those and zones at work
    shut = frozenset()                                   # those and cells that they cut off
    done = failures = down = blocked = busy = gave_up = 0
    halves = [0] * (ticks // (HOUR // 2))
    planner = Windowed(floor, window, handling) if plan == "windowed" else None

    def far(a, b):
        return abs(at[a][0] - at[b][0]) + abs(at[a][1] - at[b][1])

    def later(r, minutes, now):
        until.setdefault(now + max(1, round(minutes * MINUTE)), []).append(r)

    def redraw():
        nonlocal closed, shut
        cells = set(known)
        if zone not in (0, WHOLE):
            for r, what in people.items():
                if what in ("hitch", "work") and position[r] is not None:
                    cells |= {c for c in range(len(out)) if far(c, position[r]) <= zone}
        closed = frozenset(cells)
        shut = cut_off(floor, closed)

    def fail(r, now):
        nonlocal failures
        failures += now > warmup
        length[r] = duration(luck[r], 2. if luck[r].random() < small else repair, varied)
        state[r], since[r] = "failed", now
        until.setdefault(now + NOTICE, []).append(r)

    def recover(r):
        """Working again where it stands: go on with what it was doing."""
        health[r] = luck[r].expovariate(1 / (between * HOUR))
        state[r] = "handle" if left[r] else "travel" if task[r] else "idle"

    def leave(r):
        owner.pop(position[r], None)
        position[r] = None

    def work(r, now):
        people[r] = "work"
        state[r] = "repair"
        later(r, length[r], now)

    def step(r, now):
        """A timed step of a failed robot ends."""
        nonlocal free, gave_up
        if state[r] == "failed" and r not in people:     # noticed
            known.add(position[r])
            queue.append(r)
        elif people.get(r) == "walk":
            if way == "on_site" or position[r] >= lane:
                work(r, now)
            else:
                people[r] = "hitch"
                later(r, hitch, now)
        elif people.get(r) == "hitch":
            if luck[r].random() < fails:
                gave_up += 1
                work(r, now)
            else:
                people[r], state[r], still[r] = "tow", "towed", 0
                known.discard(position[r])
                if zone == WHOLE:                        # the others are out of the way
                    goals = doors if way == "tow" else [b for b in stops if b not in owner]
                    d = min(goals, key=lambda c: (away[position[r]][c], c))
                    until.setdefault(now + max(1, slow * away[position[r]][d]), []).append(r)
                    tow_goal[r] = d
                    leave(r)
        elif people.get(r) == "tow":                     # only with WHOLE
            arrived(r, now)
        else:                                            # repaired
            del people[r]
            free += 1
            if position[r] is None:
                state[r] = "enter"
                entering[tow_goal[r]].append(r)
            else:
                leaving.append(now + WALK)
                known.discard(position[r])
                recover(r)
        redraw()

    def arrived(r, now):
        """The tow is where it was going."""
        if way == "tow":
            if position[r] is not None:
                leave(r)
        elif position[r] is None:
            position[r] = tow_goal[r]
            owner[position[r]] = r
        if position[r] is not None:
            known.add(position[r])
        work(r, now)
        redraw()

    for now in range(ticks + 1):
        for r in until.pop(now, ()):
            step(r, now)
        while queue and free:
            r = queue.pop(0)
            free -= 1
            people[r] = "walk"
            until.setdefault(now + WALK, []).append(r)
        if broken and now == BREAK:
            for r in range(broken):
                state[r] = "broken"
                known.add(position[r])
            redraw()
        if standing is not None and now < ticks:
            off = [r for r in range(robots) if state[r] not in ("idle", "travel", "handle")]
            standing.append((sum(position[r] is not None for r in off), len(off)))
        leaving = [t for t in leaving if t > now]
        halt = zone == WHOLE and (leaving or any(what != "work" or position[r] is not None
                                                 for r, what in people.items()))

        # Jobs: whoever has none takes the closest one that can be reached.
        avoid = shut if dispatch != "unaware" else frozenset()
        for r in range(robots):
            if state[r] == "travel" and not loaded[r] and goal[r] in avoid and goal[r] != position[r]:
                waiting.append(task[r])
                task[r], state[r] = None, "idle"
        idle = {r: position[r] for r in range(robots) if state[r] == "idle"}
        while due <= now:
            waiting.append((*jobs.sample(stops, 2), due))
            due += clock.expovariate(demand / HOUR)
        heading = {}                                     # robots on their way to each stop
        for r in range(robots) if limit else ():
            for c in task[r][loaded[r]:2] if task[r] else ():
                heading[c] = heading.get(c, 0) + 1

        def allowed(job):
            a, b = job[0], job[1]
            return a not in avoid and b not in avoid and not (
                limit and (heading.get(a, 0) >= limit or heading.get(b, 0) >= limit))

        def send(r, k):
            task[r] = waiting.pop(k)
            goal[r], loaded[r], state[r], since[r] = task[r][0], False, "travel", now
            for c in task[r][:2]:
                heading[c] = heading.get(c, 0) + 1

        if demand and idle:
            if any(x[2] > y[2] for x, y in zip(waiting, waiting[1:])):
                waiting.sort(key=lambda job: job[2])     # oldest first, to the closest robot
            k = 0
            while idle and k < len(waiting):
                if allowed(waiting[k]):
                    r = min(idle, key=lambda r: (away[idle[r]][waiting[k][0]], r))
                    del idle[r]
                    send(r, k)
                else:
                    k += 1
            idle = {}
        open_jobs = [k for k, job in enumerate(waiting) if allowed(job)] if idle else []
        while idle and len(avoid.intersection(stops)) < len(stops) - 1:     # else nowhere to go
            while len(open_jobs) < POOL:                 # so many can always be done now
                job = tuple(jobs.sample(stops, 2))       # work elsewhere; else jobs for a closed
                can = allowed(job)                       # stop pile up and all go there at once
                if can or dispatch == "later":
                    waiting.append(job)
                if can:
                    open_jobs.append(len(waiting) - 1)
            _, k, r = closest([waiting[k][0] for k in open_jobs], idle, away)
            taken = open_jobs.pop(k)
            send(r, taken)
            open_jobs = [q - (q > taken) for q in open_jobs]
            if limit:
                open_jobs = [q for q in open_jobs if allowed(waiting[q])]
            del idle[r]
        if trace is not None:
            trace.append(tuple(position))
        if now == ticks:
            break

        # Operating robots use up their time to failure; handling goes on.
        for r in range(robots):
            if state[r] in ("idle", "travel", "handle") and not halt:
                health[r] -= 1
                if health[r] <= 0:
                    fail(r, now)
                elif state[r] == "travel" and position[r] == goal[r]:
                    state[r], left[r] = "handle", handling
                if state[r] == "handle":
                    left[r] -= 1
                    if not left[r]:
                        if loaded[r]:
                            done += now >= warmup
                            halves[now // (HOUR // 2)] += 1
                            if delivered is not None:
                                delivered.append((task[r][2], now - task[r][2]))
                            task[r], state[r] = None, "idle"
                        else:
                            loaded[r], goal[r], state[r], since[r] = True, task[r][1], "travel", now
            elif state[r] not in ("idle", "travel", "handle") and now >= warmup:
                down += 1
        busy += (staff - free) * (now >= warmup)
        if halt:
            if now >= warmup:
                blocked += sum(state[r] in ("travel", "handle") for r in range(robots))
            continue

        # Who wants to move this tick, and in what order.
        target = {r: goal[r] for r in range(robots) if state[r] == "travel" and goal[r] != position[r]}
        parked = [r for r in range(robots) if state[r] == "idle"] if demand else []
        for r in parked:
            target[r] = position[r]
        tows = [r for r, what in people.items() if what == "tow"]
        holding = [r for r in target
                   if state[r] != "idle" and goal[r] in shut and position[r] not in shut]
        for r in holding:                                # loaded: wait, but out of others' way
            if plan == "pibt":
                target[r] = position[r]                  # it gives way
                continue
            c = lap.get(r)                               # it drives about
            if c is None or c in shut or c == position[r]:
                free_cells = [c for c in range(lane) if c not in shut and c != position[r]]
                c = lap[r] = free_cells[(61 * r + 7 * now) % len(free_cells)]
            target[r] = c
        for r in tows:
            goals = doors if way == "tow" else [b for b in stops if b not in owner or b == position[r]]
            tow_goal[r] = min(goals, key=lambda c: (distances(c, frozenset(known), floor)[position[r]], c))
            if position[r] == tow_goal[r]:
                arrived(r, now)
            elif still[r] >= STUCK:                      # another failure is in the way
                gave_up += 1
                known.add(position[r])
                work(r, now)
                redraw()
            elif now % slow == 0:
                target[r] = tow_goal[r]
        near = [position[r] for r, what in people.items()
                if zone and what != "walk" and position[r] is not None]

        def barred(r, cell):
            if people.get(r) == "tow":
                return False
            return any(far(cell, c) <= zone and far(cell, c) <= far(position[r], c) for c in near)

        def order(r):
            """Tows first, then who has travelled longest; last those whose goal is closed."""
            return people.get(r) == "tow", state[r] != "idle", goal[r] not in shut, now - since[r], -r

        if plan == "pibt":
            wants = pibt(target, position, owner, order, closed, floor, barred if near else None)
        elif plan == "windowed":
            def free_at(r):
                if position[r] in closed or people.get(r) == "tow":
                    return FAR if position[r] in known else now + slow
                return now + max(1, left[r])
            wants = planner.next_cells(target, position, owner, order, closed, now, free_at,
                                       {*tows, *holding})
        else:
            wants = {}
            for r, g in target.items():
                d = distances(g, frozenset(known) if r in tows else frozenset(), floor)
                here = position[r]
                cells = sorted((c for c in out[here] if d[c] < d[here]), key=lambda c: (d[c], c))
                wants[r] = next((c for c in cells if c not in owner), cells[0])
        if near:
            wants = {r: c for r, c in wants.items() if not barred(r, c)}
        for d, line in entering.items():
            if line and not any(far(d, c) <= zone for c in near):
                wants[line[0]] = d

        def rank(r):
            return people.get(r) == "tow", patience[r], -r

        if plan == "fixed":                              # only empty cells; closed rings move on
            steps, taken = {}, set()
            for r in sorted(wants, key=rank, reverse=True):
                if wants[r] not in owner and wants[r] not in taken:
                    steps[r] = wants[r]
                    taken.add(wants[r])
            if now % 10 == 0:
                inside = {r: (c,) for r, c in wants.items() if position[r] is not None and r not in steps}
                for ring in rings(inside, owner):
                    steps |= ring
        else:
            steps = resolve(wants, owner, rank, position)
        others = set(target) - {*tows, *holding, *parked}
        blocked += (now >= warmup) * (len(holding) + sum(r not in steps for r in others))
        for r in target:
            patience[r] = 0 if r in steps else patience[r] + 1
        for r in tows:
            if r in target:
                still[r] = 0 if r in steps else still[r] + slow
        for r in steps:
            owner.pop(position[r], None)
        for r, c in steps.items():
            if position[r] is None:
                entering[c].pop(0)
                recover(r)
            position[r] = c
            owner[c] = r
    if delivered is not None:
        delivered += [(job[2], None) for job in (*waiting, *(j for j in task if j))]
    return Incident(done, failures, down, blocked, busy, gave_up, tuple(halves))
