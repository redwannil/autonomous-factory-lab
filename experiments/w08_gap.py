"""Regenerate results/w8_* for E31-E33: python3 -m experiments.w08_gap.

Reads the published W5-W7 results for rollout losses and the test matrix.
"""
import csv
from bisect import bisect_right
from multiprocessing import Pool
from pathlib import Path

from experiments.w01_staffing import write_csv
from factory.gap import exact_side_by_side, side_by_side, site_rates
from experiments.w03_line import lane_plot
from factory.regression import exact_fixed, failure_times, t1_limit, t2_limit
from experiments.w07_regression import FLOWS, VERSIONS

RESULTS = Path(__file__).parent.parent / "results"
SIM_TESTS = 20_000
SIDE_TESTS = (20_000, 60_000)
REAL_TESTS = (1000, 3000, 10_000)
# (scale, missed)
GAPS = {"none": (1, 0), "scale0.5": (.5, 0), "scale0.75": (.75, 0), "scale1.5": (1.5, 0),
        "scale2": (2, 0), "missed50": (1, .5), "missed90": (1, .9), "missed100": (1, 1)}
CHECKS = ["sim", *(f"side{n}" for n in SIDE_TESTS), *(f"real{n}" for n in REAL_TESTS)]
PLANS = {"none": (), "sim": ("sim",), "side20000": ("side20000",), "side60000": ("side60000",),
         "real3000": ("real3000",), "sim+real1000": ("sim", "real1000"),
         "sim+real3000": ("sim", "real3000"), "sim+real10000": ("sim", "real10000"),
         "side60000+real3000": ("side60000", "real3000")}


def exact_checks(gap, version):
    field = VERSIONS[version]
    old, new = site_rates(field, *GAPS[gap])
    out = {"sim": exact_fixed(new, SIM_TESTS, t2_limit(SIM_TESTS))}
    out |= {f"side{n}": exact_side_by_side(old, new, n) for n in SIDE_TESTS}
    out |= {f"real{n}": exact_fixed(field, n, t1_limit(n)) for n in REAL_TESTS}
    return out


def flow_checks(gap, version, seed):
    """One new version going through every check; simulation flows are W7's."""
    field = VERSIONS[version]
    old, new = site_rates(field, *GAPS[gap])
    longest = max(SIDE_TESTS)
    new_times = failure_times(new, seed, longest)
    old_times = failure_times(old, f"old-{seed}", longest)
    real_times = failure_times(field, f"real-{seed}", max(REAL_TESTS))
    out = {"sim": bisect_right(new_times, SIM_TESTS) <= t2_limit(SIM_TESTS)}
    out |= {f"side{n}": side_by_side(bisect_right(old_times, n), bisect_right(new_times, n))
            for n in SIDE_TESTS}
    out |= {f"real{n}": bisect_right(real_times, n) <= t1_limit(n) for n in REAL_TESTS}
    return out


def scenario_rows(case):
    gap, version = case
    exact = exact_checks(gap, version)
    counts = dict.fromkeys(PLANS, 0)
    for seed in range(FLOWS):
        passed = flow_checks(gap, version, seed)
        for name, checks in PLANS.items():
            counts[name] += all(passed[c] for c in checks)
    rows = []
    for name, checks in PLANS.items():
        chance = 1.
        for c in checks:                         # checks use independent tests
            chance *= exact[c]
        rows.append([gap, version, name, FLOWS, round(100 * counts[name] / FLOWS, 2),
                     round(100 * chance, 2)])
    return rows


def published(name):
    with open(RESULTS / name, newline="") as f:
        return list(csv.DictReader(f))


def grade(reduction):
    return "strong" if reduction >= 80 else "partial" if reduction >= 20 else "weak"


def matrix_rows(released):
    """Risk x defence: percent of bad releases blocked, or of the added loss avoided."""
    rollout = {r["version"]: r for r in published("w7_rollout.csv")}
    w6 = {(r["faults"], r["version"]): r for r in published("w6_compare.csv")}

    def blocked(gap, version, plan):
        return 100 - released[gap, version, plan]

    def gated(version):
        r = rollout[version]
        return 100 * (1 - int(r["gated_change"]) / int(r["all_at_once_change"]))

    def dual(version, faults):
        """Loss avoided by R2 against R1; for faults, only the loss the fault adds."""
        base = w6["none", version]
        r1, r2 = (int(w6[faults, version][k]) - (int(base[k]) if faults != "none" else 0)
                  for k in ("r1_change", "r2_change"))
        return 100 * (1 - r2 / r1)

    rows = []

    def add(risk, defence, reduction):
        rows.append([risk, defence, "" if reduction is None else round(reduction, 1),
                     "untested" if reduction is None else grade(reduction)])

    for version in ("bad", "worse", "borderline"):
        for plan in ("sim", "side60000", "real3000"):
            add(version, plan, blocked("none", version, plan))
        add(version, "gated", gated(version))
        add(version, "dual", dual(version, "none") if version != "borderline" else None)
    for gap in ("scale0.5", "missed100"):
        for plan in ("sim", "side60000", "real3000"):
            add(f"{gap}, worse", plan, blocked(gap, "worse", plan))
        add(f"{gap}, worse", "gated", gated("worse"))
        add(f"{gap}, worse", "dual", None)
    for faults in ("install", "rollback", "offline"):
        for plan in ("sim", "side60000", "real3000", "gated"):
            add(f"{faults} fault, worse", plan, None)
        add(f"{faults} fault, worse", "dual", dual("worse", faults))
    return rows


def main():
    cases = [(g, v) for g in GAPS for v in VERSIONS]
    with Pool() as pool:
        rows = [r for part in pool.map(scenario_rows, cases, chunksize=1) for r in part]
    write_csv("w8_release.csv", ["gap", "version", "plan", "flows", "released_pct",
                                 "exact_released_pct"], rows)
    released = {tuple(r[:3]): r[5] for r in rows}
    change = {r["version"]: r for r in published("w7_rollout.csv")}
    write_csv("w8_combined.csv", ["gap", "version", "plan", "expected_change_all_at_once",
                                  "expected_change_gated"],
              [[g, v, p, *(round(chance / 100 * int(change[v][k]))
                           for k in ("all_at_once_change", "gated_change"))]
               for (g, v, p), chance in released.items()])
    write_csv("w8_matrix.csv", ["risk", "defence", "reduction_pct", "grade"], matrix_rows(released))

    names = {"無差距": "none", "偏差×0.5": "scale0.5", "偏差×0.75": "scale0.75",
             "偏差×1.5": "scale1.5", "偏差×2": "scale2", "漏掉 50%": "missed50",
             "漏掉 90%": "missed90", "漏掉 100%": "missed100"}
    plans = ("sim", "side60000", "sim+real10000")
    lanes = [("模擬 2 萬次 · sim", "a"), ("並排各 6 萬次 · side by side", "b"),
             ("模擬+實機 1 萬次 · sim + real", "c")]
    percent = [(v, f"{v}%") for v in range(0, 101, 20)]
    axis = "放行機率 · Chance of release"
    for name, version, title, subtitle in (
            ("w8_worse.svg", "worse", "環境有差距時，模擬會放行稍差的版本 · Gaps let the worse version through",
             "稍差（0.2%），越低越好；列為差距種類 · Lower is better; rows: site scale, missed share"),
            ("w8_same.svg", "same", "環境太嚴格時，好的版本也過不了 · A harsh site blocks good versions",
             "相同（0.1%），越高越好；列為差距種類 · Higher is better; rows: site scale, missed share")):
        lane_plot(name, title, subtitle, axis, list(names), "", lanes, 220,
                  lambda row, k: released[names[row], version, plans[k]], percent, 108)
    rows3 = {"不測試": "none", "模擬": "sim", "並排 6 萬": "side60000", "+實機 3 千": "sim+real3000",
             "+實機 1 萬": "sim+real10000"}
    versions = ("borderline", "worse", "bad")
    lane_plot("w8_missed.svg", "測不到的問題，要靠實機與分批更新 · Hidden faults need real robots and a gate",
              "新問題完全測不到時的預期損失，之後分批更新 · Expected loss, all extra faults missed, gated rollout",
              "預期損失（千次）· Expected loss (thousand)", list(rows3), "",
              [("難判斷 · borderline", "a"), ("稍差 · worse", "b"), ("很差 · bad", "c")], 170,
              lambda row, k: -released["missed100", versions[k], rows3[row]] / 100
              * int(change[versions[k]]["gated_change"]) / 1000,
              [(v, v) for v in range(0, 31, 5)], 32)


if __name__ == "__main__":
    main()
