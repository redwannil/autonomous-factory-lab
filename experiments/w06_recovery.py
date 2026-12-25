"""Regenerate results/w6_* for E23-E24: python3 -m experiments.w06_recovery."""
from math import sqrt
from multiprocessing import Pool

from experiments.w01_staffing import summarize, write_csv
from experiments.w03_line import lane_plot
from factory.ota import simulate_ota
from factory.recovery import simulate_recovery
from factory.reliability import percentile

SEEDS = range(100)
DESIGNS = ("R1", "R2", "R3")
VERSIONS = {"better": .0005, "worse": .002, "bad": .005}
# (install failure, rollback failure, offline)
FAULTS = {"none": (0, 0, 0), "normal": (.01, .01, .05), "severe": (.05, .05, .2),
          "install": (.05, 0, 0), "rollback": (0, .05, 0), "offline": (0, 0, .2)}
HEADER = ["design", "version", "faults", "seed", "successes", "failures", "mean_wait_min",
          "p95_wait_min", "waiting_at_close", "exposed_robots", "stop_batch", "stop_minute",
          "reflashes", "self_reverts", "human_minutes", "on_new_at_close", "unrecovered",
          "recovery_min", "successes_vs_no_update"]
METRICS = HEADER[4:]


def cases():
    return [(d, v, f, seed) for f in FAULTS for v in VERSIONS for d in DESIGNS for seed in SEEDS]


def shift_row(case):
    design, version, faults, seed = case
    s = simulate_recovery(design, VERSIONS[version], *FAULTS[faults], seed=seed)
    return [*case, s.successes, s.failures, round(sum(s.waits) / max(1, len(s.waits)), 2),
            percentile(s.waits, 95), s.waiting, s.exposed, s.stop_batch, s.stop_minute,
            s.reflashes, s.self_reverts, s.human_minutes, s.on_new, s.unrecovered, s.recovery]


def no_update(seed):
    return simulate_ota("none", seed=seed).successes


def paired(a, b):
    """Mean difference between same-seed shifts, with a normal 95% margin."""
    gaps = [x - y for x, y in zip(a, b)]
    mean = sum(gaps) / len(gaps)
    spread = sqrt(sum((g - mean) ** 2 for g in gaps) / (len(gaps) - 1))
    return [round(mean), round(1.96 * spread / sqrt(len(gaps)))]


def main():
    with Pool() as pool:
        reference = pool.map(no_update, SEEDS)
        rows = pool.map(shift_row, cases(), chunksize=20)
    rows = [[*r, r[4] - reference[r[3]]] for r in rows]
    write_csv("w6_shifts.csv", HEADER, rows)
    write_csv("w6_summary.csv", ["design", "version", "faults", "metric", "shifts",
                                 "p5", "median", "p95", "max"], summarize(rows, METRICS))
    change = {}
    for r in rows:
        change.setdefault(tuple(r[:3]), []).append(r[-1])
    write_csv("w6_compare.csv", ["faults", "version", "r1_change", "r2_change", "r3_change",
                                 "r2_minus_r1", "r2_margin", "r3_minus_r2", "r3_margin"],
              [[f, v, *(round(sum(c) / len(c)) for c in (r1, r2, r3)),
                *paired(r2, r1), *paired(r3, r2)]
               for f in FAULTS for v in VERSIONS
               for r1, r2, r3 in [[change[d, v, f] for d in DESIGNS]]])

    def mean(version, faults, k):
        c = change[DESIGNS[k], version, faults]
        return sum(c) / len(c) / 1000

    lanes = [("R1 單一系統 · single", "a"), ("R2 雙系統 · dual", "b"),
             ("R3 雙系統加確認 · dual, confirmed", "c")]
    axis = "成功次數平均變化（千次）· Mean change in successes (thousand)"
    levels = {"無錯誤 none": "none", "一般 normal": "normal", "嚴苛 severe": "severe"}
    lane_plot("w6_worse.svg", "稍差的新版：出錯越多，損失越大 · Worse version: faults deepen the loss",
              "相對於同種子不更新，100 班平均 · Against no update, mean of 100 shifts", axis,
              list(levels), "", lanes, 180, lambda row, k: mean("worse", levels[row], k),
              [(v, v) for v in range(-80, 1, 20)], 6, -90)
    lane_plot("w6_better.svg", "較好的新版：單一系統可能得不償失 · Better version: R1 can turn a gain into a loss",
              "相對於同種子不更新，100 班平均 · Against no update, mean of 100 shifts", axis,
              list(levels), "", lanes, 180, lambda row, k: mean("better", levels[row], k),
              [(v, v) for v in range(-12, 7, 3)], 6.5, -12)
    single = {"安裝失敗": "install", "退版失敗": "rollback", "斷線": "offline"}
    lane_plot("w6_single.svg", "單一系統最怕安裝失敗 · Failed installs hurt R1 most",
              "稍差的新版，每次只開一種嚴苛錯誤 · Worse version; rows: install, rollback, offline", axis,
              list(single), "", lanes, 180, lambda row, k: mean("worse", single[row], k),
              [(v, v) for v in range(-50, 1, 10)], 4, -50)


if __name__ == "__main__":
    main()
