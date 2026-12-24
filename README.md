# Autonomous Factory Lab
Open experiments in autonomous manufacturing, robot fleet reliability and simulation.

## 99.9% 成功率，十位維運人員夠嗎？
假設一千台機器人各自每分鐘完成一次嘗試，獨立失敗率 0.1%，運作 20 小時。滿載推算平均每分鐘一件異常，每件需人工處理十分鐘。十人剛好抵銷平均需求，尖峰仍會排隊。

Run Python 3.11+ from the repository root. No packages required.

    python3 -m unittest -v
    python3 reliability.py

Compare stdout with [baseline.csv](baseline.csv). Try your own numbers in the offline [calculator](CALCULATOR.md). Read the [staffing](FINDINGS.md), [charging](FINDINGS_W2.md), [bottleneck](FINDINGS_W3.md), [OTA rollout](FINDINGS_W5.md), [recovery](FINDINGS_W6.md), [release testing](FINDINGS_W7.md), [simulation gap and test matrix](FINDINGS_W8.md), [multi-robot management](FINDINGS_W9.md), [interoperability](FINDINGS_W10.md), [observability](FINDINGS_W11.md) and [production readiness](FINDINGS_W12.md) findings; regenerate them with `python3 experiments.py`, `python3 charging_experiments.py`, `python3 line_experiments.py`, `python3 ota_experiments.py`, `python3 recovery_experiments.py`, `python3 regression_experiments.py`, `python3 gap_experiments.py`, `python3 fleet_experiments.py`, `python3 interop_experiments.py`, `python3 observe_experiments.py` and `python3 plant_experiments.py`. See [experiment design](EXPERIMENTS.md), [roadmap](ROADMAP.md) and [open work](BACKLOG.md). Apache-2.0.
