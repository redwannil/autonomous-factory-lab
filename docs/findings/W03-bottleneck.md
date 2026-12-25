# 產線卡在哪一站？· Which station holds the line back?

合成產線：機器人載工件依序經過四站，每站後移動 2 分鐘。S2 每小時最多 45 件，是瓶頸；其他站為 60 件。一班 1,200 分鐘，扣除 120 分鐘暖機，每種情境 30 班（種子 0–29）。所有輸入皆為假設。

A synthetic line: robots carry jobs through four stations with 2 minutes of travel after each. S2 is the bottleneck at 45 jobs per hour; the others reach 60. One 1,200-minute shift less 120 minutes of warm-up, 30 shifts per scenario (seeds 0–29). Every input is an assumption.

以下數字皆為 30 班中位數；加工時間固定時只需跑一次。All figures are medians of 30 shifts; constant times need one run.

## 1. 產能曲線 · Capacity curve (E11)

![產能曲線 Capacity curve](../../results/w3_capacity.svg)

| 機器人 Robots | 理論上限 Limit | 固定 None | 中等 Medium | 高 High | 高波動精確解 Exact, high |
|---|---|---|---|---|---|
| 4 | 15 | 15.06 | 14.86 | 14.50 | 14.56 |
| 8 | 30 | 29.94 | 29.17 | 26.77 | 26.72 |
| 12 | 45 | 45.00 | 41.44 | 35.14 | 35.03 |
| 16 | 45 | 45.00 | 44.95 | 40.00 | 39.87 |
| 24 | 45 | 45.00 | 44.97 | 44.30 | 43.79 |
| 36 | 45 | 45.00 | 44.97 | 45.17 | 44.9 |
| 48 | 45 | 45.00 | 44.97 | 45.20 | 44.99 |

單位：件/時。Jobs per hour.

理論上 12 台就夠，但只有加工時間完全固定時才成立。同樣 12 台，中等波動少約 8%，高波動少約 22%。中等波動要約 16 台、高波動要約 36 台才接近上限。

Twelve robots are enough only when processing times never vary. With the same 12, medium variation loses about 8% and high variation about 22%. It takes about 16 robots under medium variation, and about 36 under high, to approach the limit.

固定時間那欄的 15.06 略高於上限 15，是量測時段切到半圈造成的，不是真的超過；高波動略高於 45 則是單班的隨機起伏。The 15.06 above a limit of 15 comes from the measuring window cutting a lap, not from real excess capacity. High-variation values just over 45 are random single-shift fluctuation.

## 2. 多出的機器人去哪了 · Where extra robots go

![各站排隊 Queues by station](../../results/w3_queues.svg)

中等波動下，從 24 台加到 48 台，產量不變，S2 的平均排隊從 11.4 台增為 35.3 台，每圈時間從 32 分鐘增為 64 分鐘。

Under medium variation, going from 24 to 48 robots adds no output. The mean queue at S2 grows from 11.4 to 35.3 robots and each lap from 32 to 64 minutes.

## 3. 改善哪裡才有用 · Where improvement pays (E12)

![改善方案 Improvement plans](../../results/w3_plans.svg)

| 機器人 Robots | 現狀 Base | S2 加 1 台 S2 +1 | S3 加 1 台 S3 +1 | S2 快 10% S2 faster |
|---|---|---|---|---|
| 4 | 14.86 | 14.89 | 14.89 | 15.22 |
| 8 | 29.17 | 29.20 | 29.17 | 29.89 |
| 12 | 41.44 | 42.56 | 41.56 | 43.11 |
| 16 | 44.95 | 52.91 | 44.95 | 49.80 |
| 24 | 44.97 | 58.33 | 44.97 | 50.09 |
| 36 | 44.97 | 58.94 | 44.97 | 50.09 |
| 48 | 44.97 | 58.97 | 44.97 | 50.09 |

中等波動，件/時。Medium variation, jobs per hour.

- 非瓶頸的 S3 加機台，產量幾乎不變。Adding a machine at S3, not the bottleneck, changes almost nothing.
- S2 加 1 台，在 24 台機器人時增加約 30%，但 8 台時幾乎沒有效果，因為限制是機器人不夠。An extra S2 machine adds about 30% with 24 robots but almost nothing with 8, where robots are the constraint.
- S2 加 1 台後四站產能相同，波動的代價更明顯：16 台機器人只有約 53 件，低於上限 60 件。With S2 +1 all stations are equal and variation costs more: 16 robots reach about 53, not the limit of 60.

## 相關研究 · Related work

業界和學界的做法，以及和這裡的差別：[參考文獻 references](../references/W01-W08.md)。What others do and how this differs.

## 限制 · Limitations

- 沒有真實製程資料，不可用於設備投資。No real process data; do not use for investment decisions.
- 排隊空間不限。有限緩衝區會堵住前一站，產量會更低。Queue space is unlimited; finite buffers would block upstream stations and lower output.
- 沒有故障、充電、換線、不良品或通道壅塞。No failures, charging, changeovers, defects or aisle congestion.
- 沒有比較成本，加機台和加速 10% 的花費可能差很多。Costs are not compared; a new machine and a 10% speed-up may differ greatly in price.
- 指數分布是用來檢查模型的極端情況，不代表真實工站。Exponential times are an extreme used to check the model, not a claim about real stations.

## 重現 · Reproduce

    python3 -m experiments.w03_line

[w3_shifts.csv](../../results/w3_shifts.csv) · [w3_summary.csv](../../results/w3_summary.csv) · [w3_theory.csv](../../results/w3_theory.csv) · [EXPERIMENTS.md](../EXPERIMENTS.md)
