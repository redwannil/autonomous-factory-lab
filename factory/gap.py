"""What happens to W7's release rules when the test site differs from the field."""
from functools import lru_cache
from math import exp, lgamma, log, log1p

from factory.regression import LIMIT, OLD, RELEASE_RISK

RATIO = LIMIT / OLD  # side by side: a new version failing twice as often must not pass


def site_rates(field, scale=1., missed=0.):
    """Failure rates (old, new) seen at the test site.

    scale: G1, multiplies every version. missed: G2, share of the new version's
    extra failures that never appear in testing.
    """
    if scale <= 0 or not 0 <= missed <= 1 or not 0 < field < 1:
        raise ValueError("Check field rate, scale and missed share")
    extra = max(0., field - OLD)
    return OLD * scale, (field - extra * missed) * scale


def binomial(n, k, p):
    return exp(lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1) + k * log(p) + (n - k) * log1p(-p))


@lru_cache(maxsize=None)
def side_limit(total):
    """Most new-version failures allowed when both versions together failed `total` times.

    With equal test counts, a new version at RATIO times the old rate has each failure
    with probability RATIO / (1 + RATIO). -1 if no split can rule that out.
    """
    share, below, limit = RATIO / (1 + RATIO), 0., -1
    for k in range(total + 1):
        below += binomial(total, k, share)
        if below >= RELEASE_RISK:
            break
        limit = k
    return limit


def side_by_side(old_failures, new_failures):
    return new_failures <= side_limit(old_failures + new_failures)


def exact_side_by_side(old_rate, new_rate, tests):
    """Chance of release with `tests` attempts of each version."""
    released = 0.
    allowed, below = -1, 0.                      # below = P(new failures <= allowed)
    mean = tests * old_rate
    for old in range(int(mean + 12 * mean ** .5 + 20)):
        # More old failures never allow fewer new ones, so `allowed` only grows.
        while side_by_side(old, allowed + 1):
            allowed += 1
            below += binomial(tests, allowed, new_rate)
        released += binomial(tests, old, old_rate) * below
    return released
