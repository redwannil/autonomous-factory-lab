"""Figures in REPORT.md must match the published results."""
import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from reproduce import SCRIPTS, differences, published
from experiments.w21_move_or_repair import cells, one as shift
from experiments import w23_update_tests as w23, w26_joined as w26, w27_loose_ends as w27
from experiments import w28_last_questions as w28, w29_one_version as w29
from experiments.w24_deadlines import run as due
from experiments.w25_extra_staff import run as helped
from experiments.w23_update_tests import run as update_run
from experiments.w13_robustness import CHANGES, enough, paired, run, verdict
from factory.site import ON_SITE, TOW, Floor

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
        base = table[0]
        self.says(f"只有約 {float(base['down_pct']):.1f}% 的時間故障或維修，"
                  f"產量卻少了約 {float(base['output_lost_pct']):.0f}%")
        self.assertEqual(len(table), 11)         # W12 itself and ten changes
        self.says("✓ 10/10")
        self.assertEqual({r["change"]: r["best_size"] for r in table if r["best_size"] != "80"},
                         {"battery 240 min": "100"})

    def test_detours(self):
        table = rows("w14_verdicts")
        one_two = {(r["route"], r["first_better"]) for r in table if r["comparison"].startswith("one")}
        self.assertEqual(one_two, {("fixed", "yes"), ("around", "yes"), ("queues", "unclear")})
        same_staff = [r["first_better"] for r in table if not r["comparison"].startswith("one")]
        self.assertEqual(same_staff, ["yes"] * 18)
        queues, = rows("w14_summary", robots="60", staff="2", clear="on_site", route="queues")
        lost, left = float(queues["lost_to_failures"]), float(queues["per_hour"])
        self.says(f"機器人會避開故障車和塞車時，仍少約 {100 * lost / (lost + left):.0f}%")

    def test_two_floors(self):
        shifts = {}
        for r in rows("w19_shifts"):
            case = r["robots"], r["staff"], r["clear"], r["route"]
            if r["robots"] in ("26", "38", "51") and r["charging"] == "1" and int(r["seed"]) < 30:
                shifts.setdefault(case, {})[r["seed"]] = float(r["per_hour"])
        wins = 0
        for n in ("26", "38", "51"):
            for route in ("fixed", "around", "queues"):
                for staff in ("1", "2"):
                    a, b = (shifts[n, staff, clear, route] for clear in ("move_first", "on_site"))
                    wins += verdict(*paired([b[s] for s in sorted(b)], [a[s] for s in sorted(a)])) == "yes"
        self.assertEqual(wins, 18)
        self.says("在測過的 36 種比較中全部成立")

    def test_updating_1000_robots(self):
        def value(version, strategy, column="lost_pct"):
            return one("w17_summary", column, site="normal", version=version, strategy=strategy)
        self.says(f"一次全部更新少約 {value('good', 'U1', 'worst_mean_hour_pct'):.0f}%",
                  f"12 小時後才出現的錯誤只少 {value('late bug', 'U7'):.2f}%")
        self.assertEqual([round(value("twice", u)) for u in ("U3", "U1")], [15, 18])
        self.assertTrue(all(value("twice", u) < .15 for u in ("U4", "U5", "U6", "U7")))
        early = [value("late bug", f"U{k}") for k in range(1, 7)]
        self.assertEqual((round(min(early)), round(max(early))), (21, 43))
        in_time = [value("good", u, "within_24h_pct") for u in ("U4", "U5", "U6", "U7")]
        self.assertEqual({round(v) for v in in_time}, {96, 97})
        nominal = [float(r["stopped_pct"]) for r in rows("w17_false_stops", compares_with="0.10%")]
        self.assertGreater(min(nominal), 90)

    def test_problems_together(self):
        def share(scenario, column):
            return one("w16_together", column, site="ample", scenario=scenario)
        self.says(f"一起發生卻少約 {share('all', 'within_all_pct'):.0f}%",
                  f"老機器人單獨只少 {share('old robots', 'alone_pct'):.1f}%，和其他問題一起時少 "
                  f"{share('old robots', 'within_all_pct'):.1f}%")
        alone = [float(r["alone_pct"]) for r in rows("w16_together", site="ample") if r["scenario"] != "all"]
        self.assertEqual((len(alone), max(alone) < 4), (13, True))

    def test_base_case_is_w12(self):
        for robots, staff, clear in (("60", "1", "move_first"), ("60", "2", "on_site"),
                                     ("100", "2", "move_first")):
            ours = rows("w13_shifts", change="base", robots=robots, staff=staff, clear=clear)
            w12 = rows("w12_shifts", robots=robots, staff=staff, clear=clear,
                       chargers=str(enough(int(robots))))
            self.assertEqual([r["per_hour"] for r in ours], [r["per_hour"] for r in w12])
            self.assertEqual(len(ours), 30)
        self.assertEqual([enough(n) for n in (20, 40, 60, 80, 100)], [5, 10, 15, 20, 25])

    def test_second_model(self):
        def lost(setting, way):
            return one("w21_summary", "lost_pct", setting=setting, way=way)

        def gain(setting):
            return one("w21_summary", "gain_over_on_site_pct", setting=setting, way="tow")
        send = lost("robots are sent to closed stops", "on_site") - lost("base", "on_site")
        self.says(f"修 10 分鐘時只多約 {gain('base'):.1f}%", f"多約 {send:.0f}%")
        self.assertEqual([r["result"] for r in rows("w21_claims")], ["yes"] * 4)
        text = (HERE / "docs/findings/W21-move-or-repair.md").read_text()
        for minutes in (1, 2, 5, 10, 20, 40):
            line, = [t for t in text.split("\n") if t.startswith(f"| {minutes} 分 min |")]
            for zone, cell in zip(("0", "1", "3", "whole"), line.split("|")[2:]):
                row, = rows("w21_summary", setting=f"zone {zone}, repair {minutes} min", way="tow")
                shown = cell.strip().strip("*").replace("−", "-").split(" ±")
                for value, column in zip(shown, ("gain_over_on_site_pct", "gain_margin")):
                    self.assertAlmostEqual(float(value), float(row[column]), delta=.051)
                self.assertEqual("**" in cell, row["better_than_on_site"] != "unclear")
        self.assertEqual({r["shape"] for r in rows("w20_shapes", moving="PIBT")}, {"still rising"})
        old = rows("w20_shapes", moving="no following, fixed routes")
        self.assertEqual(sorted(round(float(r["per_100_cells"])) for r in old), [8, 15, 15])

    def test_measured_faults(self):
        def wait(failures, staff):
            return one("w22_staff", "median_mean_wait_min", failures=failures, staff=staff)
        real = "+ 2 min to get there"
        self.says(f"中位數變成 {wait(real, '12'):.1f} 分鐘；16 人才降到 {wait(real, '16'):.1f}")
        self.assertEqual([r["result"] for r in rows("w22_claims")], ["yes"] * 5)
        for staff in ("10", "12"):               # the first row is W1
            self.assertAlmostEqual(wait("W1: every repair 10 min", staff), one(
                "summary", "median", staff=staff, recovery_pct="0", recovery_min="0",
                metric="mean_wait_min"), delta=.006)
        for r in rows("w22_models", model="W16"):
            self.assertEqual(float(r["alone_pct"]),
                             one("w16_together", "alone_pct", site="ample", scenario=r["scenario"]))
        night = {"site": "ample", "scenario": "few staff at night"}
        self.says(f"降到 {one('w22_scenarios', 'alone_pct', site='ample', scenario='all'):.1f}%，夜班減員由 "
                  f"{one('w22_scenarios', 'alone_pct', **night):.1f}% 變 "
                  f"{one('w22_scenarios', 'within_all_pct', **night):.1f}%")

    def test_update_checks(self):
        def stopped(cluster, strategy):
            return one("w23_clusters", "stopped_pct", cluster=cluster, strategy=strategy)
        self.says(f"會誤停 {stopped('2', 'U7'):.0f}% 的好版本，每群 5 台時 {stopped('5', 'U7'):.0f}%")
        self.assertLessEqual(max(stopped(c, "U9") for c in "125"), 1)
        few, many = (one("w23_held", "lost_pct", held=h, version="late bug") for h in ("30", "400"))
        self.says(f"只留 30 台舊版少 {few:.1f}%，留 400 台少 {many:.1f}%")
        self.assertEqual([r["result"] for r in rows("w23_claims")], ["yes", "yes", "yes", "no", "yes"])
        name = "U9"
        found, = rows("w23_shifts", site="normal", strategy=name, version="twice", seed="2001")
        got = update_run((w23.NORMAL, *w23.STRATEGIES[name], w23.BUGS["twice"], 2., 2001))
        self.assertEqual([str(v) for v in got[:4]], list(found.values())[4:8])

    def test_deadlines(self):
        def late(dispatch, way="on_site", load="3200", repair="10"):
            return one("w24_summary", "late_pct", jobs_per_hour=load, repair_min=repair, dispatch=dispatch, way=way)
        four = "wait, 4 at a time"
        self.says(f"有 {late('send'):.1f}% 的任務遲到，等開放再派並限制台數是 {late(four):.1f}%")
        self.assertEqual([r["result"] for r in rows("w24_claims")], ["yes", "unclear", "yes", "yes"])
        text = (HERE / "docs/findings/W24-deadlines.md").read_text()
        for load in ("2500", "3200", "3800"):
            for repair in ("10", "40"):
                line, = [t for t in text.split("\n") if t.startswith(f"| {int(load):,} | {repair} 分")]
                cells = [float(c.strip(" *%")) for c in line.split("|")[3:7]]
                want = [late(d, load=load, repair=repair) for d in ("send", "wait", four)]
                for got, value in zip(cells, [*want, late(four, "tow", load, repair)]):
                    self.assertAlmostEqual(got, value, delta=.051)
        found, = rows("w24_shifts", jobs_per_hour="3200", repair_min="10", dispatch=four, way="tow", seed="3")
        self.assertEqual([str(round(v, 3)) for v in due((3200, 10, four, "tow", 3))], list(found.values())[5:])

    def test_extra_staff(self):
        def lost(call, version="late bug"):
            return one("w25_summary", "lost_pct", call=call, version=version)
        usual = "40 waiting, 26 people, 60 min"
        self.says(f"損失由 {lost('no help'):.1f}% 降到 {lost(usual):.1f}%",
                  f"仍少 {lost('update stops, 26 people, 60 min'):.1f}%")
        self.assertEqual([r["result"] for r in rows("w25_claims")], ["yes", "yes", "no", "yes", "yes"])
        found, = rows("w25_runs", call=usual, version="late bug", seed="4002")
        self.assertEqual([str(round(v, 2)) for v in helped((usual, "late bug", 4002))], list(found.values())[3:])

    def test_joined_models(self):
        def lost(floor, strategy="U9", help="no"):
            return one("w26_updates", "lost_pct", floor=floor, strategy=strategy, help=help, version="late bug")
        idle = [one("w26_staff", "lost_pct", floor=f, staff="13") for f in ("on site", "tow")]
        self.says(f"同樣的錯誤少 {lost('on site'):.1f}%，不是 {lost('no map'):.1f}%",
                  f"可壓到 {lost('on site', 'U9, 200 held', 'yes'):.1f}%",
                  f"擋路讓全廠少 {idle[0]:.1f}%，先拖走只少 {idle[1]:.1f}%")
        self.assertEqual({r["result"] for r in rows("w26_claims")}, {"yes"})
        for way, floor in (("on_site", ON_SITE), ("tow", TOW)):
            self.assertEqual(floor, Floor(tuple((float(r["standing"]), float(r["output_per_working_robot"]))
                                                for r in rows("w26_curves", way=way)), way == "tow"))
        # The curves in the file are those that the site used
        share = tuple((float(r["standing"]), float(r["output_per_working_robot"]))
                      for r in rows("w26_curves", way="on_site"))
        got = [w26.site((w26.Floor(share), "no update", "good", False, 13, s))[0]
               / w26.site((None, "no update", "good", False, 13, s))[0] for s in range(4300, 4306)]
        self.assertAlmostEqual(100 * (1 - sum(got) / len(got)), idle[0], delta=.6)

    def test_loose_ends(self):
        most = one("w27_charging", "against_100pct_240_pct", charging="slower above 80%, 80%", chargers="180")
        halted = one("w27_halt", "runs_at_a_standstill", robots="400", dead_ends_can_be_goals="yes")
        long = [one("w27_crew", "against_2_on_site_pct", robots=n, repair_min="40", way="1 towing")
                for n in ("60", "100", "140")]
        self.says(f"180 座樁比充滿時的 240 座多做 {most:.1f}%", f"400 台的班次就有 {halted:.0f}% 在",
                  f"平均修 40 分鐘時多 {min(long):.1f}–{max(long):.1f}%")
        self.assertEqual({r["result"] for r in rows("w27_claims")}, {"yes"})
        got = [w27.site(("slower above 80%, 80%", n, "", s))[0] for n in (180, 240) for s in range(4400, 4402)]
        for i, n in enumerate(("180", "240")):
            self.assertAlmostEqual(sum(got[2 * i:2 * i + 2]) / 2 / one(
                "w27_charging", "jobs", charging="slower above 80%, 80%", chargers=n), 1, delta=.005)

    def test_last_questions(self):
        found = {r["floor"]: float(r["one_first_gain_pct"]) for r in rows("w28_floors")}
        tie, *others = found.values()
        self.assertLess(tie, 3)
        self.says(f"又較好 {min(others):.1f}–{max(others):.1f}%")
        self.assertEqual({r["result"] for r in rows("w28_claims")}, {"yes"})
        with open(HERE / "results" / "w28_floors.csv", newline="") as f:
            floor = list(csv.DictReader(f))[3]
        got = [w28.shift((floor["floor"], "no failures", s)) for s in range(4900, 4906)]
        self.assertAlmostEqual(sum(got) / len(got) / float(floor["no_failures_per_hour"]), 1, delta=.05)

    def test_one_version(self):
        def late(way, share="no"):
            return one("w29_ways", "late_jobs", setting="base", fleets_share_jobs=share, way=way)
        night, loaded = late("all, at night"), late("all, at night, loaded before")
        self.says(f"約 {night / 1e4:.1f} 萬件任務遲到，白天約 {late('all, by day') / 1e4:.1f} 萬件",
                  f"可少 {100 * (1 - loaded / night):.0f}%")
        self.assertEqual(late("one by one, at night", "yes"), 0)
        self.assertEqual([r["result"] for r in rows("w29_claims")], ["no", "yes", "yes", "yes", "yes"])
        key = tuple(sorted({"shared": False}.items()))
        got = [w29.run((key, w29.WAYS["all, at night"], s)).late for s in range(5000, 5006)]
        self.assertAlmostEqual(sum(got) / len(got) / night, 1, delta=.1)

    def test_second_model_rows_reproduce(self):
        for name, way, seed in (("base", "tow", 0), ("zone 3, repair 20 min", "aside", 7),
                                ("windowed A*", "on_site", 3)):
            found, = rows("w21_shifts", setting=name, way=way, seed=str(seed))
            self.assertEqual([str(round(v, 3)) if isinstance(v, float) else str(v)
                              for v in shift((name, way, seed, cells()[name]))], list(found.values()))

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
