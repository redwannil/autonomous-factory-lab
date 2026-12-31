# Autonomous Factory Lab
Open experiments in autonomous manufacturing, robot fleet reliability and simulation.

## 99.9% 成功率，十位維運人員夠嗎？
假設一千台機器人各自每分鐘完成一次嘗試，獨立失敗率 0.1%，運作 20 小時。滿載推算平均每分鐘一件異常，每件需人工處理十分鐘。十人剛好抵銷平均需求，尖峰仍會排隊。

Run Python 3.11+ from the repository root. No packages required.

    python3 -m unittest -v
    python3 reliability.py

Compare stdout with [baseline.csv](baseline.csv).

## 從這裡開始 · Start here

**[總結報告 · Final report](REPORT.md)**：六個結論、1,000 台機器人能不能不中斷生產地更新，以及哪些結論被推翻。Six conclusions, whether 1,000 robots can be updated without interrupting production, and what was overturned.

所有輸入都是合成假設，不可用於實際決策，見[限制總表](docs/LIMITATIONS.md)。All inputs are synthetic; do not use them for real decisions. See the [limitations](docs/LIMITATIONS.md).

**[互動式 Dashboard](dashboard/index.html)**：1,000 台機器人的更新模擬。下載專案後用瀏覽器直接開啟，不連網；在 GitHub 上點開只會看到原始碼。Interactive dashboard for updating 1,000 robots. Download the repository and open it in a browser; it works offline.

| 週 Week | 主題 Topic | 重跑 Rerun |
|---|---|---|
| W1 | [維運人力 Staffing](docs/findings/W01-staffing.md) | `python3 -m experiments.w01_staffing` |
| W2 | [充電 Charging](docs/findings/W02-charging.md) | `python3 -m experiments.w02_charging` |
| W3 | [產線瓶頸 Bottleneck](docs/findings/W03-bottleneck.md) | `python3 -m experiments.w03_line` |
| W4 | [離線試算器 Offline calculator](docs/CALCULATOR.md) | |
| W5 | [分批更新 OTA rollout](docs/findings/W05-ota.md) | `python3 -m experiments.w05_ota` |
| W6 | [更新復原 Recovery](docs/findings/W06-recovery.md) | `python3 -m experiments.w06_recovery` |
| W7 | [放行測試 Release testing](docs/findings/W07-release-testing.md) | `python3 -m experiments.w07_regression` |
| W8 | [模擬差距與測試矩陣 Simulation gap and test matrix](docs/findings/W08-simulation-gap.md) | `python3 -m experiments.w08_gap` |
| W9 | [多機管理 Multi-robot management](docs/findings/W09-multi-robot.md) | `python3 -m experiments.w09_fleet` |
| W10 | [互通 Interoperability](docs/findings/W10-interoperability.md) | `python3 -m experiments.w10_interop` |
| W11 | [觀測 Observability](docs/findings/W11-observability.md) | `python3 -m experiments.w11_observe` |
| W12 | [量產評估 Production readiness](docs/findings/W12-production-readiness.md) | `python3 -m experiments.w12_plant` |
| W13 | [總結與耐用度檢查 Report and robustness](REPORT.md) | `python3 -m experiments.w13_robustness` |
| W14 | [繞路 Detours](docs/findings/W14-detour.md) | `python3 -m experiments.w14_detour` |
| W15 | [1,000 台完整模型 Site model](docs/findings/W15-site-model.md) | `python3 -m experiments.w15_site` |
| W16 | [16 種情境 Sixteen scenarios](docs/findings/W16-scenarios.md) | `python3 -m experiments.w16_scenarios` |
| W17 | [不中斷生產的更新 Updating without interruption](docs/findings/W17-update-strategies.md) | `python3 -m experiments.w17_strategies` |
| W19 | [雙向道 Two-way roads](docs/findings/W19-two-way.md) | `python3 -m experiments.w19_two_way` |
| W20 | [現有的規劃方法 Established planners](docs/findings/W20-planners.md) | `python3 -m experiments.w20_planners` |
| W21 | [先移開還是原地修，第二版 Move or repair, second model](docs/findings/W21-move-or-repair.md) | `python3 -m experiments.w21_move_or_repair` |
| W22 | [較接近實測的故障 Failures closer to measured](docs/findings/W22-measured-faults.md) | `python3 -m experiments.w22_measured_faults` |
| W23 | [成群故障下的更新檢查 Checking updates when failures cluster](docs/findings/W23-update-tests.md) | `python3 -m experiments.w23_update_tests` |
| W24 | [任務有交期時的派工 Dispatch when jobs are due](docs/findings/W24-deadlines.md) | `python3 -m experiments.w24_deadlines` |
| W25 | [更新出錯時叫人支援 Calling help for a bad update](docs/findings/W25-extra-staff.md) | `python3 -m experiments.w25_extra_staff` |
| W26 | [地圖和 1,000 台接起來 The floor and 1,000 robots joined](docs/findings/W26-joined.md) | `python3 -m experiments.w26_joined` |
| W27 | [五個留下的小問題 Five loose ends](docs/findings/W27-loose-ends.md) | `python3 -m experiments.w27_loose_ends` |
| W28 | [最後兩個問號 Two last questions](docs/findings/W28-last-questions.md) | `python3 -m experiments.w28_last_questions` |
| W29 | [整個車隊用同一版 One version for the fleet](docs/findings/W29-one-version.md) | `python3 -m experiments.w29_one_version` |

## 重跑並比對 · Reproduce and compare

    python3 reproduce.py w3     # 一週 one week
    python3 reproduce.py        # 全部，四核心約 80 分鐘 everything, about 80 minutes on four cores

結果相同或不同都歡迎開 issue，假設和你的現場不同也是。Please open an issue whether or not it matches, or if an assumption differs from your site.

## 專案結構 · Layout

    REPORT.md        總結報告 final report
    docs/            各週報告、設計、限制 findings, designs, limitations
    factory/         模型 models
    experiments/     每週實驗 one script per week
    results/         已發布的資料與圖 published data and plots
    tests/           測試 tests
    dashboard/       互動式更新模擬 interactive update simulation
    calculator.html  離線試算器 offline calculator
    cli.py           命令列試算 command-line runs
    reproduce.py     重跑並比對 rerun and compare

[參考文獻 References](docs/references/README.md) · [假設與公開數字對照 Assumptions against published numbers](docs/references/published-numbers.md)

更多 More: [文件地圖 where things are](docs/README.md) · [實驗設計 experiment design](docs/EXPERIMENTS.md) · [決策 decisions](docs/DECISIONS.md) · [計畫 roadmap](docs/project/ROADMAP.md) · [進度 progress](PROGRESS.md) · [工作清單 open work](BACKLOG.md). Apache-2.0.
