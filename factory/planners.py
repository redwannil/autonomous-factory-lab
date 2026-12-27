"""Two established multi-robot path planners, adapted to one-way cells.

"pibt": priority inheritance with backtracking (Okumura et al., 2019). Each tick the robot that has
travelled longest chooses first; a robot in its way inherits its priority and must move if it can.
"windowed": windowed cooperative A* (Silver, 2005). One after the other, robots plan WINDOW ticks
ahead in space and time round the cells that others have reserved. All plan again halfway. When
one finds no path it goes first and all try again, up to ORDERS times.

Both let a robot enter a cell in the tick in which another leaves it, as their authors do.
"""
from collections import deque
from functools import lru_cache
from heapq import heappop, heappush

from factory.detour import _into
from factory.fleet import SIZE, roads, routes

PLANNERS = ("pibt", "windowed")
WINDOW = 16           # ticks, about half a minute
ORDERS = 5
FAR = 10 ** 6


@lru_cache(maxsize=20_000)
def distances(target, closed=frozenset(), size=SIZE):
    """Moves to target from every cell without entering a closed cell but the target itself.

    From cells without such a way: the usual distance and FAR more.
    """
    usual = routes(target, size)[0]
    closed = closed - {target}
    if not closed:
        return usual
    found = {target: 0}
    queue = deque([target])
    while queue:
        cell = queue.popleft()
        for before in _into(size)[cell]:
            if before not in found:
                found[before] = found[cell] + 1
                if before not in closed:
                    queue.append(before)
    return [found.get(cell, FAR + d) for cell, d in enumerate(usual)]


def resolve(wants, owner, rank, position):
    """Moves that can all happen in one tick, robots following each other.

    wants: {robot: cell}. owner: {cell: robot}. A robot moves if its cell is empty or being left.
    A closed ring always moves on; otherwise the highest rank wins a cell that several want.
    """
    winner, seen = {}, set()
    for r in wants:                              # follow each robot to the one in its way
        path = []
        while r in wants and r not in seen and position[r] is not None:
            seen.add(r)
            path.append(r)
            r = owner.get(wants[r])
        if r in path:
            winner |= {wants[q]: q for q in path[path.index(r):]}
    ring = set(winner.values())
    for r, cell in wants.items():
        if winner.get(cell) in ring:
            continue
        if cell not in winner or rank(r) > rank(winner[cell]):
            winner[cell] = r
    moving = {r: cell for cell, r in winner.items()}
    stuck = [r for r, cell in moving.items() if cell in owner and owner[cell] not in moving]
    while stuck:
        r = stuck.pop()
        if moving.pop(r, None) is None:
            continue
        behind = winner.get(position[r])         # nobody can enter where this robot stays
        if behind in moving:
            stuck.append(behind)
    return moving


def pibt(target, position, owner, rank, closed, size=SIZE, barred=None, draw=None):
    """{robot: next cell} for the robots that travel; standing robots keep their cells.

    barred(robot, cell): True where the robot may not go this tick. draw: a random.Random that
    decides between equal cells, as in the paper, instead of the lowest number.
    """
    out = roads(size)
    taken = {cell for cell, r in owner.items() if r not in target}
    chosen = {}

    def choose(r):
        away, here = distances(target[r], closed, size), position[r]
        # Nearest to the goal first; of equals, an empty cell; of these, the lowest number.
        for cell in sorted((*out[here], here), key=lambda c: (away[c], c in owner and c != here,
                                                               draw.random() if draw else c)):
            if cell in taken or barred and cell != here and barred(r, cell):
                continue
            other = owner.get(cell)
            if other != r and chosen.get(other) == here:
                continue                         # two robots may not change places
            taken.add(cell)
            chosen[r] = cell
            if other is not None and other != r and other not in chosen and other in target:
                if not choose(other):
                    continue                     # it stays, and so holds the cell
            return True
        chosen[r] = here
        return False

    for r in sorted(target, key=rank, reverse=True):
        if r not in chosen:
            choose(r)
    return {r: cell for r, cell in chosen.items() if cell != position[r]}


class Windowed:
    """Reservations of all robots, kept from tick to tick."""

    def __init__(self, size=SIZE, window=WINDOW, handling=5):
        self.size, self.window, self.handling = size, window, handling
        self.held = {}                           # (cell, tick): robot
        self.plans = {}                          # robot: (goal, closed, first tick, cells)
        self.made = self.failed = 0              # plans, and those without any path
        self.last = -window                      # tick when all planned together

    def forget(self, r, now):
        if r in self.plans:
            _, _, start, cells = self.plans.pop(r)
            for t, cell in enumerate(cells, start):
                if t > now and self.held.get((cell, t)) == r:
                    del self.held[cell, t]

    def plan(self, r, start, goal, closed, now, busy, stops):
        """Cells for the ticks from now on. busy: {cell: tick until which a robot stands there}."""
        out, away, held = roads(self.size), distances(goal, closed, self.size), self.held
        end = now + self.window
        came, heap = {(start, now): None}, [(away[start], 0, now, start)]
        last = None
        while heap:
            _, _, t, cell = heappop(heap)
            if cell == goal or t == end:
                last = cell, t
                break
            for c in (*out[cell], cell):
                key = c, t + 1
                if key in came or held.get(key, r) != r or busy.get(c, 0) > t and c != start:
                    continue
                if c == goal and stops and any(held.get((c, t + 1 + k), r) != r
                                               for k in range(1, self.handling + 1)):
                    continue
                came[key] = cell, t
                heappush(heap, (t + 1 - now + away[c], -t, t + 1, c))
        self.made += 1
        self.failed += last is None              # it stays, and tries again next tick
        found = last is not None
        cells = []
        while last is not None:
            cells.append(last[0])
            last = came[last]
        cells = cells[::-1] or [start]
        if cells[-1] == goal and stops:
            cells += [goal] * self.handling
        self.plans[r] = goal, closed, now, cells
        for t, cell in enumerate(cells, now):
            if t > now:
                held.setdefault((cell, t), r)
        return found

    def all_plan(self, target, position, rank, closed, now, busy, passing):
        order = sorted(target, key=rank, reverse=True)
        best = None
        for _ in range(ORDERS):
            self.held, self.plans = {}, {}
            stuck = [r for r in order
                     if not self.plan(r, position[r], target[r], closed, now, busy, r not in passing)]
            if best is None or len(stuck) < best[0]:
                best = len(stuck), self.held, self.plans
            if not stuck:
                break
            order = stuck + [r for r in order if r not in set(stuck)]
        _, self.held, self.plans = best
        self.last = now

    def next_cells(self, target, position, owner, rank, closed, now, free_at, passing):
        """{robot: next cell}. free_at(robot): tick at which a standing robot may leave."""
        busy = {cell: free_at(r) for cell, r in owner.items() if r not in target}
        for r in [r for r in self.plans if r not in target]:
            self.forget(r, now)
        todo = []
        for r, goal in target.items():
            p = self.plans.get(r)
            step = now - p[2] if p else 0
            if (p is None or p[0] != goal or p[1] != closed or step + 1 >= len(p[3])
                    or p[3][step] != position[r]):
                todo.append(r)
        together = now - self.last >= self.window // 2
        for r in () if together else sorted(todo, key=rank, reverse=True):
            self.forget(r, now)
            found = self.plan(r, position[r], target[r], closed, now, busy, r not in passing)
            if not found and now - self.last >= self.window // 8:
                together = True
                break
        if together:
            self.all_plan(target, position, rank, closed, now, busy, passing)
        result = {}
        for r in target:
            _, _, start, cells = self.plans[r]
            if now + 1 - start < len(cells) and cells[now + 1 - start] != position[r]:
                result[r] = cells[now + 1 - start]
        return result
