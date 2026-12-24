"""Figures in REPORT.md must match the published results."""
import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from reproduce import SCRIPTS, differences, published
from experiments.w13_robustness import CHANGES, enough, run, verdict

HERE = Path(__file__).parent.parent
TEXT = (HERE / "REPORT.md").read_text()


def rows(name, **where):
    with open(HERE / "results" / f"{name}.csv", newline="") as f:
        return [r for r in csv.DictReader(f) if all(r[k] == v for k, v in where.items())]


def one(name, column, **where):
    found = rows(name, **where)
    assert len(found) == 1, (name, where, len(found))
    return float(found[0][column])


class ReportTest(unittest.TestCase):
    def says(self, *texts):
        for text in texts:
            self.assertIn(text, TEXT)

    def test_w1_to_w3(self):
        def wait(staff, column="median"):
            return one("summary", column, staff=staff, recovery_pct="0", recovery_min="0",
                       metric="mean_wait_min")
        self.says(f"中位數是 {wait('10'):.1f} 分鐘，最差的一班 {wait('10', 'max'):.1f} 分鐘",
                  f"12 人時中位數降到 {wait('12'):.1f} 分鐘")

        def charging(strategy, start="full"):
            return one("w2_summary", "median", strategy=strategy, chargers="210", start=start,
                       metric="mean_wait_min")
        self.says(f"平均要等 {charging('A'):.1f} 分鐘", f"降到 {charging('C'):.1f} 分鐘")
        self.assertGreater(charging("C", "random"), charging("A", "random"))

        def line(plan, robots):
            return one("w3_summary", "median", plan=plan, robots=robots, variation="medium",
                       metric="per_hour")
        self.assertEqual([round(line("base", n)) for n in ("24", "48")], [45, 45])
        plans = {r["plan"] for r in rows("w3_summary")} - {"base"}
        self.assertIn(58, [round(line(p, "24")) for p in plans])

    def test_updates(self):
        t1 = one("w7_curve", "exact_released_pct", rule="T1", tests="1000", version="worse")
        self.says(f"失敗率加倍的版本有 {t1:.0f}% 會過關")
        half = [float(r["exact_released_pct"]) for r in rows("w8_release", version="worse", plan="sim")]
        self.assertIn(98, [round(v) for v in half])

        def mean_change(strategy):
            shifts = rows("w5_shifts", strategy=strategy, version="bad",
                          trial="-" if strategy == "A" else "10x60")
            self.assertEqual(len(shifts), 100)
            return sum(float(r["successes_vs_no_update"]) for r in shifts) / 100
        self.says(*(f"{-mean_change(s):,.0f}" for s in "ABC"))

    def test_floor(self):
        locks = rows("w9_locks", kind="size")
        self.assertTrue(all(r["locked"] == r["shifts"] for r in locks if int(r["level"]) >= 30))
        false = one("w11_silence", "exact_false_per_hour", interval_s="10", misses="5", loss="0.05",
                    burst_s="60")
        self.says(f"每小時約 {false:,.0f} 次")

        def completed(mode, traffic):
            return [float(r["median"]) for r in rows("w10_traffic_summary", mode=mode, robots="40",
                                                     metric="completed_pct", traffic=traffic)
                    if r["help_min"] in ("0", "10")]
        self.assertEqual([round(v) for v in completed("shared", "separate")], [37])
        self.assertGreater(completed("separate", "shared")[0], 99.5)

    def test_robustness(self):
        table = rows("w13_verdicts")
        self.assertEqual([r["change"] for r in table], list(CHANGES))
        for k in ("c1", "c2", "c3"):
            self.assertEqual({r[k] for r in table}, {"yes"})
        base, double = table[0], next(r for r in table if r["change"] == "failures x2")

        def span(column, form):
            values = [float(r[column]) for r in table]
            return format(min(values), form), format(max(values), form)
        self.says("每小時多 {} 到 {} 個任務".format(*span("c1_gain", ".0f")),
                  "產量少 {}% 到 {}%".format(*span("output_lost_pct", ".0f")),
                  "時間只占 {}% 到 {}%".format(*span("down_pct", ".1f")),
                  f"只有約 {float(base['down_pct']):.1f}% 的時間故障或維修，"
                  f"產量卻少了約 {float(base['output_lost_pct']):.0f}%",
                  f"{float(base['one_person_move_first']):,.0f} 個任務",
                  "從 {:,.0f} 降到 {:,.0f}，約少 {:.0f}%".format(
                      *(v := [float(r["two_people_on_site"]) for r in (base, double)]),
                      100 * (1 - v[1] / v[0])))
        self.assertEqual({r["change"]: r["best_size"] for r in table if r["best_size"] != "80"},
                         {"battery 240 min": "100"})

    def test_detours(self):
        table = rows("w14_verdicts")
        one_two = {(r["route"], r["first_better"]) for r in table if r["comparison"].startswith("one")}
        self.assertEqual(one_two, {("fixed", "yes"), ("around", "yes"), ("queues", "unclear")})
        same_staff = [r["first_better"] for r in table if not r["comparison"].startswith("one")]
        self.assertEqual(same_staff, ["yes"] * 18)
        self.says("在測過的 18 種比較中都較好", "40、60、80 台都分不出高下")

    def test_base_case_is_w12(self):
        for robots, staff, clear in (("60", "1", "move_first"), ("60", "2", "on_site"),
                                     ("100", "2", "move_first")):
            ours = rows("w13_shifts", change="base", robots=robots, staff=staff, clear=clear)
            w12 = rows("w12_shifts", robots=robots, staff=staff, clear=clear,
                       chargers=str(enough(int(robots))))
            self.assertEqual([r["per_hour"] for r in ours], [r["per_hour"] for r in w12])
            self.assertEqual(len(ours), 30)
        self.assertEqual([enough(n) for n in (20, 40, 60, 80, 100)], [5, 10, 15, 20, 25])

    def test_published_rows_reproduce(self):
        for case in (("repair 20 min", 60, 1, "move_first", 3), ("handling 4 s", 40, 2, "move_first", 9)):
            row = [str(v) for v in run(case)]
            found = rows("w13_shifts", change=row[0], robots=row[1], staff=row[2], clear=row[3], seed=row[4])
            self.assertEqual([list(r.values()) for r in found], [row])

    def test_verdict(self):
        self.assertEqual([verdict(*v) for v in ((3, 2), (1, 2), (-1, 2), (-3, 2))],
                         ["yes", "unclear", "unclear", "no"])

    def test_every_result_belongs_to_one_week(self):
        names = [n for w in SCRIPTS for n in published(w, HERE / "results")]
        self.assertEqual(sorted(names), sorted(p.name for p in (HERE / "results").glob("*")))

    def test_differences_are_found(self):
        with TemporaryDirectory() as a, TemporaryDirectory() as b:
            for folder, files in ((a, {"w2_x": "1", "w2_y": "1", "w2_gone": "1", "w3_x": "1"}),
                                  (b, {"w2_x": "1", "w2_y": "2", "w2_new": "1"})):
                for name, text in files.items():
                    (Path(folder) / name).write_text(text)
            self.assertEqual(differences("w2", Path(a), Path(b)), ["w2_gone", "w2_new", "w2_y"])


if __name__ == "__main__":
    unittest.main()
