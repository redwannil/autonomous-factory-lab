# 文件地圖 · Where things are

| 想找 Looking for | 位置 Place |
|---|---|
| 結論 Conclusions | [REPORT.md](../REPORT.md) |
| 限制 Limitations | [LIMITATIONS.md](LIMITATIONS.md) |
| 各週報告 Weekly findings | [findings/](findings) |
| 參考文獻 References | [references/](references/README.md) |
| 實驗設計與手算 Designs and hand checks | [EXPERIMENTS.md](EXPERIMENTS.md) |
| 做過的決定 Decisions | [DECISIONS.md](DECISIONS.md) |
| 互動式 Dashboard（下載後用瀏覽器開啟 open in a browser） | [dashboard/index.html](../dashboard/index.html) |
| 試算器說明 Calculator guide | [CALCULATOR.md](CALCULATOR.md) |
| 計畫、願景、指標 Roadmap, vision, scorecard | [project/](project) |
| 進度與證據 Progress and evidence | [PROGRESS.md](../PROGRESS.md) |
| 待辦 Open work | [BACKLOG.md](../BACKLOG.md) |

## 每週對照 · Week by week

W1 的結果沒有週次字首，是 `shifts.csv`、`summary.csv` 和 `e02_`–`e04_`。W1's results have no week prefix: `shifts.csv`, `summary.csv` and `e02_`–`e04_`.

| 週 Week | 報告 Findings | 模型 Model `factory/` | 實驗 Experiment `experiments/` | 結果 Results |
|---|---|---|---|---|
| W1 | [W01-staffing](findings/W01-staffing.md) | reliability | w01_staffing | 見上 above |
| W2 | [W02-charging](findings/W02-charging.md) | charging | w02_charging | `w2_*` |
| W3 | [W03-bottleneck](findings/W03-bottleneck.md) | line | w03_line | `w3_*` |
| W5 | [W05-ota](findings/W05-ota.md) | ota | w05_ota | `w5_*` |
| W6 | [W06-recovery](findings/W06-recovery.md) | recovery | w06_recovery | `w6_*` |
| W7 | [W07-release-testing](findings/W07-release-testing.md) | regression | w07_regression | `w7_*` |
| W8 | [W08-simulation-gap](findings/W08-simulation-gap.md) | gap | w08_gap | `w8_*` |
| W9 | [W09-multi-robot](findings/W09-multi-robot.md) | fleet | w09_fleet | `w9_*` |
| W10 | [W10-interoperability](findings/W10-interoperability.md) | interop | w10_interop | `w10_*` |
| W11 | [W11-observability](findings/W11-observability.md) | observe | w11_observe | `w11_*` |
| W12 | [W12-production-readiness](findings/W12-production-readiness.md) | plant | w12_plant | `w12_*` |
| W13 | [REPORT](../REPORT.md) | plant | w13_robustness | `w13_*` |
| W14 | [W14-detour](findings/W14-detour.md) | detour, plant | w14_detour | `w14_*` |
| W15 | [W15-site-model](findings/W15-site-model.md) | site | w15_site | `w15_*` |
| W16 | [W16-scenarios](findings/W16-scenarios.md) | site | w16_scenarios | `w16_*` |
| W17 | [W17-update-strategies](findings/W17-update-strategies.md) | site | w17_strategies | `w17_*` |
| W19 | [W19-two-way](findings/W19-two-way.md) | twoway, plant, detour | w19_two_way | `w19_*` |
| W20 | [W20-planners](findings/W20-planners.md) | incident, planners, benchmark | w20_planners | `w20_*` |
| W21 | [W21-move-or-repair](findings/W21-move-or-repair.md) | incident, planners, twoway | w21_move_or_repair | `w21_*` |
| W22 | [W22-measured-faults](findings/W22-measured-faults.md) | site, charging | w22_measured_faults | `w22_*` |
| W23 | [W23-update-tests](findings/W23-update-tests.md) | site | w23_update_tests | `w23_*` |
| W24 | [W24-deadlines](findings/W24-deadlines.md) | incident | w24_deadlines | `w24_*` |
| W25 | [W25-extra-staff](findings/W25-extra-staff.md) | site | w25_extra_staff | `w25_*` |
| W26 | [W26-joined](findings/W26-joined.md) | incident, site | w26_joined | `w26_*` |
| W27 | [W27-loose-ends](findings/W27-loose-ends.md) | site, benchmark, twoway, plant, incident | w27_loose_ends | `w27_*` |
| W28 | [W28-last-questions](findings/W28-last-questions.md) | plant, twoway, benchmark | w28_last_questions | `w28_*` |
| W29 | [W29-one-version](findings/W29-one-version.md) | switch | w29_one_version | `w29_*` |

W18 是 [Dashboard](../dashboard/index.html)。W18 is the dashboard. W4 是 [calculator.html](../calculator.html) 和 `cli.py`。W4 is the calculator and `cli.py`.

## 舊檔名 · Old names

W13 之前所有檔案都在根目錄。`PROGRESS.md`、`BACKLOG.md` 和 `DECISIONS.md` 的舊紀錄保留當時的名稱。Before the move everything sat at the top level; old entries in those three files keep the names of their time.

- `FINDINGS_W9.md` → `docs/findings/W09-multi-robot.md`
- `fleet.py` → `factory/fleet.py`
- `fleet_experiments.py` → `experiments/w09_fleet.py`
- `test_fleet.py` → `tests/test_fleet.py`
