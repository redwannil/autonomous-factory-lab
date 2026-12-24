"""Release rules for a new version tested before rollout. Rates are failures per attempt."""
from bisect import bisect_right
from math import exp, lgamma, log, log1p
from random import Random
from typing import NamedTuple

from factory.ota import looks_worse, poisson_tail

OLD = .001           # known failure rate of the current version
LIMIT = .002         # rate that must not be released
RELEASE_RISK = .05   # T2 and T3: chance of releasing a version at LIMIT
BLOCK_RISK = .01     # T3: chance of blocking a version as good as the old one
LONGEST = 100_000    # T3 blocks if still undecided here

FAIL = log(LIMIT / OLD)                          # evidence from one failure
PASS = log1p(-LIMIT) - log1p(-OLD)               # evidence from one success
BLOCK_AT = log((1 - RELEASE_RISK) / BLOCK_RISK)
RELEASE_AT = log(RELEASE_RISK / (1 - BLOCK_RISK))


class Decision(NamedTuple):
    released: bool
    tests: int
    decided: bool    # False when T3 ran out of tests


def t1_limit(tests):
    """Most failures T1 releases: W5's stop rule, block only on evidence of harm."""
    count = 0
    while not looks_worse(tests, count + 1, OLD):
        count += 1
    return count


def t2_limit(tests):
    """Most failures T2 releases: LIMIT must be ruled out. -1 if no result can do that."""
    count = -1
    while 1 - poisson_tail(tests * LIMIT, count + 2) < RELEASE_RISK:
        count += 1
    return count


def failure_times(rate, seed, longest=LONGEST):
    """Test numbers that fail, drawn as geometric gaps."""
    if not 0 < rate < 1:
        raise ValueError("Check failure rate")
    draw, scale = Random(seed).random, log1p(-rate)
    times, at = [], 0
    while True:
        at += int(log(1 - draw()) / scale) + 1
        if at > longest:
            return times
        times.append(at)


def fixed_test(times, tests, limit):
    return Decision(bisect_right(times, tests) <= limit, tests, True)


def sequential_test(times, longest=LONGEST):
    """T3: Wald's sequential test between OLD and LIMIT."""
    evidence, at = 0., 0
    for time in [*times, longest + 1]:
        quiet = time - at - 1                    # successes before this failure
        needed = int((RELEASE_AT - evidence) / PASS)
        needed += evidence + needed * PASS > RELEASE_AT
        if needed <= quiet:
            return Decision(True, at + needed, True)
        if time > longest:
            return Decision(False, longest, False)
        evidence += quiet * PASS + FAIL
        at = time
        if evidence >= BLOCK_AT:
            return Decision(False, at, True)


def exact_fixed(rate, tests, limit):
    """Chance of release: binomial P(failures <= limit)."""
    return sum(exp(lgamma(tests + 1) - lgamma(k + 1) - lgamma(tests - k + 1)
                   + k * log(rate) + (tests - k) * log1p(-rate)) for k in range(limit + 1))


def exact_sequential(rate, longest=LONGEST):
    """Chance of release, mean tests and chance of no decision, by stepping every test."""
    undecided = {0: 1.}                          # failures so far -> probability
    released = mean = 0.
    for n in range(1, longest + 1):
        mean += sum(undecided.values())
        following = {}
        for k, p in undecided.items():
            following[k] = following.get(k, 0.) + p * (1 - rate)
            following[k + 1] = following.get(k + 1, 0.) + p * rate
        undecided = {}
        for k, p in following.items():
            evidence = k * FAIL + (n - k) * PASS
            if evidence <= RELEASE_AT:
                released += p
            elif evidence < BLOCK_AT and p > 1e-18:
                undecided[k] = p
    return released, mean, sum(undecided.values())
