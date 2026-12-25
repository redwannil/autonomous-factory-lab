"""What a control room can tell from position reports that arrive only now and then."""
from math import exp, inf
from random import Random

from factory.fleet import WARMUP, stuck
from factory.interop import HELP, vendor

BURST = 60            # mean seconds of an outage when losses come in bursts


class Channel:
    """One robot's link. burst 0 loses reports one by one; else in outages of that mean."""

    def __init__(self, loss, burst, draw):
        if not 0 <= loss < 1 or burst < 0:
            raise ValueError("Check loss and burst")
        self.loss, self.burst, self.draw = loss, burst, draw
        if burst and loss:
            self.up = burst * (1 - loss) / loss          # mean seconds between outages
            self.down = draw.random() < loss
            self.until = self._stay()

    def _stay(self):
        return self.draw.expovariate(1 / (self.burst if self.down else self.up))

    def lost(self, at):
        """Is a report sent at this second lost? Call with increasing times."""
        if not self.loss:
            return False
        if not self.burst:
            return self.draw.random() < self.loss
        while self.until <= at:
            self.down = not self.down
            self.until += self._stay()
        return self.down


# P1: a robot goes silent. The alarm is raised when `misses` reports in a row did not come.

def keep_lost(interval, loss, burst):
    """Chance that the report after a lost one is lost too, and after a received one."""
    fade = exp(-interval / burst / (1 - loss)) if burst else 0.
    return loss + (1 - loss) * fade, loss * (1 - fade)


def exact_false_alarms(interval, misses, loss, burst):
    """Per robot and hour: a received report followed by `misses` lost ones."""
    again, first = keep_lost(interval, loss, burst)
    return 3600 / interval * (1 - loss) * first * again ** (misses - 1)


def exact_silence_delay(interval, misses, loss, burst):
    """Mean seconds from a robot stopping at a random moment to the alarm.

    Reports lost just before the stop count too; the delay is 0 if they already did it.
    """
    again, first = keep_lost(interval, loss, burst)
    mean = 0.
    for before in range(misses):
        chance = 1 - loss if before == 0 else (1 - loss) * first * again ** (before - 1)
        # `before` lost reports in a row, the one ahead of them received
        mean += chance * (interval / 2 + (misses - 1 - before) * interval)
    return mean


def count_false_alarms(interval, misses, loss, burst, robots, hours, seed):
    """Simulated false alarms for each value in `misses`, all robots working all the time."""
    counts = dict.fromkeys(misses, 0)
    for robot in range(robots):
        draw = Random(f"silence-{seed}-{robot}")
        channel, at = Channel(loss, burst, draw), draw.random() * interval
        end = at + interval * (max(misses) + 1)          # counting starts after a lead-in, so that
        start, run = end, None                           # outages already under way are not alarms
        end += hours * 3600
        while at < end:
            if not channel.lost(at):
                run = 0
            elif run is not None:
                run += 1
                if run in counts and at >= start:
                    counts[run] += 1
            at += interval
    return counts


def silence_delays(interval, misses, loss, burst, stops, seed):
    """Simulated delays after `stops` stops."""
    delays = []
    draw = Random(f"stops-{seed}")
    for _ in range(stops):
        channel, first, run = Channel(loss, burst, draw), draw.random() * interval, 0
        for i in range(misses):                          # the last reports before the stop
            run = run + 1 if channel.lost(first + i * interval) else 0
        stopped = first + (misses - 1) * interval + draw.random() * interval
        after = first + (2 * misses - 1 - run) * interval
        delays.append(max(0., after - stopped) if run < misses else 0.)
    return delays


# P2: robots of both vendors block each other. The alarm is raised for a travelling robot whose
# received reports show the same cell for `still` ticks. Ticks are W9's, 2 seconds.

class Monitor:
    """Follows the reports of W9's fleet, raises alarms and sends people."""

    def __init__(self, robots, interval, still, loss=0., burst=0, seed=0, help_ticks=HELP,
                 warmup=WARMUP):
        if interval < 1 or still < 1:
            raise ValueError("Check interval and threshold")
        draw = Random(f"reports-{seed}")
        self.interval, self.still, self.help, self.warmup = interval, still, help_ticks, warmup
        self.turn = [[] for _ in range(interval)]        # robots reporting at each tick of a cycle
        for r in range(robots):
            self.turn[draw.randrange(interval)].append(r)
        self.channels = [Channel(loss, burst, Random(f"link-{seed}-{r}")) for r in range(robots)]
        self.last = [None] * robots                      # (cell, tick first seen there), travelling
        self.cells, self.going = None, set()             # what really happens, for judging only:
        self.moved = [0] * robots                        # when each last moved or set off
        self.calls = {}                                  # robot -> (alarm tick, tick help arrives)
        self.alarms = []                                 # (tick, robot, whether a real jam)
        self.delays = []                                 # ticks from a ring forming to its alarm

    def see(self, now, position, target, blockers):
        """Called every tick with the real state; only reports that get through are used."""
        if self.cells is not None:
            for r, (old, new) in enumerate(zip(self.cells, position)):
                if old != new:
                    self.moved[r] = now
                    self.calls.pop(r, None)              # nothing left to do there
        for r in target.keys() - self.going:
            self.moved[r] = now
        self.cells, self.going = tuple(position), set(target)
        for r in [r for r, call in self.calls.items() if call[1] == now]:
            wants, owner = blockers()
            if not self.leads_to(r, wants, owner, stuck(wants, owner)):   # came for nothing: watch it afresh
                del self.calls[r]
                self.last[r] = None
        for r in self.turn[now % self.interval]:
            if self.channels[r].lost(2 * now):
                continue
            if r not in target:
                self.last[r] = None
            elif self.last[r] is None or self.last[r][0] != position[r]:
                self.last[r] = position[r], now
            elif now - self.last[r][1] >= self.still and r not in self.calls:
                self.calls[r] = now, now + self.help
                wants, owner = blockers()
                ring = self.leads_to(r, wants, owner, stuck(wants, owner))
                self.alarms.append((now, r, len({vendor(q) for q in ring}) > 1))

    @staticmethod
    def leads_to(robot, wants, owner, held):
        """The ring this robot is in or queues behind; empty if it can still get away."""
        if robot not in held:
            return ()
        path = []
        while robot not in path:
            path.append(robot)
            robot = owner[wants[robot][0]]
        return path[path.index(robot):]

    def due(self, now, ring, wants, owner, expected):
        """When help reaches this ring. `expected` is set while someone is already on the way."""
        held, members = stuck(wants, owner), set(ring)
        here = [r for r in self.calls if set(self.leads_to(r, wants, owner, held)) == members]
        if not here:
            return inf if expected is None else expected
        raised, arrives = min(self.calls[r] for r in here)
        if expected in (None, inf) and now >= self.warmup:
            self.delays.append(max(0, raised - max(self.moved[r] for r in ring)))
        arrives = arrives if expected is None else min(arrives, expected)
        if arrives <= now:                       # solved here, so everyone called to it leaves
            for r in here:
                del self.calls[r]
                self.last[r] = None
        return arrives
