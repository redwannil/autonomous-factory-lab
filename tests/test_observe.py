import csv
import unittest
from pathlib import Path
from random import Random

from factory.interop import simulate_interop
from factory.observe import (Channel, Monitor, count_false_alarms, exact_false_alarms, exact_silence_delay)
from experiments.w11_observe import (BURSTS, INTERVALS, KEY, LOSSES, METRICS, MISSES, SEEDS, SIM_HOURS,
                                 jam_cases, jam_row, silence_row)

RESULTS = Path(__file__).parent.parent / "results"


def published(name):
    with open(RESULTS / name, newline="") as f:
        return list(csv.DictReader(f))


class Recorder(Monitor):
    """Also keeps the true state, so that alarms can be worked out separately."""

    def see(self, now, position, target, blockers):
        self.states = getattr(self, "states", [])
        self.states.append([(position[r], r in target) for r in range(len(position))])
        super().see(now, position, target, blockers)


class ObserveTest(unittest.TestCase):
    def test_formulas_by_hand(self):
        # 10% lost one by one, every 60 s, two in a row: 60 x 0.9 x 0.1 x 0.1 an hour.
        self.assertAlmostEqual(exact_false_alarms(60, 2, .1, 0), .54)
        # No loss: half an interval to the first missing report, then one more.
        self.assertAlmostEqual(exact_silence_delay(10, 2, 0, 0), 15)
        # 90%: 15 s; 9%: one was already lost, 5 s; else at once.
        self.assertAlmostEqual(exact_silence_delay(10, 2, .1, 0), .9 * 15 + .09 * 5)
        # Very long outages: an alarm for each, once every mean up time plus down time.
        self.assertAlmostEqual(exact_false_alarms(1, 2, .5, 1e5), 3600 / 2e5, places=4)

    def test_channel_loses_the_stated_share(self):
        for burst in (0, 10):
            channel = Channel(.2, burst, Random(1))
            lost = [channel.lost(t) for t in range(0, 400_000, 2)]
            self.assertAlmostEqual(sum(lost) / len(lost), .2, delta=.01)

    def test_no_loss_no_false_alarm(self):
        self.assertEqual(count_false_alarms(10, (2, 3), 0, 0, 20, 1, 0), {2: 0, 3: 0})

    def test_simulation_agrees_with_formulas(self):
        rows = published("w11_silence.csv")
        self.assertEqual(len(rows), len(INTERVALS) * len(LOSSES) * len(BURSTS) * len(MISSES))
        for r in rows:
            with self.subTest(**{k: r[k] for k in ("interval_s", "misses", "loss", "burst_s")}):
                exact = float(r["exact_false_per_hour"]) * SIM_HOURS
                self.assertAlmostEqual(float(r["false_per_hour"]) * SIM_HOURS, exact,
                                       delta=4.5 * exact ** .5 + 3)
                self.assertAlmostEqual(float(r["mean_delay_s"]), float(r["exact_mean_delay_s"]),
                                       delta=.05 * int(r["interval_s"]) * int(r["misses"]) ** .5 + .1)

    def test_perfect_reports_match_the_true_state(self):
        monitor = Recorder(40, 1, 12, help_ticks=10 ** 6)        # nobody ever arrives
        simulate_interop("shared", 40, .8, seed=3, shared_traffic=False, monitor=monitor)
        expected = []
        for r in range(40):
            since = None
            for now, state in enumerate(monitor.states):
                cell, travelling = state[r]
                if not travelling:
                    since = None
                elif since is None or since[0] != cell:
                    since = cell, now
                elif now - since[1] == 12:
                    expected.append((now, r))
        self.assertGreater(len(expected), 10)
        self.assertEqual(sorted(a[:2] for a in monitor.alarms), sorted(expected))

    def test_ring_by_hand(self):
        # W10's 2x2 ring. Pickups end at 5, alarms at 15, help at 45; turned at the checks at 50
        # and 60, dropped off by 66.
        work = {"jobs": [(0, c, c ^ 3, 0) for c in range(4)], "starts": [0, 1, 2, 3], "warmup": 0,
                "size": 2, "shared_traffic": False}
        for ticks, done in ((65, 0), (66, 4)):
            monitor = Monitor(4, 1, 10, help_ticks=30, warmup=0)
            fleet = simulate_interop("shared", 4, 1, monitor=monitor, ticks=ticks, **work)[0]
            self.assertEqual(fleet.done, done)
        self.assertEqual([a for a in monitor.alarms], [(15, r, True) for r in range(4)])
        self.assertEqual(monitor.delays, [10])                   # wanting to move from tick 5

    def test_monitor_off_is_w10(self):
        w10 = {r["robots"]: r["median"] for r in published("w10_traffic_summary.csv")
               if (r["mode"], r["traffic"], r["help_min"], r["metric"])
               == ("shared", "separate", "2", "per_hour")}
        w11 = {r["robots"]: r["median"] for r in published("w11_jam_summary.csv")
               if (r["interval_s"], r["help_min"], r["metric"]) == ("0", "2", "per_hour")}
        self.assertEqual(w11, {n: w10[n] for n in w11})
        self.assertEqual(len(w11), 4)

    def test_published_rows_reproduce(self):
        rows = published("w11_jam_shifts.csv")
        self.assertEqual(len(rows), len(jam_cases()) * len(SEEDS))
        for i in (7, -2):
            case = jam_cases()[i]
            row = [str(v) for v in jam_row((case, 4))]
            want = [r for r in rows if [r[k] for k in (*KEY, "seed")] == row[:len(KEY) + 1]]
            self.assertEqual([want[0][m] for m in METRICS], row[len(KEY) + 1:])
        with open(RESULTS / "w11_silence.csv", newline="") as f:
            table = list(csv.reader(f))
        for row in silence_row((60, .2, 300)):
            self.assertIn([str(v) for v in row], table)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            Channel(1, 0, Random(0))
        with self.assertRaises(ValueError):
            Monitor(5, 0, 10)


if __name__ == "__main__":
    unittest.main()
