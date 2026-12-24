"""Closed serial line: robots carry one job through four FIFO stations. Times in minutes."""
from heapq import heapify, heappop, heappush, heapreplace
from random import Random
from typing import NamedTuple

# (minutes per job, parallel machines)
STATIONS = ((1, 1), (4, 3), (2, 2), (1, 1))
TRAVEL = 2          # after every station, including the return to the first
DRAWS = {
    "none": lambda rng, mean: mean,
    "medium": lambda rng, mean: mean * rng.uniform(.5, 1.5),
    "high": lambda rng, mean: rng.expovariate(1 / mean),
}


class LineShift(NamedTuple):
    jobs: int           # finished at the last station inside the window
    laps: list          # minutes from first-station arrival to the next, per finished job
    utilization: list   # busy share per station
    queues: list        # time-average robots waiting per station


def simulate_line(robots=12, variation="medium", stations=STATIONS, minutes=1200,
                  warmup=120, seed=42):
    """All robots start at the first station; measure from warmup to minutes."""
    if (robots < 1 or variation not in DRAWS or not 0 <= warmup < minutes
            or not stations or any(t <= 0 or m < 1 for t, m in stations)):
        raise ValueError("Check robots, variation, stations and duration")
    draw = DRAWS[variation]
    # One stream per station, so its k-th job takes the same draw in every scenario.
    rngs = [Random(f"line-{seed}-{i}") for i in range(len(stations))]
    free = [[0.] * machines for _, machines in stations]
    busy = [0.] * len(stations)
    waited = [0.] * len(stations)
    lap_start = [0.] * robots
    arrivals = [(0., r, 0) for r in range(robots)]
    heapify(arrivals)
    laps = []

    def inside(start, end):
        return max(0., min(end, minutes) - max(start, warmup))

    while arrivals[0][0] <= minutes:
        t, robot, station = heappop(arrivals)
        start = max(t, free[station][0])
        done = start + draw(rngs[station], stations[station][0])
        heapreplace(free[station], done)
        waited[station] += inside(t, start)
        busy[station] += inside(start, done)
        following = station + 1
        if following == len(stations):
            following = 0
            if warmup < done <= minutes:
                laps.append(done + TRAVEL - lap_start[robot])
            lap_start[robot] = done + TRAVEL
        heappush(arrivals, (done + TRAVEL, robot, following))
    window = minutes - warmup
    return LineShift(len(laps), laps,
                     [b / window / m for b, (_, m) in zip(busy, stations)],
                     [w / window for w in waited])


def limit_per_hour(robots, stations=STATIONS):
    """Ceiling without any queueing loss: enough robots, or the bottleneck."""
    lap = sum(t for t, _ in stations) + TRAVEL * len(stations)
    return 60 * min(robots / lap, min(m / t for t, m in stations))


def exact_per_hour(robots, stations=STATIONS):
    """Long-run throughput for exponential times (Gordon-Newell product form)."""
    total = [1.]                                   # travel: a pure delay
    for n in range(1, robots + 1):
        total.append(total[-1] * TRAVEL * len(stations) / n)
    for time, machines in stations:
        weight = [1.]
        for n in range(1, robots + 1):
            weight.append(weight[-1] * time / min(n, machines))
        total = [sum(total[k] * weight[n - k] for k in range(n + 1))
                 for n in range(robots + 1)]
    return 60 * total[robots - 1] / total[robots]
