"""Ways round failed robots and queues on W9's one-way floor, or on twoway.py's."""
from collections import deque
from functools import lru_cache
from heapq import heappop, heappush

from factory.fleet import SIZE, roads, routes, travel

ROUTES = ("fixed", "around", "queues")


@lru_cache(maxsize=None)
def _into(size):
    into = [[] for _ in roads(size)]
    for cell, ahead in enumerate(roads(size)):
        for a in ahead:
            into[a].append(cell)
    return into


@lru_cache(maxsize=20_000)
def around(target, closed, size=SIZE):
    """Next cells on a shortest route to target that enters no closed cell but the target.

    Where no such route exists, the next cells of the usual shortest route.
    """
    usual = routes(target, size)[1]
    closed = closed - {target}
    if not closed:
        return usual
    distance = {target: 0}
    queue = deque([target])
    while queue:
        cell = queue.popleft()
        for before in _into(size)[cell]:
            if before not in distance:
                distance[before] = distance[cell] + 1
                if before not in closed:
                    queue.append(before)
    return [tuple(a for a in ahead if a not in closed and distance.get(a) == distance[cell] - 1)
            if cell in distance and cell != target else usual[cell]
            for cell, ahead in enumerate(roads(size))]


def cheapest(start, target, closed, slow, extra, size=SIZE):
    """Cells from start to target entering no closed cell but the target, or None.

    Entering a cell costs one move, and extra more when it is in slow.
    """
    out, away = roads(size), travel(size)
    best, came = {start: 0}, {}
    heap = [(away[start][target], 0, start)]
    while heap:
        _, cost, cell = heappop(heap)
        if cell == target:
            path = [cell]
            while cell != start:
                cell = came[cell]
                path.append(cell)
            return path[::-1]
        if cost > best[cell]:
            continue
        for a in out[cell]:
            if a in closed and a != target:
                continue
            total = cost + 1 + (extra if a in slow else 0)
            if total < best.get(a, total + 1):
                best[a], came[a] = total, cell
                heappush(heap, (total + away[a][target], total, a))
    return None
