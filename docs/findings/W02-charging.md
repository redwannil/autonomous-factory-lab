# 充電站要幾座，怎麼排？· How many chargers, and in what order?

> **更新 Update（2026-12-27）：** 用較真實的充電曲線重測，錯開充電的結論不變；充到 80% 就走更好。見 [W22](W22-measured-faults.md)。On a more realistic charging curve the finding on staggering stands, and leaving at 80% is better.

1,000 台合成機器人、一班 1,200 分鐘、滿電工作 480 分鐘（每台耗電 ±10%）、充滿 120 分鐘、每次靠站 5 分鐘。每種情境 30 班（種子 0–29）。所有輸入皆為假設。

1,000 synthetic robots, one 1,200-minute shift, 480 work minutes per full battery (±10% per robot), 120 minutes to charge fully, 5 minutes docking per visit, 30 shifts per scenario (seeds 0–29). Every input is an assumption.

- **A** 剩 20% 充到 100% · at 20%, charge to 100%
- **B** 剩 20% 充到 60% · at 20%, charge to 60%
- **C** 同 A，第一次充電依編號錯開 · as A, first visit staggered by robot number

以下數字皆為 30 班中位數。All figures below are medians of 30 shifts.

## 1. 全部滿電開班 · Everyone starts full (E07)

![滿電開班的等候 Wait, full start](../../results/w2_wait_full.svg)

![滿電開班的工作量 Work, full start](../../results/w2_work_full.svg)

| 充電樁 Chargers | 策略 Strategy | 平均等候 Mean wait (min) | 單次 P95 Per-visit P95 (min) | 最長隊伍 Longest queue | 工作量 Work (robot-min) | 收班電量 Closing charge |
|---|---|---|---|---|---|---|
| 180 | A | 153.1 | 433.9 | 820 | 790,586 | 54.6% |
| 180 | B | 63.1 | 158.1 | 640 | 854,843 | 36.4% |
| 180 | C | 35.5 | 79.8 | 154 | 925,515 | 54.3% |
| 210 | A | 95.5 | 338.6 | 790 | 851,949 | 57.7% |
| 210 | B | 30.0 | 113.4 | 580 | 921,680 | 39.3% |
| 210 | C | 1.4 | 7.8 | 28 | 985,760 | 59.2% |
| 240 | A | 68.5 | 249.1 | 760 | 885,558 | 56.7% |
| 240 | B | 19.8 | 103.4 | 520 | 946,542 | 40.8% |
| 240 | C | 0.0 | 0.0 | 0 | 989,006 | 59.1% |

機器人幾乎同時沒電，A 的隊伍長達 760–820 台，多蓋 60 座樁也救不了。C 只錯開第一次充電，180 座樁的工作量就高於 A 的 240 座。

Robots run low almost together, so A queues 760–820 of them, and 60 extra chargers do not fix it. C only staggers the first visit, yet does more work with 180 chargers than A with 240.

## 2. 開班電量隨機 · Mixed starting charge (E08)

![隨機電量的等候 Wait, mixed start](../../results/w2_wait_random.svg)

| 充電樁 Chargers | 策略 Strategy | 平均等候 Mean wait (min) | 單次 P95 Per-visit P95 (min) | 最長隊伍 Longest queue | 工作量 Work (robot-min) | 收班電量 Closing charge |
|---|---|---|---|---|---|---|
| 180 | A | 74.8 | 132.4 | 274 | 824,052 | 54.2% |
| 180 | B | 38.8 | 57.8 | 222.5 | 844,016 | 36.4% |
| 180 | C | 64.7 | 126.0 | 282.5 | 831,902 | 54.3% |
| 210 | A | 16.7 | 76.5 | 171 | 917,576 | 59.4% |
| 210 | B | 8.4 | 26.8 | 135.5 | 932,438 | 39.0% |
| 210 | C | 27.7 | 76.4 | 211 | 892,926 | 59.1% |
| 240 | A | 6.0 | 27.6 | 82 | 939,388 | 58.5% |
| 240 | B | 1.2 | 10.3 | 72 | 956,542 | 39.8% |
| 240 | C | 16.4 | 44.8 | 143.5 | 915,542 | 59.4% |

電量本來就分散時，結論反轉：210 與 240 座樁時，C 的等候比 A 更長、工作量更少。固定時刻表把低電量與被提早叫去的機器人疊在班次前段，反而製造擁擠：以種子 0 為例，前 200 分鐘 C 有 768 次充電請求，A 為 511 次。

When charge is already spread out, the result reverses: with 210 or 240 chargers, C waits longer and works less than A. The fixed timetable stacks robots called early on top of those already low, creating the crowding it was meant to avoid: for seed 0, C makes 768 charging requests in the first 200 minutes against 511 for A.

## 3. B 的工作量要打折看 · Read B's work with care

B 收班時的平均電量比 A 低約 16–20 個百分點，等於把充電留給下一班。每個百分點至少要 1.2 分鐘充電，1,000 台就是 1,200 機器人分鐘。粗略扣除後，滿電開班時 B 仍優於 A；隨機開班時 B 領先 A 的 15,000–20,000 機器人分鐘會被抵銷。這是手算修正，不是模擬結果。

B ends with about 16–20 percentage points less charge than A, leaving that charging to the next shift. Each point needs at least 1.2 minutes, or 1,200 robot-minutes for the fleet. After that rough deduction B still beats A from a full start, but its 15,000–20,000 robot-minute lead from a mixed start is cancelled. This is a hand correction, not a simulated result.

## 相關研究 · Related work

業界和學界的做法，以及和這裡的差別：[參考文獻 references](../references/W01-W08.md)。What others do and how this differs.

## 限制 · Limitations

- 沒有真實機型或工廠資料，不可用於充電樁採購。No real robot or plant data; do not use to size chargers.
- 充電為線性。真實電池接近滿電時變慢，可能低估 B。Charging is linear; real batteries slow near full, which may understate B.
- 只有一班，不含跨班銜接，開班狀態影響很大。One shift only, so the starting state matters a lot.
- 不含故障、移動距離、任務優先順序。No failures, travel distance or task priority.
- C 使用固定時刻表，不看電量或隊伍；會看現況的排程可能更好。C follows a fixed timetable and ignores charge and queue; an adaptive schedule may do better.
- 種子只影響耗電與開班電量，班間差異小不代表真實變異小。Seeds vary only consumption and starting charge, so narrow ranges do not imply low real-world variation.

## 重現 · Reproduce

    python3 -m experiments.w02_charging

[w2_shifts.csv](../../results/w2_shifts.csv) · [w2_summary.csv](../../results/w2_summary.csv) · [EXPERIMENTS.md](../EXPERIMENTS.md)
