"""Our PIBT code on a public map, to compare with published throughput.

The map is random-32-32-10 of the MAPF benchmark (Stern et al., 2019), 922 free cells, read off
Fig. 3 of Okumura and Nagai (2025, arXiv 2505.12623). Their Fig. 4 gives goals reached per tick
for PIBT that prefers empty cells ("Vacancy"), the rule we use. Values below are read off it by eye.
"""
from functools import lru_cache
from random import Random

from factory.planners import pibt

PUBLIC = "random-32-32-10"
PUBLISHED = {100: 3.8, 200: 4.8, 300: 4.9, 400: 5.1}
MAP = """
...#...................#........
....#..........#................
.........#............#.........
...#.................##.........
.......#........................
.#............#......#......#..#
................................
.....##..............#..........
....................#..#.#..#...
#.............#.......#..#......
....#.........................##
....#...........................
...#......................#.#...
##....#........#.#..............
............................#...
#.................#............#
........#......#....#...........
....#..##.......................
#........#.#..................#.
#....#.#...#.#.............#...#
.......##....#......#..........#
.................#..............
........#...#.............#.....
..#...#.....#.##...#......#.....
........#..............##.......
#...#.#.........................
.........#..........#.#.........
#..............#........#.......
...............#.............#..
.......##......#..##......#.....
.....................#...#.....#
.......#.........##.......#.....
""".split()


@lru_cache(maxsize=None)
def grid():
    """Neighbours of each free cell, in all four directions."""
    free = [(y, x) for y, row in enumerate(MAP) for x, c in enumerate(row) if c == "."]
    index = {place: i for i, place in enumerate(free)}
    return [tuple(index[p] for p in ((y, x - 1), (y, x + 1), (y - 1, x), (y + 1, x)) if p in index)
            for y, x in free]


@lru_cache(maxsize=None)
def dead_ends():
    """Cells on no way through: two robots that meet there cannot pass each other."""
    left = {cell: set(ahead) for cell, ahead in enumerate(grid())}
    out = set()
    while ends := [cell for cell, ahead in left.items() if len(ahead) < 2]:
        for cell in ends:
            for other in left.pop(cell):
                left[other].discard(cell)
            out.add(cell)
    return frozenset(out)


def reached(robots, seed, ticks=1000, every=100, avoid=frozenset()):
    """Goals reached in each stretch of so many ticks. avoid: cells that never become a goal."""
    draw, cells = Random(f"benchmark-{seed}"), len(grid())
    allowed = [cell for cell in range(cells) if cell not in avoid]

    def new_goal():
        return allowed[draw.randrange(len(allowed))]

    position = dict(enumerate(draw.sample(range(cells), robots)))
    goal = {r: new_goal() for r in position}
    since, tie = dict.fromkeys(position, 0), {r: draw.random() for r in position}
    done = [0] * -(-ticks // every)
    for now in range(ticks):
        owner = {c: r for r, c in position.items()}
        position |= pibt(goal, position, owner, lambda r: (now - since[r], tie[r]), frozenset(),
                         PUBLIC, None, draw)
        for r, cell in position.items():
            if cell == goal[r]:
                done[now // every] += 1
                goal[r], since[r] = new_goal(), now + 1
    return done


def throughput(robots, seed, ticks=1000):
    """Goals reached per tick. Whoever arrives gets a random new goal at once; nobody stops."""
    return sum(reached(robots, seed, ticks)) / ticks
