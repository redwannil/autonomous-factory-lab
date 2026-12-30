"""Many robots carrying jobs on one-way roads. One tick is the time to cross one cell (2 s)."""
from collections import deque
from functools import lru_cache
from random import Random
from typing import NamedTuple

from factory.twoway import (BAYS, STREETS, TURNS, TWO_WAY, lanes, lanes_with_bays, lanes_with_turns,
                            streets)

SIZE = 20
HANDLE = 5            # ticks to pick up, and again to drop off (10 s)
TICKS = 7200          # 4 h
WARMUP = 900          # 30 min, not counted
CHECK = 10            # ticks between deadlock checks
RULES = ("random", "nearest", "pair")


class Fleet(NamedTuple):
    done: int             # jobs dropped off after warm-up
    waits: list           # arrival to pickup, jobs arriving after warm-up
    unserved: int         # of those, not yet picked up; their wait is a lower bound
    empty_moves: int      # moves towards a pickup, after warm-up
    loaded_moves: int
    blocked: int          # robot-ticks spent wanting to move but unable to
    locked_at: int | None # tick at which some robots could never move again
    releases: int         # checks after warm-up at which blocked rings were moved on
    visits: int           # people called to a ring, after warm-up
    jammed: int           # ticks after warm-up with some ring waiting for a person


@lru_cache(maxsize=None)
def roads(size=SIZE):
    """Cells reachable from each cell. Even rows run right, odd left; even columns up, odd down.

    Here and below, size may also be TWO_WAY: the floor in twoway.py.
    """
    if size == TWO_WAY:
        return lanes()
    if size in STREETS:
        return streets(size)
    if size == TURNS:
        return lanes_with_turns()
    if size == BAYS:
        return lanes_with_bays()
    if size == "random-32-32-10":
        from factory.benchmark import grid       # it needs the planners, and they need this file
        return grid()
    if size < 2 or size % 2:
        raise ValueError("Size must be even")    # odd grids leave a corner without an exit
    out = []
    for cell in range(size * size):
        y, x = divmod(cell, size)
        nx, ny = x + (1 if y % 2 == 0 else -1), y + (-1 if x % 2 == 0 else 1)
        out.append(tuple([y * size + nx] * (0 <= nx < size) + [ny * size + x] * (0 <= ny < size)))
    return out


@lru_cache(maxsize=None)
def routes(target, size=SIZE):
    """Distance to target from every cell, and the next cells on a shortest route."""
    out = roads(size)
    into = [[] for _ in out]
    for cell, ahead in enumerate(out):
        for a in ahead:
            into[a].append(cell)
    distance = [None] * len(out)
    distance[target] = 0
    queue = deque([target])
    while queue:
        cell = queue.popleft()
        for before in into[cell]:
            if distance[before] is None:
                distance[before] = distance[cell] + 1
                queue.append(before)
    return distance, [tuple(a for a in ahead if distance[a] == distance[cell] - 1)
                      for cell, ahead in enumerate(out)]


@lru_cache(maxsize=None)
def travel(size=SIZE):
    """travel()[a][b]: moves from cell a to cell b."""
    return list(zip(*(routes(b, size)[0] for b in range(len(roads(size))))))


@lru_cache(maxsize=None)
def job_ticks(size=SIZE):
    """Mean ticks per job without traffic when robots are sent at random."""
    cells = len(roads(size))
    total = sum(sum(routes(t, size)[0]) for t in range(cells))
    return total / cells ** 2 + total / (cells * (cells - 1)) + 2 * HANDLE


def draw_job(draw, size):
    cells = len(roads(size))
    pickup = draw.randrange(cells)
    drop = draw.randrange(cells - 1)
    return pickup, drop + (drop >= pickup)


def make_jobs(robots, load, seed, ticks=TICKS, size=SIZE):
    """Random arrivals; load 1 is what `robots` could just carry under random dispatch."""
    draw, rate, at, jobs = Random(f"jobs-{seed}"), load * robots / job_ticks(size), 0., []
    while True:
        at += draw.expovariate(rate)
        if at > ticks:
            return jobs
        jobs.append((int(at) + 1, *draw_job(draw, size)))


def assign(rule, waiting, idle, moves, draw):
    """Index of the job and the robot to send. `idle` maps robot to cell; moves[a][b] as travel()."""
    if rule == "random":
        return 0, draw.choice(sorted(idle))
    if rule == "nearest":
        return 0, min(idle, key=lambda r: (moves[idle[r]][waiting[0][1]], r))
    return closest([job[1] for job in waiting], idle, moves)[1:]


def closest(pickups, idle, moves):
    """(moves, job index, robot) of the closest pair; ties go to the older job, then lower robot."""
    pairs = []
    for r, cell in idle.items():
        row = [moves[cell][p] for p in pickups]
        best = min(row)
        pairs.append((best, row.index(best), r))
    return min(pairs)


def stuck(wants, owner):
    """Robots that can never move: every cell they want is held by another such robot."""
    held = {r for r, cells in wants.items() if all(c in owner for c in cells)}
    while True:
        freed = {r for r in held if any(owner[c] not in held for c in wants[r])}
        if not freed:
            return held
        held -= freed


def rings(wants, owner):
    """Closed rings among stuck robots, each {robot: next cell}. Empty only without deadlock."""
    held = stuck(wants, owner)
    found, seen = [], set()
    for r in sorted(held):
        path = {}
        while r not in seen:
            seen.add(r)
            path[r] = wants[r][0]
            r = owner[path[r]]
        if r in path:                             # walked back into this path: a ring
            chain = list(path)
            found.append({q: path[q] for q in chain[chain.index(r):]})
    return found


def simulate_fleet(rule, robots, load=None, pool=None, seed=0, traffic=True, release=False, *,
                   jobs=None, starts=None, ticks=TICKS, warmup=WARMUP, size=SIZE, trace=None,
                   dispatch=assign, delay=None, log=None, monitor=None):
    """Give one of load (random arrivals), pool (always this many jobs waiting) or jobs.

    A cell holds one robot and must be empty when the tick starts. Robots only use
    shortest routes. The run stops at the first deadlock, unless `release` is set: then a
    controller moves each closed ring of blocked robots on by one cell, all at once.

    dispatch: as `assign`; may return None when no waiting job suits an idle robot.
    delay: with release, ticks before a given ring can be moved on, because a person has to
    come. They stay until that ring is gone. log: list that receives (job, wait).
    monitor: watches reports and decides when a delayed ring gets help (see observe.py).
    """
    if rule not in RULES or not 0 < robots <= len(roads(size)) or not 0 <= warmup < ticks:
        raise ValueError("Check rule, robots and ticks")
    if sum(v is not None for v in (load, pool, jobs)) != 1:
        raise ValueError("Give exactly one of load, pool or jobs")
    if load is not None:
        jobs = make_jobs(robots, load, seed, ticks, size)
    more, choose = Random(f"jobs-{seed}"), Random(f"dispatch-{seed}")
    if starts is None:
        starts = Random(f"starts-{seed}").sample(range(len(roads(size))), robots)
    position = list(starts)
    owner = {c: r for r, c in enumerate(position)}
    out = roads(size)
    idle = dict(enumerate(position))
    target = {}                    # travelling robot -> cell
    task = [None] * robots         # (arrival, pickup, drop)
    loaded = [False] * robots
    handling = {}                  # robot -> tick at which it finishes
    patience = [0] * robots
    waiting, upcoming = [], 0
    done = blocked = releases = 0
    moves = [0, 0]
    waits, locked_at = [], None
    visits = jammed = 0
    called, settled = {}, False    # robot -> tick at which help arrives

    def arrive(r, now):
        """At the pickup or drop-off cell: start handling."""
        del target[r]
        handling[r] = now + HANDLE
        if not loaded[r] and task[r][0] > warmup:
            waits.append(now - task[r][0])
            if log is not None:
                log.append((task[r], waits[-1]))

    for now in range(ticks + 1):
        for r in [r for r, end in handling.items() if end == now]:
            del handling[r]
            settled = False
            if loaded[r]:
                loaded[r], task[r] = False, None
                done += now > warmup
                idle[r] = position[r]
            else:
                loaded[r], target[r] = True, task[r][2]
        if pool is None:
            while upcoming < len(jobs) and jobs[upcoming][0] <= now:
                waiting.append(jobs[upcoming])
                upcoming += 1
                settled = False
        while idle and not settled:
            while pool and len(waiting) < pool:
                waiting.append((now, *draw_job(more, size)))
            if not waiting:
                break
            chosen = dispatch(rule, waiting, idle, travel(size), choose)
            if chosen is None:                   # nothing suits until a job or robot arrives
                settled = True
                break
            j, r = chosen
            task[r] = waiting.pop(j)
            del idle[r]
            target[r] = task[r][1]
            if position[r] == target[r]:
                arrive(r, now)
        if trace is not None:
            trace.append(tuple(position))
        if now == ticks:
            break

        count = now >= warmup

        def blockers():
            """The cells each robot wants next, and who holds each cell."""
            wants = {r: routes(target[r], size)[1][position[r]] for r in target}
            return wants | {r: out[position[r]] for r in idle}, owner

        if monitor is not None:
            monitor.see(now, position, target, blockers)
        steps, claims, pushed = {}, {}, set()
        for r in target:
            ahead = routes(target[r], size)[1][position[r]]
            if not traffic:
                steps[r] = ahead[0]
                continue
            free = [c for c in ahead if c not in owner]
            if free:                              # longest-blocked robot goes first
                rival = claims.get(free[0])
                if rival is None or (patience[r], -r) > (patience[rival], -rival):
                    claims[free[0]] = r
            else:
                pushed.update(owner[c] for c in ahead)
        if traffic:
            steps = {r: c for c, r in claims.items()}
            pushed &= idle.keys()
            ask = sorted(pushed)
            for r in ask:                         # a boxed-in idle robot passes the request on
                if all(c in owner for c in out[position[r]]):
                    more_pushed = {owner[c] for c in out[position[r]]} & idle.keys() - pushed
                    pushed |= more_pushed
                    ask.extend(sorted(more_pushed))
            for r in sorted(pushed):              # idle robots make way
                c = next((c for c in out[position[r]] if c not in owner and c not in claims), None)
                if c is not None:
                    claims[c], steps[r] = r, c
            waiters = [r for r in target if r not in steps]
            if waiters and now % CHECK == 0:
                wants, _ = blockers()
                found = rings(wants, owner)
                if found and not release:
                    locked_at = now
                    break
                expected, called, moved = called, {}, False
                for ring in found:
                    wait = delay(ring) if delay else 0
                    if wait:
                        due = min((expected[r] for r in ring if r in expected), default=None)
                        if monitor is not None:
                            due = monitor.due(now, ring, wants, owner, due)
                        elif due is None:
                            due = now + wait
                            visits += count
                        called |= dict.fromkeys(ring, due)
                        if due > now:
                            continue
                    moved = True
                    steps |= ring
                releases += count * moved
                jammed += count * CHECK * any(due > now for due in called.values())
            for r in waiters:
                if r not in steps:
                    patience[r] += 1
                    blocked += count
        for r in steps:
            owner.pop(position[r], None)
        for r, c in steps.items():
            position[r] = c
            owner[c] = r
            patience[r] = 0
            if r in idle:
                idle[r] = c
                continue
            moves[loaded[r]] += count
            if c == target[r]:
                arrive(r, now + 1)
    end = ticks if locked_at is None else locked_at
    left = [t for t in waiting if t[0] > warmup]
    left += [task[r] for r in target if not loaded[r] and task[r][0] > warmup]
    waits += [end - t[0] for t in left]
    if log is not None:
        log.extend((t, end - t[0]) for t in left)
    return Fleet(done, waits, len(left), *moves, blocked, locked_at, releases, visits, jammed)
