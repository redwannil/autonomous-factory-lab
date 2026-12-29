# 故障更像實測時，結論還成立嗎？· Do the findings hold with failures closer to measured ones?

> **更新 Update（2026-12-29）：** 「充到 80% 就走」在 1,000 台的完整模型也成立。見 [W27](W27-loose-ends.md)。Leaving at 80% also holds in the full model of 1,000 robots.

W1、W2、W16 假設故障彼此獨立、每次修 10 分鐘、斷線一次 60 分鐘。讀過文獻後，這裡換成較接近實測的數字重測。判定規則在正式種子執行前寫好，但寫的時候已看過試跑結果。

W1, W2 and W16 assume independent failures, 10-minute repairs and 60-minute gaps in the connection. Here they are tested again with values closer to the literature. The rules were written before the published seeds were run, but after trial runs.

**沒有工廠資料。** 小停頓、硬體故障的頻率來自 2 台機器人的研究；群的大小、維修時間和到場時間是我們的假設。來源見[全文筆記](../references/fulltext-reliability.md)。**There is no factory data.** Failure frequencies come from a study of 2 robots; cluster size, repair times and the way to the robot are our assumptions.

| 結論 Claim | 結果 Result |
|---|---|
| A 要維持短等候，需要比 W1 更多人 A short wait needs more people than in W1 | **成立** Holds |
| B 充到 80% 就走：180 座樁勝過充滿時的 240 座 Leaving at 80%, 180 chargers beat 240 at 100% | **成立** Holds |
| C W2 的錯開充電：滿電開班有幫助，電量分散時有害 W2 on staggering: helps from full, hurts from mixed | **成立** Holds |
| D 夜班減員仍會被其他問題放大，但老機器人退出前三名 Thin nights still grow among other problems, old robots leave the top three | **成立** Holds |
| E 手上有 15 分鐘工作時，2 分鐘的斷線幾乎沒有代價 Two-minute gaps cost nothing with 15 minutes of work in hand | **成立** Holds |

## 1. 人力：12 人不再夠 · Staff: 12 people are no longer enough

![人力 Staff](../../results/w22_staff.svg)

1,000 台、一班 20 小時、30 班。每班平均等候（分鐘）的中位數，逐項加入。1,000 robots, 20 hours, 30 shifts. Median of the mean wait in minutes, one change added at a time.

| 故障 Failures | 平均需要 Needed | 10 人 people | 12 | 14 | 16 | 20 |
|---|---|---|---|---|---|---|
| W1：每次修 10 分 W1: every repair 10 min | 9.8 人 | 7.6 | 0.9 | 0.2 | 0.1 | 0.0 |
| 小停頓＋硬體，長短不一 Two kinds, varied | 8.7 | 6.6 | 1.2 | 0.2 | 0.0 | 0.0 |
| ＋平均 2 台一起壞 + clusters of 2 | 8.7 | 10.2 | 2.1 | 0.6 | 0.2 | 0.0 |
| **＋人走過去 2 分鐘 + 2 min to get there** | **10.4** | **36.6** | **8.8** | **2.2** | **0.7** | **0.1** |
| 改成每群 5 台 Clusters of 5 instead | 10.4 | 55.7 | 17.1 | 9.9 | 4.7 | 1.4 |
| 改成硬體修 4 小時 Hardware 4 h instead | 18.2 | 496 | 335 | 231 | 151 | 55 |

- **影響最大的是最不起眼的一項：每次多走 2 分鐘。** 大多數故障只要修 5 分鐘，多走 2 分鐘等於多要 20% 的人。**The largest change is the least noticed one: 2 minutes to reach the robot.** Most repairs take 5 minutes, so it adds 20% to the people needed.
- 等候中位數要在 2 分鐘內，原本 12 人就夠，現在 14 人差一點、16 人可以（沒測 15 人）。To keep the median wait within 2 minutes, 12 people were enough; now 14 fall just short and 16 do (15 was not tried).
- **一起壞的台數越多，光加人越沒用。** 每群 5 台時，20 人（需要量的近兩倍）仍要等 1.4 分鐘。**The larger the clusters, the less extra people help**: with clusters of 5, 20 people, almost twice the need, still leave 1.4 minutes.
- **硬體維修時間不確定時，人力算不準。** 60 分鐘改成 4 小時，需要的人從 10.4 變 18.2。先量這個數字。**Without knowing hardware repair times, staffing is a guess**: 60 minutes or 4 hours means 10.4 or 18.2 people. Measure this first.

## 2. 充電：80% 就走 · Charging: leave at 80%

![充電 Charging](../../results/w22_charging.svg)

電池在 80% 以上充得較慢：20→80% 要 60 分鐘，80→100% 要再 40 分鐘。一班的工作量（千台分鐘），中位數。Batteries charge more slowly above 80%: 60 minutes for 20 to 80%, 40 more to 100%. Median work per shift in thousand robot-minutes.

| 開班 Start | 充到 To | 150 座 chargers | 180 | 210 | 240 |
|---|---|---|---|---|---|
| 電量分散 Mixed | 100% | 700 | 798 | 894 | 927 |
| 電量分散 Mixed | **80%** | 853 | **968** | 986 | 987 |
| 電量分散 Mixed | 60% | 840 | 946 | 986 | 990 |
| 全部滿電 All full | 100% | 705 | 772 | 834 | 874 |
| 全部滿電 All full | **80%** | 826 | **901** | 940 | 962 |
| 全部滿電 All full | 80%，錯開 staggered | 897 | 992 | 1,010 | 1,014 |

- **充到 80% 時，180 座樁做的工作比充滿時的 240 座還多**：電量分散多 41 千、全部滿電多 26 千。**At 80%, 180 chargers do more work than 240 at 100%**, from either start.
- 80% 和 60% 差不多；60% 要更常靠站，樁少時停靠時間吃掉好處。80% and 60% are close; 60% means more visits, whose docking time costs more when chargers are few.
- **W2 的提醒仍成立：** 錯開第一次充電，全部滿電開班時有幫助，電量本來就分散時反而較差。**W2's warning stands**: staggering the first visit helps from a full start and hurts from a mixed one.
- 「不要充滿」是業界常見做法，不是新發現。沒有算電池壽命。Not charging to full is common practice, not a finding. Battery life was not counted.

## 3. 哪些問題會互相放大？· Which problems grow together?

48 小時、30 班。人力和 W16 的比例相同：平均約需 8.4 人，充足 13 人。少掉的產量，單獨 → 和其他問題一起。48 hours, 30 runs. Staff keep W16's ratio: about 8.4 needed, 13 when ample. Output lost, alone → among all others.

| 模型 Model | 夜班減員 Few staff at night | 老機器人 Old robots | 環境異常 Area hazards | 單台斷線 Lost links | 13 種一起 All 13 |
|---|---|---|---|---|---|
| W16 | 3.3 → 7.7% | 0.7 → 6.3% | 0.9 → 2.5% | 3.2 → 1.6% | 18.9% |
| 兩種故障 Two kinds of failure | 2.5 → 7.1% | 1.5 → 6.4% | 1.0 → 2.6% | 3.1 → 1.5% | 17.4% |
| ＋成群 + clusters | 2.7 → 7.5% | 2.0 → 7.0% | 1.1 → 2.8% | 3.2 → 1.6% | 18.2% |
| **＋老機器人 1.2 倍 + old robots ×1.2** | 2.7 → 3.3% | 0.1 → 0.4% | 1.1 → 1.9% | 3.2 → 1.9% | **11.6%** |
| **＋短斷線 + short gaps** | **2.7 → 3.9%** | **0.1 → 0.7%** | **1.1 → 2.2%** | **0.0 → 0.0%** | **9.4%** |

- **「會互相放大」仍成立，但小很多。** 夜班減員多 1.2 個百分點，W16 是 4.5。**Problems still make each other worse, but by much less**: 1.2 points for thin nights, against 4.5 in W16.
- **W16 的放大主要來自一個假設：老機器人壞 3 倍。** 實測的差距小得多；改成 1.2 倍，總損失就從 18% 降到 12%。1.5 倍時放大又回來一些（0.2 → 1.7%）。**Most of it came from one assumption: old robots failing 3 times as often.** Measured differences are far smaller. At 1.2 times, the total falls from 18% to 12%; at 1.5 some of the growth returns.
- **成群故障和長短不一，幾乎不改變這些排名。** Clusters and varied repairs hardly change this picture.
- 最該防的三件事：**夜班人力、一區環境異常、伺服器斷線。** The three to guard against: **thin nights, area hazards and server cuts.**
- 人力剛好夠（9 人）時，夜班減員單獨就少 7.8%，沒有再放大。With a tight crew of 9, thin nights cost 7.8% alone and do not grow further.
- 硬體要修 4 小時時，13 人遠遠不夠，各問題反而重疊。If hardware takes 4 hours, 13 people are far too few and the problems overlap instead.

## 4. 短斷線：看手上有沒有工作 · Short gaps: it depends on work in hand

每台有 1% 的時間斷線時，少掉的產量。Output lost when each robot is without connection 1% of the time.

| 手上的工作 Work in hand | 一次 2 分 min | 5 分 | 60 分 |
|---|---|---|---|
| 沒有 None | 0.79% | 0.79% | 0.86% |
| 1 分鐘 min | 0.41% | 0.63% | 0.86% |
| **15 分鐘 min** | **0%** | **0%** | 0.64% |

**先把 15 分鐘的工作存在機器人上，幾分鐘的斷線就沒有代價。** 實測的斷線多半只有幾秒到幾分鐘。**With 15 minutes of work stored on the robot, gaps of a few minutes cost nothing.** Measured gaps mostly last seconds to minutes.

## 限制 · Limits

- 模型沒有地圖，故障車不擋路。「同一區」只是編號分組。No map, so failed robots block nobody; an "area" is only a group of numbers.
- 充電曲線只用在第 2 節；第 3 節仍是直線充到 100%。The tapered curve is used only in section 2; section 3 still charges in a straight line to 100%.
- 人走過去固定 2 分鐘，缺零件只影響硬體維修。The way to a robot is always 2 minutes; only hardware repairs can lack a part.
- W17 的更新策略由 [W23](W23-update-tests.md) 重測；Dashboard 可以切換兩種故障。W17's update strategies are repeated in W23; the dashboard offers both kinds of failures.

## 重現 · Reproduce

    python3 -m experiments.w22_measured_faults

四核心約 10–20 分鐘。About 10 to 20 minutes on four cores.

[w22_claims.csv](../../results/w22_claims.csv) · [w22_staff.csv](../../results/w22_staff.csv) · [w22_charging.csv](../../results/w22_charging.csv) · [w22_scenarios.csv](../../results/w22_scenarios.csv) · [w22_models.csv](../../results/w22_models.csv) · [w22_gaps.csv](../../results/w22_gaps.csv)
