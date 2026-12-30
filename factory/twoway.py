"""A second floor: two-way roads round storage blocks. Roads only; fleet.py and plant.py do the rest.

The area is W9's 20 x 20 cells. Four roads run across and four run down, each two lanes wide,
with storage blocks of 4 x 4 cells between them. Lanes of a road run in opposite directions and
robots keep to the right. Where two roads cross, the four shared cells work as a small roundabout.

Between crossings a robot may turn round into the other lane, but only at marked cells: from one
lane at even positions, from the other at odd ones. So no two cells lead to each other, robots
never meet head on, and every ring of blocked robots has at least four cells and can move on.
"""
from functools import lru_cache

TWO_WAY = "two_way"
BAYS = "two_way_bays"
TURNS = "two_way_turns"
SIDE, PITCH = 20, 6                              # a road every 6 cells: 2 lanes, 4 of storage
# One-way roads in both directions as on W9's floor, but further apart. Name: (roads each way, spacing)
STREETS = {"one_way_10": (10, 2), "one_way_6": (6, 4), "one_way_4": (4, 6)}


@lru_cache(maxsize=None)
def street_places(name):
    """(row, column) of every road cell between storage blocks, in reading order."""
    count, spacing = STREETS[name]
    side = range((count - 1) * spacing + 1)
    return [(y, x) for y in side for x in side if y % spacing == 0 or x % spacing == 0]


@lru_cache(maxsize=None)
def streets(name):
    """Cells reachable from each road cell. Even rows run right, odd left; even columns up, odd down."""
    _, spacing = STREETS[name]
    index = {place: i for i, place in enumerate(street_places(name))}
    out = []
    for y, x in street_places(name):
        ahead = []
        if y % spacing == 0:
            ahead.append((y, x + (-1 if y // spacing % 2 else 1)))
        if x % spacing == 0:
            ahead.append((y + (1 if x // spacing % 2 else -1), x))
        out.append(tuple(index[p] for p in ahead if p in index))
    return out


def street_gates(name):
    """Two doors on the left edge, at about a quarter and three quarters of its length."""
    count, spacing = STREETS[name]
    last = (count - 1) * spacing
    return tuple(street_places(name).index((round(last * share), 0)) for share in (.25, .75))


@lru_cache(maxsize=None)
def places():
    """(row, column) of every road cell, in reading order. Robots know cells by this index."""
    return [(y, x) for y in range(SIDE) for x in range(SIDE) if y % PITCH < 2 or x % PITCH < 2]


@lru_cache(maxsize=None)
def lanes():
    """Cells reachable from each road cell. Rows run left, then right; columns down, then up."""
    index = {place: i for i, place in enumerate(places())}
    out = []
    for y, x in places():
        row, column = y % PITCH, x % PITCH
        ahead = []
        if row < 2:
            ahead.append((y, x + (1 if row else -1)))
        if column < 2:
            ahead.append((y + (-1 if column else 1), x))
        if column >= 2 and x % 2 == row:         # turn round into the other lane
            ahead.append((y + (-1 if row else 1), x))
        if row >= 2 and y % 2 == column:
            ahead.append((y, x + (-1 if column else 1)))
        out.append(tuple(index[p] for p in ahead if p in index))
    return out


@lru_cache(maxsize=None)
def lanes_with_turns():
    """lanes(), but a robot may change lanes at every cell between crossings.

    From one lane straight across, from the other one cell further on. So here, too, no two cells
    lead to each other; the smallest ring has three.
    """
    index = {place: i for i, place in enumerate(places())}
    out = []
    for (y, x), ahead in zip(places(), lanes()):
        row, column = y % PITCH, x % PITCH
        ahead = set(ahead)
        if row < 2 <= column:
            ahead.discard(index.get((y - 1, x)) if row else None)
            ahead.add(index.get((y - 1, x + 1) if row else (y + 1, x)))
        elif column < 2 <= row:
            ahead.discard(index.get((y, x - 1)) if column else None)
            ahead.add(index.get((y, x + 1) if not column else (y - 1, x - 1)))
        out.append(tuple(sorted(ahead - {None})))
    return out


@lru_cache(maxsize=None)
def bays():
    """{lane cell between crossings: (row, column) of the stop beside it, on the storage side}."""
    out, used = {}, set()
    for i, (y, x) in enumerate(places()):
        row, column = y % PITCH, x % PITCH
        if row < 2 <= column:
            place = y + (1 if row else -1), x
        elif column < 2 <= row:
            place = y, x + (1 if column else -1)
        else:
            continue
        if place not in used and 0 <= min(place) and max(place) < SIDE:
            out[i] = place                       # the corner of a block serves one road only
            used.add(place)
    return out


@lru_cache(maxsize=None)
def lanes_with_bays():
    """lanes(), then one more cell per bay. A robot leaves a bay into the next cell of its lane."""
    out = [list(cells) for cells in lanes()]
    for i in bays():
        out[i].append(len(out))
        out.append([lanes()[i][0]])
    return [tuple(cells) for cells in out]


def gates():
    """W12's two doors, at the same places on the left edge."""
    return places().index((SIDE // 4, 0)), places().index((SIDE * 3 // 4, 0))
