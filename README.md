# Autonomous Factory Lab
Open experiments in autonomous manufacturing, robot fleet reliability and simulation.

## 99.9% 成功率，十位維運人員夠嗎？
假設一千台機器人各自每分鐘完成一次嘗試，獨立失敗率 0.1%，運作 20 小時。滿載推算平均每分鐘一件異常，每件需人工處理十分鐘。十人剛好抵銷平均需求，尖峰仍會排隊。

Run Python 3.11+ from the repository root. No packages required.

    python3 -m unittest -v
    python3 reliability.py

Compare stdout with [baseline.csv](baseline.csv).

## 從這裡開始 · Start here

**[總結報告 · Final report](REPORT.md)**：十二週的五個結論、哪些經得起假設改變、哪些沒測。Five conclusions from twelve weeks, how well they hold, and what was not tested.

所有輸入都是合成假設，不可用於實際決策，見[限制總表](LIMITATIONS.md)。All inputs are synthetic; do not use them for real decisions. See the [limitations](LIMITATIONS.md).

| 週 Week | 主題 Topic | 重跑 Rerun |
|---|---|---|
| W1 | [維運人力 Staffing](FINDINGS.md) | `python3 experiments.py` |
| W2 | [充電 Charging](FINDINGS_W2.md) | `python3 charging_experiments.py` |
| W3 | [產線瓶頸 Bottleneck](FINDINGS_W3.md) | `python3 line_experiments.py` |
| W4 | [離線試算器 Offline calculator](CALCULATOR.md) | |
| W5 | [分批更新 OTA rollout](FINDINGS_W5.md) | `python3 ota_experiments.py` |
| W6 | [更新復原 Recovery](FINDINGS_W6.md) | `python3 recovery_experiments.py` |
| W7 | [放行測試 Release testing](FINDINGS_W7.md) | `python3 regression_experiments.py` |
| W8 | [模擬差距與測試矩陣 Simulation gap and test matrix](FINDINGS_W8.md) | `python3 gap_experiments.py` |
| W9 | [多機管理 Multi-robot management](FINDINGS_W9.md) | `python3 fleet_experiments.py` |
| W10 | [互通 Interoperability](FINDINGS_W10.md) | `python3 interop_experiments.py` |
| W11 | [觀測 Observability](FINDINGS_W11.md) | `python3 observe_experiments.py` |
| W12 | [量產評估 Production readiness](FINDINGS_W12.md) | `python3 plant_experiments.py` |
| W13 | [總結與耐用度檢查 Report and robustness](REPORT.md) | `python3 robustness_experiments.py` |

## 重跑並比對 · Reproduce and compare

    python3 reproduce.py w3     # 一週 one week
    python3 reproduce.py        # 全部，四核心約 22 分鐘 everything, about 22 minutes on four cores

結果相同或不同都歡迎開 issue，假設和你的現場不同也是。Please open an issue whether or not it matches, or if an assumption differs from your site.

更多 More: [實驗設計 experiment design](EXPERIMENTS.md) · [決策 decisions](DECISIONS.md) · [計畫 roadmap](ROADMAP.md) · [進度 progress](PROGRESS.md) · [工作清單 open work](BACKLOG.md). Apache-2.0.
