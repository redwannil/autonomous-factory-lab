"""Finite fleet, one shift, FIFO human intervention. Times in minutes."""
from heapq import heapify, heapreplace
from random import Random


def simulate(robots=1000, staff=10, failure=.001, minutes=1200, seed=42):
    if min(robots, staff, minutes) < 1 or not 0 <= failure <= 1:
        raise ValueError("Check fleet, staff, duration and probability")
    rng = Random(seed)
    workers = [0] * staff
    # Each active robot completes one attempt per minute.
    events = [1] * robots
    heapify(events)
    failures = attempts = wait = 0
    while events[0] <= minutes:
        t = events[0]
        attempts += 1
        if rng.random() < failure:
            failures += 1
            start = max(t, workers[0])
            wait += start - t
            t = start + 10
            heapreplace(workers, t)
        heapreplace(events, t + 1)
    return attempts - failures, failures, round(wait / max(1, failures), 2)


if __name__ == "__main__":
    print("staff,successes,failures,mean_wait_min")
    for count in (8, 10, 12):
        print(count, *simulate(staff=count), sep=",")
