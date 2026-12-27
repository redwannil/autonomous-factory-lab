# 哪些問題合在一起會更糟？· Which problems get worse together?

> **更新 Update（2026-12-27）：** 用較接近實測的故障重測後，問題仍會互相放大，但小很多；老機器人不再是大問題。見 [W22](W22-measured-faults.md)。With failures closer to measured ones, problems still make each other worse, but by much less, and old robots are no longer a major one.

W15 的 1,000 台模型，擴充到 16 種情境，看各自讓產量少多少、一起發生時又如何。「正常工廠」已包含充電和一般故障。每種情況 48 小時、30 班，數字為平均。所有輸入皆為假設。

W15's model of 1,000 robots, extended to 16 scenarios: what each costs alone, and together. The "normal site" already has charging and ordinary failures. 48 hours, 30 runs per case, means. Every input is an assumption.

## 1. 單獨與合併 · Alone and together (E61, E62)

![單獨與合併 Alone and together](../../results/w16_scenarios.svg)

- **充足 Ample**：12 人、240 座充電樁 · 12 people, 240 chargers
- **剛好夠 Tight**：8 人、210 座，只比平均需求略多 · 8 people, 210 chargers, just above average need
- **在全部之中 Within all**：13 種同時發生時，拿掉這一種能救回多少 · what removing this one wins when all 13 happen at once

少掉的產量。Output lost.

| 情境 Scenario | 設定 Setting | 充足，單獨 Ample, alone | 充足，在全部之中 Ample, within all | 剛好夠，單獨 Tight, alone | 剛好夠，在全部之中 Tight, within all |
|---|---|---|---|---|---|
| 夜班減員 Few staff at night | 夜間 12 小時少一半人 · half the crew for 12 hours | 3.26% | 7.74% | 11.31% | 9.25% |
| 老機器人 Old robots | 最老的 20% 失敗率 3 倍 · oldest 20% fail 3 times as often | 0.66% | 6.25% | 15.12% | 10.89% |
| 環境異常 Area hazards | 全廠約一天一次，一區 2 小時失敗率 20 倍 · about once a day, one area fails 20 times as often for 2 hours | 0.95% | 2.46% | 4.30% | 2.86% |
| 單台斷線 Lost links | 每台 5% 的時間 · 5% of time per robot | 3.17% | 1.57% | 2.61% | 0.94% |
| 缺零件 Missing parts | 10% 的維修先等 4 小時 · 10% of repairs wait 4 hours | 1.74% | 0.89% | 1.31% | 0.16% |
| 伺服器斷線 Server cut | 全廠一次 60 分鐘 · whole site once, 60 min | 1.34% | 0.67% | 1.31% | 0.38% |
| 感測器異常 Bad sensors | 2% 的機器人 · 2% of robots | 0.09% | 0.59% | 0.91% | 0.85% |
| 任務衝突 Job conflicts | 0.5% 的任務派給兩台 · 0.5% of jobs given twice | 0.98% | 0.46% | 0.81% | 0.34% |
| 停電 Power cut | 全部充電樁一次停 60 分鐘 · all chargers once, 60 min | 1.17% | 0.44% | 1.63% | 0.19% |
| 一次更新 Update everyone | 同樣好的新版 · an equally good version | 0.30% | 0.28% | 0.57% | 0.72% |
| 電池老化 Aging batteries | 容量剩 70–100% · 70–100% capacity | 0.19% | 0.07% | 0.29% | 0.15% |
| 整區斷線 Lost areas | 全廠約一天一次，100 台 60 分鐘 · about once a day, 100 robots for 60 min | 0.25% | 0.03% | 0.17% | 0.10% |
| 充電樁故障 Broken chargers | 每座 5% 的時間，每次 4 小時 · 5% of time, 4 hours each | 0.02% | 0.00% | 2.06% | 0.06% |
| **13 種一起 All 13** | | 相乘 multiplied 13.30% | **實際 actual 18.95%** | 相乘 multiplied 35.96% | **實際 actual 31.68%** |

- **在 12 人的工廠，占用維修人力的問題會互相放大。** 老機器人單獨只少 0.66%，和其他問題一起時少 6.25%；夜班減員從 3.26% 變成 7.74%。**With 12 people, problems that use the repair crew make each other worse**: old robots cost 0.66% alone but 6.25% among the others, and few staff at night 3.26% against 7.74%.
- **原因是人力從充足變成不夠。** 正常約需 7.9 人。老機器人、環境異常和感測器讓故障增加約六成，需求超過 12 人，但夜班減員後平均只有 9 人。**The crew goes from ample to too small.** A normal site needs about 7.9 people. Old robots, hazards and sensors add some 60% more failures, which needs over 12, while thin nights leave 9 on average.
- **只有人力從夠用變成不夠時才會放大。** 見下表：8 人時已經不夠，三種問題反而重疊；10 到 12 人放大最明顯；人越多，影響越小。**This happens only when the crew goes from enough to too few.** In the table below, 8 people are already too few and the three problems overlap; with 10 to 12 they grow most; with more people the effect fades.
- **其他問題反而彼此重疊。** 斷線、停電和任務衝突合在一起時，各自的代價變小，因為正在等維修的機器人本來就沒在工作。**The others overlap**: lost links, power cuts and conflicts cost less among the rest, because robots waiting for repair were not working anyway.
- **所以要先看餘裕，再看單一問題。** 逐項測試都不到 4%，加起來卻少約 19%。**Look at spare capacity before single problems**: each costs under 4% alone with ample staff, yet all together cost about 19%.
- 充電樁剛好夠時，每座壞掉 5% 的時間，產量就少約 2.06%；樁充足時幾乎沒有影響。With just enough chargers, each broken 5% of the time costs about 2.06%; with spare ones, almost nothing.

### 幾個人時會放大？· With how many people?

240 座充電樁。每格是「單獨發生 → 和其他問題一起時」少掉的產量。平常約需 7.9 人。240 chargers. Each cell is output lost "alone → among all others". A normal site needs about 7.9 people.

| 人數 Staff | 夜班減員 Few staff at night | 老機器人 Old robots | 環境異常 Area hazards | 13 種一起 All 13 |
|---|---|---|---|---|
| 8 | 11.4% → 9.3% | 15.3% → 11.0% | 4.4% → 2.8% | 31.7% |
| 9 | 7.0% → 8.8% | 10.6% → 10.4% | 2.7% → 2.9% | 27.1% |
| 10 | 5.8% → 10.1% | 5.3% → 9.1% | 1.7% → 3.0% | 24.6% |
| 11 | 5.4% → 10.3% | 1.6% → 7.8% | 1.2% → 2.8% | 22.6% |
| 12 | 3.3% → 7.7% | 0.7% → 6.3% | 0.9% → 2.5% | 18.9% |
| 14 | 1.5% → 5.3% | 0.4% → 4.6% | 0.6% → 1.7% | 15.8% |
| 16 | 0.4% → 3.7% | 0.4% → 3.7% | 0.4% → 1.4% | 13.9% |
| 20 | 0.0% → 1.4% | 0.4% → 1.9% | 0.2% → 1.1% | 11.4% |

## 2. 新版有錯時 · When the new version has a bug

一次更新全部，沒有檢查。Everyone at once, no checks.

| 新版 New version | 充足 Ample | 剛好夠 Tight |
|---|---|---|
| 沒有問題 No bug | 0.30% | 0.57% |
| 特定機型錯誤 Hardware bug：10% 的機器人失敗率 20 倍 · 10% of robots fail 20 times as often | 12.58% | 21.98% |
| 延遲錯誤 Late bug：執行 12 小時後失敗率 5 倍 · fails 5 times as often after 12 hours | 42.59% | 48.85% |

- **延遲錯誤最危險。** 更新後 12 小時內完全正常，任何提早做完的檢查都看不出來。W17 會看哪種更新策略擋得住。**The late bug is the most dangerous**: for 12 hours nothing is wrong, so any check that ends sooner misses it. W17 tests which strategy stops it.

## 3. 新情境的核對 · Checks of the new scenarios

一次只開一個，人力充足。± 是平均值的 95% 誤差。One at a time with plenty of staff. ± is the 95% margin of the mean.

| 量測 Measure | 公式 Formula | 模擬 Simulated |
|---|---|---|
| 伺服器斷線的停工時間 Server cut, time stopped | 1.542% | 1.510% ±0.102 |
| 每次缺零件等候，占 4 小時 Wait per missing part, share of 4 hours | 95.833% | 95.796% ±0.099 |
| 老機器人的整體失敗率 Failure rate with old robots | 0.139% | 0.140% ±0.001 |
| 環境異常的失敗率 Failure rate with area hazards | 0.113% | 0.116% ±0.004 |
| 特定機型錯誤的失敗率 Failure rate with a hardware bug | 0.255% | 0.256% ±0.001 |
| 延遲錯誤的失敗率 Failure rate with a late bug | 0.379% | 0.380% ±0.002 |
| 需求有限時的閒置時間 Idle time with limited demand | 30.000% | 30.000% ±0.000 |

需求起伏（白天多、夜間少）已加入模型，但沒有列入上表的比較，因為它改變的是要做多少，而不是哪裡出錯，也還沒有用在其他實驗。Demand that rises by day and falls at night is in the model but not in the comparison: it changes how much there is to do, not what goes wrong. No experiment uses it yet.

## 相關研究 · Related work

業界和學界的做法，以及和這裡的差別：[參考文獻 references](../references/W09-W17.md)。What others do and how this differs.

## 限制 · Limitations

- 讀過實測研究後，排名不可信：小停頓的頻率和我們相近，但斷線短得多、維修時間長短不一、故障會集中發生，見[全文筆記](../references/fulltext-reliability.md)。Measured studies show that the ranking cannot be trusted: small stops are about as frequent as ours, but links are lost for far shorter times, repairs vary in length and failures come in clusters.
- **情境的嚴重程度都是自選的，排名會隨設定改變。** 可靠的是這個機制：幾種問題合起來超過某種資源的餘裕時會放大，早就超過時則彼此重疊。**The severity of each scenario is chosen, and the ranking would change with it.** What holds is the mechanism: problems grow together when they jointly use up the spare capacity of a resource, and overlap once it is already used up.
- 沒有地圖，故障車不會擋路，見 [W12](W12-production-readiness.md)。No map, so failed robots block nobody, see W12.
- 「最老的 20%」和電池老化用同一個年齡，容量最小的也最常故障。The oldest 20% are also those with the smallest batteries.
- 停電只影響充電樁；需求不足時，閒置的機器人仍照常耗電。A power cut only stops chargers, and idle robots use as much battery as working ones.
- 沒有模擬人員在各問題間的優先順序，一律先到先修。Repairs are first come, first served.

## 重現 · Reproduce

    python3 -m experiments.w16_scenarios

四核心約 7 分鐘。About 7 minutes on four cores.

[w16_shifts.csv](../../results/w16_shifts.csv) · [w16_summary.csv](../../results/w16_summary.csv) · [w16_together.csv](../../results/w16_together.csv) · [w16_crews.csv](../../results/w16_crews.csv) · [w16_checks.csv](../../results/w16_checks.csv) · [EXPERIMENTS.md](../EXPERIMENTS.md)
