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
SIDE, PITCH = 20, 6                              # a road every 6 cells: 2 lanes, 4 of storage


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


def gates():
    """W12's two doors, at the same places on the left edge."""
    return places().index((SIDE // 4, 0)), places().index((SIDE * 3 // 4, 0))
