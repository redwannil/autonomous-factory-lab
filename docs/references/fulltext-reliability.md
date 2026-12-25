# C. 故障、維修、斷線、充電與人力：模型該怎麼建 · Failures, repair, links, charging and crews: how the model should be built

**標記 · Marks**：【實測 measured】【廠商 vendor claim】【模擬輸入 simulation input】【手算 our arithmetic】【我們的假設 our assumption】。
讀到的程度寫在每張卡片上：全文 / 部分 / 只有摘要 / 沒讀到。How much was read is on every card: in full / partly / abstract only / not read.

**一句話 · In one line**：我們的「每 17 小時一次」作為**小停頓**是合理的。錯在把每次都當成 10 分鐘的維修、彼此獨立、斷線一次 60 分鐘。
Our "one per 17 hours" is reasonable **for small stops**. What is wrong is treating each as a 10-minute repair, treating them as independent, and making every lost link last 60 minutes.

---

## 1. 重跑前必須改 · Must change before running again

依對結論的影響排序。Ranked by effect on our conclusions.

| # | 輸入或做法 Input or choice | 文獻 Literature | 我們 Ours | 影響 Affects | 基準 Base case | 範圍 Sweep |
|---|---|---|---|---|---|---|
| 1 | **故障彼此獨立** Failures are independent | 會集中發生【實測】：AutoInspect V-A；STRANDS Sec 7（門口、桌邊）；19 台晶圓廠機台中 13 台的真實停機順序比打亂後更差（Dequeant 2017, III-A）· They cluster (measured): AutoInspect V-A; STRANDS Sec 7 (doors, desks); for 13 of 19 chip-factory tools the real order of stops was worse than a shuffled one | 完全獨立 fully independent | **W1, W16, W17** | 每群平均 2 台，同一區 mean cluster 2, same area【我們的假設】 | 1 / 2 / 5 |
| 2 | **斷線** Lost links | 秒級中斷，常見於換基地台【實測，一趟 262 秒】Ohori 2023；實驗室走廊一次約 3 分鐘 Natmeladze 2025 · Gaps of seconds, often at access-point changes (measured, one 262 s trip); one gap of about 3 min in a lab corridor | 5% 的時間，每次 60 分鐘 5% of the time, 60 min each | **W16**（3.17%）, W17 | 2 分鐘、同區一起、共 0.1% 的時間 2 min, whole area together, 0.1% of time【我們的假設】 | 長度 length 5 s / 2 / 5 min；時間 share 0.01 / 0.1 / 1%；手上工作 buffer 0 / 1 / 15 min。60 分鐘只用於全區或全廠 60 min only for an area or site |
| 3 | **單一種故障** One kind of failure | 小停頓約每 22 小時一次，硬體約每 185 小時一次【實測，2 台】PMC13517933 表 13、17 · Small stops about one per 22 h, hardware about one per 185 h (measured, 2 robots) | 0.1% 每次任務 = 每 16.7 小時 0.1% per job = one per 16.7 h | **W1, W16, W17** | 兩條：小停頓每 20 小時；硬體每 200 小時 Two streams: small stop per 20 h; hardware per 200 h | 小停頓 small 5 / 20 / 80 h；硬體 hardware 70 / 200 / 700 h；3,000 h 只作【廠商】端點 only as the vendor end point |
| 4 | **維修固定 10 分鐘** Repair fixed at 10 min | 維修時間差異很大【實測，摘要】Carlson 2004；常用對數常態 Boydstun 2002 · Repair times vary widely (measured, abstract); lognormal is common | 固定 fixed | **W1, W16** | 小停頓平均 5 分鐘；硬體平均 60 分鐘；都用對數常態、標準差等於平均 Small 5 min, hardware 60 min, both lognormal, standard deviation equal to the mean【我們的假設】 | 小停頓 small 2 / 5 / 10；硬體 hardware 30 / 60 / 240 min |
| 5 | **老機器人 3 倍** Old robots ×3 | 自駕車之間差異很小【實測】Min 2022 Sec 6.2；手臂 k = 1.18【實測】· Vehicles differ little (measured); arm cell k = 1.18 (measured) | 最老 20% 是 3 倍 oldest 20% at ×3 | **W16**（6.25%）, **W17** | 1.2 倍 ×1.2 | 1.0 / 1.2 / 1.5；3 只作嚴苛 3 only as severe |
| 6 | **故障率不變** The rate never drifts | 隨時間下降，換新平台又變差【實測】STRANDS、Merkel 2018、Min 2022、TRI 2024 · Falls with time, rises again with a new platform (measured) | 帳面值固定 0.10% nominal fixed at 0.10% | **W17** | 用最近一段資料重算比較標準 Re-estimate the reference from recent data | 帳面 nominal ×0.7 / ×1 / ×1.4；更新後 24 小時 first 24 h after an update ×1 / ×2 |
| 7 | **充電** Charging | 滿充 2.7 小時（LFP）、20→80% 約 1 小時【廠商，轉引】2607.05683 引言；0→100% 30 分鐘【模擬輸入】2505.11136 · 2.7 h full (LFP), about 1 h for 20→80% (vendor, second-hand); 30 min (input) | 0→100% 120 分鐘直線，充到 100% 120 min, linear, to 100% | **W2**, W17 | 20→80% 60 分鐘，80% 以後減半速 60 min for 20→80%, half speed above 80% | 30 / 60 / 100 min；目標 target 60 / 80 / 100%；可中斷 interruptible yes / no；起點 start 15 / 20 / 30% |
| 8 | **自動排除 90%** Self-recovery 90% | 每次嘗試成功 39%【實測】STRANDS 表 2【手算】· 39% per attempt (measured, our arithmetic) | 90%，2 分鐘 90%, 2 min | W1 的延伸 E04 extension | 60%【我們的假設】 | 40 / 60 / 90% |
| 9 | **人員到場時間** Response time | 4–8 分鐘【模擬輸入，醫院】Siwek 2026 · 4–8 min (input, hospital) | W1 沒有 none in W1 | W1, W16 | 2 分鐘 2 min【我們的假設】 | 0 / 2 / 6 min |

**一次改一項，再全部一起改。** 不必全部交叉。Change one at a time, then all together. A full cross is not needed.

### 小型驗算 · A small check

我們另寫一個獨立的小程式（不是實驗室的程式）：1,000 台、20 小時班、開班時沒有故障、先到先修、200 個種子。表中是平均等候分鐘的中位數。固定 10 分鐘那列和 W1 的 95.62 / 7.60 / 0.87 接近，所以可以比較。
We wrote a separate small program (not the lab's code): 1,000 robots, a 20-hour shift that starts with no failures, first come first served, 200 seeds. Values are the median of the mean wait in minutes. The fixed row is close to W1's 95.62 / 7.60 / 0.87, so the rows can be compared.

| 情況 Case | 8 人 staff | 10 | 12 | 14 |
|---|---:|---:|---:|---:|
| 固定 10 分鐘 Fixed 10 min | 97.7 | 8.8 | 0.9 | 0.2 |
| 混合，平均仍約 10 分鐘 Mixture, mean still 10 min | 86.9 | 16.3 | 2.2 | 0.3 |
| 混合，每群平均 2 台 Mixture, clusters of 2 | 86.3 | 18.9 | 4.1 | 1.1 |
| 固定，每群平均 5 台 Fixed, clusters of 5 | 110.1 | 31.7 | 12.1 | 6.0 |
| 混合，每群平均 5 台 Mixture, clusters of 5 | 98.3 | 28.6 | 10.1 | 4.4 |
| 第 3、4 列的基準值，獨立 Base values of rows 3 and 4, independent | 52.5 | 7.4 | 1.0 | 0.1 |

- **集中發生比長短不一更重要。** 12 人時，長短不一讓等候變約 2 倍，每群 5 台變約 13 倍。Clusters matter more than varied lengths: with 12 people, variation roughly doubles the wait, clusters of 5 raise it about 13 times.
- **W1 的主要結論在獨立故障下成立**：10 人沒有緩衝，12 人很好。每群 5 台時，12 人不再夠好。W1 holds for independent failures; with clusters of 5, 12 people are no longer comfortable.
- 這只是檢查，不能取代重跑。群的大小沒有工廠資料。A check, not a replacement for the rerun. No factory data gives the cluster size.

### 可以保留的 · Fine as it is

- **0.1% 每次任務**，只要說明它代表小停頓。0.1% per job, if stated to mean small stops.
- **滿電工作 8 小時**：在廠商範圍內；STRANDS 的機器人一次可跑 12 小時，RL 論文的輸入約 3.5–5.2 小時【手算】。8 h per battery: within vendor figures; STRANDS robots ran 12 h, one paper's inputs give 3.5–5.2 h (our arithmetic).
- **充電 2 小時**可留作較慢的情況，落在文獻範圍中間。A 2-hour charge can stay as the slower case; it lies mid-range.
- **先到先修、成對種子、多次重複**：和文獻做法一致。First come first served, paired seeds and repeats match common practice.
- **裝卸 10 秒、每格 2 秒**：是假設，文獻也用假設。Handling and speed are assumptions here and in the literature.

### 沒有資料的 · Where no data exists

工廠 AMR 車隊的維修時間分布；群的大小；人員到場時間；每位維修人員照顧幾台；全廠斷網的頻率；AGV 電池在現場的老化；工廠充電樁故障率。**這些一定要做範圍測試，並寫明是假設。**
Repair-time distributions for factory AMR fleets; cluster size; response time; robots per maintenance person; how often a whole site loses its network; field ageing of AGV batteries; failure rates of factory chargers. **Sweep all of these and say they are assumptions.**

### 哪些要重跑 · What to rerun

1. **W16**：斷線、老機器人和獨立性都改了，13 個問題的排名不能沿用。Links, old robots and independence all change, so the ranking of 13 problems cannot be kept.
2. **W17**：檢查法假設故障獨立、帳面值不變；兩者都不成立。短充電也可能放不下 10 分鐘的更新。Its tests assume independent failures and a fixed nominal rate; neither holds. Short charges may not fit a 10-minute update.
3. **W1**：加上群集與混合維修。方向應該不變，但 12 人是否夠要重看。Add clusters and mixed repairs. The direction should hold; whether 12 is enough must be checked.
4. **W2**：樁數會變，見下面。錯開充電的結論要在連續多班下再測。The charger count moves, see below. Test the staggering claim over several shifts in a row.
5. **W15**：改完後只需重新核對。Only re-check after the changes.

**W2 樁數【手算】**，1,000 台、滿電 8 小時、靠站 5 分鐘、從 20% 充：現在（到 100%）208 座；20→80% 用 30 / 60 / 100 分鐘時約 108 / 184 / 267 座。
**W2 chargers (our arithmetic)**, 1,000 robots, 8 h battery, 5 min docking, from 20%: 208 today (to 100%); about 108 / 184 / 267 when 20→80% takes 30 / 60 / 100 min.

---

## 2. 六個問題 · The six questions

### Q1 故障與介入 · Failures and interventions

| 來源 Source | 條件 Conditions | 次數 Counts | 間隔 Interval | 95% 範圍 range【手算】 |
|---|---|---|---|---|
| PMC13517933 表 13、17 | 2 台 AMR，類倉庫，約 1 個月 2 AMRs, warehouse-like, about a month | 4 次硬體 / 740 小時 4 hardware / 740 h | 185 h | 72–679 h |
| 同上 same | 暴露 333 小時 333 h exposure | 15 次急停 15 emergency stops | 22 h | 13–40 h |
| AutoInspect，RACE | 49 天，實際活動 13 小時 49 days, 13 h active | 13 次（不算輕微）13 non-minor | 每活動小時 1 次 one per active hour | 0.6–1.9 h |
| AutoInspect，JET | 35 天，活動 19.5 小時 35 days, 19.5 h active | 6 次（不算輕微）6 non-minor | 3.3 活動小時 active hours | 1.5–8.9 h |
| STRANDS 表 | 辦公室與照護機構 offices and care site | 43 次終止 43 run-ending | 2014：約 28 h；2015：約 214 h（日曆時間 calendar） | — |
| Carlson & Murphy（摘要 abstract） | 野外機器人 field robots | — | 8 h（2003）、24 h（2004） | — |

- 工廠的 AMR 介入率**幾乎沒有公開資料**。上表最接近工廠的只有第一篇，而它自己說不是為了統計可靠度。Public data on AMRs in factories is almost absent. Only the first paper is close, and it says so itself: "The objective of the dataset was not to statistically characterize the long-term reliability of a commercial AMR fleet" (PMC13517933, Sec 5.2).
- **會集中 They cluster**："In practice, interventions tended to be clustered together, likely due to configuration or hardware issues causing repeated failures." (2404.12785, V-A)
- **和地點有關 Tied to places**："They are largely clustered around areas where it was difficult to navigate, such as near doors, and close to desks." (1604.04384, Sec 7)
- **真實停機不獨立 Real down-times are not independent**："dependent behaviors might actually be the rule with potentially considerable consequences in terms of cycle time" (1711.06261, Abstract)。變差時週期平均多 174%，中位數多 64%；2 台反而更好。Where worse, cycle time rose 174% on average and 64% at the median; 2 tools were better. 作者也說，實際工廠會調整人力，差距不會這麼大。The authors add that real factories adapt, so the true gap is smaller.
- **車與車差異小 Vehicles are alike**："indicating little population heterogeneity among the event processes" (2102.01740, Sec 6.2)。這是自駕車的脫離事件，不是硬體磨損。These are self-driving disengagements, not wear.

### Q2 維修與到場 · Repair and response

固定 10 分鐘**當平均值可以，當分布不行**。Fixed 10 minutes is defensible **as a mean, not as a distribution**.

- Law & McComas 1999：用平均值取代分布「可能得到完全錯誤的結果」；例子中等候從 98 件變 0 件。Replacing a distribution by its mean "may produce completely erroneous results"; in their example 98 waiting jobs become 0.
- Boydstun 等 2002："many repair systems exhibit repair times that follow a log-normal distribution"。軍機維修，分輕、中、重。Aircraft repair, split into light, medium and hard.
- 沒有資料時，Law & McComas 建議停機時間用 gamma、形狀 1.4。With no data they advise a gamma downtime with shape 1.4 (Fig. 6).
- 同樣 85% 可用率，停機長短不同，週期倍數從 2.54 到 6.12（Keith 2024）。At the same 85% uptime, longer stops moved the cycle-time factor from 2.54 to 6.12.
- **建議的混合 Mixture**：11 次中 10 次小停頓（5 分鐘），1 次硬體（60 分鐘）。平均正好 10 分鐘，每 1,000 台工作中的機器人約需 9.2 人【手算】，所以能和 W1 直接比。10 in 11 are small stops (5 min), 1 in 11 is hardware (60 min). The mean is exactly 10 minutes and the load about 9.2 people per 1,000 working robots (our arithmetic), so it compares directly with W1. 5 和 60 分鐘是假設。5 and 60 are assumptions.

### Q3 斷線 · Lost links

- **實測 Measured**：運作中的工廠 450×250 公尺、94 個基地台，一趟 262 秒中有 150 秒（57.3%）訊號太弱或正在切換；最好的選法也有 31%（Ohori 2023）。這是通訊品質不足的時間，**不是**每台都停 57%。An operating factory, 94 access points: in one 262 s trip the signal was too weak or switching for 150 s (57.3%), 31% at best. This is time of poor link, **not** time stopped.
- **會不會停要看設計 Whether robots stop depends on design**："Once the wireless communication used for controlling safety is lost, the AGV will come to an emergency stop" (PMC10611018, Sec 1)。但 PMC13517933 的機器人會繼續做手上的工作。In PMC13517933 robots keep working locally.
- **切換基地台 Roaming**："a short interval (up to a few seconds)" (2404.18313)。是說明，不是量測。A statement, not a measurement.
- **還沒確認 Unverified**：Bang 等人 2025 的 1,164 次、80 台、5,489 秒，原文打不開。The Bang et al. figures; the paper could not be opened.
- 所以 5% × 60 分鐘對單台沒有依據。So 5% × 60 min has no support for single robots.

### Q4 充電 · Charging

- **兩篇論文結論相反，正好支持 W2「看情況」。Two papers disagree, which fits W2's "it depends".**
  - 2505.11136："Fixed-threshold strategies with target thresholds of 80% to 100% violate queue constraints and result in long service times" (Sec 3.2)。40 台、3 座樁。40 robots, 3 chargers.
  - 2607.05683：固定規則中，15–20% 開始、充到 100% 最好。4 或 6 台、2 座樁。Among fixed rules, 15–20% up to 100% was best; 4 or 6 robots, 2 stations.
- **可中斷充電很有用 Interruptible charging helps**：有工作就在 50% 以上中斷，服務時間少 33%【模擬】。Stopping a charge above 50% when work waits cut service time by 33% (simulated).
- **真實機器人的做法 What one real robot does**：KTH 的實驗室每班把充電上限從 75% 降到 40%，差 5% 就補充（2610.02428, Methods）。The KTH lab lowers the ceiling from 75% to 40% over a shift and tops up at a 5% gap.
- **老化 Ageing**：只有實驗室資料，用真實堆高機負載測三顆電芯（PMC10749244）；文字沒有給容量損失的數字。沒有 AGV 現場資料。基準用剩 80–100%，嚴苛 70–100%【我們的假設】。Lab data only, three cells under a real forklift load; the text gives no capacity-loss figure. No AGV field data. Use 80–100% left as base, 70–100% as severe (our assumption).

### Q5 人力 · Staffing

- **W1 有理論支持 Theory supports W1**：人力等於平均需求時 "all customers wait" (1907.12650 v4, Sec 2.1)。該加的緩衝約為平均需求的平方根。When staff equal mean load everyone waits; the buffer should grow with the square root of the load.
- **群集要線性加人 Clusters need staff in proportion**："the safety staffing must be square root in the arrival rate but linear in the batch size" (Sec 1.1)。
- 封閉系統也適用平方根法則，包括一般維修時間（Momčilović & Motaei 2018，摘要）；護理人力模型對一般服務時間也穩健（de Véricourt & Jennings 2011，摘要）。The square-root rule also covers closed systems with general repair times, and a closed nurse model stays robust to general service times (abstracts).
- **W16「共用人力的問題只在餘裕用完前互相放大」**：方向符合排隊理論，但**沒有一篇論文直接測過**，只能寫「與理論一致」。The direction fits queueing theory, but **no paper read tests it**. Write "consistent with theory", not "supported by".
- 旁證 Side evidence：醫院模擬中，人從 62 減到 44，差距由 0.191 升到 0.455（2611.37626）；46% 的任務開始時沒有空閒人員，隨機時刻只有 18%。所以需求尖峰和缺人會同時出現。In a hospital simulation, going from 62 to 44 staff widened a gap from 0.191 to 0.455; 46% of missions start with nobody idle against 18% at random times.
- 遠端監督集中管理省 25–37%，但尖峰是平均的 3–4 倍（2409.09500，只有高速公路匯入、一天）。Pooling saves 25–37% but peaks are 3–4 times the mean (highway merges, one day).
- **沒找到任何實測的 AMR 維修人力比。No measured maintenance ratio for AMR fleets was found.**

### Q6 驗證 · Validation

| 步驟 Step | 誰做 Who | 我們 Ours |
|---|---|---|
| 和實際紀錄比 Compare with real logs | Fischel & Lange 2020：一年 OEE 差 1% 以內 within 1% OEE；Sellen 2023："98.85% as accurate as the live system" | **沒有 none** |
| 重複次數 Repeats | 10 × 48 h，信賴區間小於平均的 1%（1801.06703）；20 種子 × 18 條件、成對（2611.37626）；10 次（Müller）· 10 runs with a CI under 1% of the mean; 20 paired seeds; 10 runs | 有 yes |
| 暖機 Warm-up | 7 天（2611.37626）；365 天（Keith 2024） | W1 從空的開始 starts empty |
| 敏感度 Sensitivity | ±10%（PMC13517933） | 部分 partly |
| 報告清單 Reporting checklist | STRESS（2611.37626） | 沒有 none |

我們有核對程式（verification），沒有用真實資料驗證（validation）。We have verification, not validation against data.
可用的公開資料 A usable open dataset：MoRoOp（2610.02428），一台 AMR、九班各 8 小時、1,382 個任務，含卡住原因和電量。作者說它**不代表**工業現場。One AMR, nine 8-hour shifts, 1,382 jobs, with stuck reasons and battery levels. The authors say it is **not** representative of industry.

---

## 3. 論文卡片 · Paper cards

### 指定的十篇 · The ten assigned

**A1. PMC13517933** — Werbińska-Wojciechowska, Giel & Stryhunivska, *A Digital Twin-Driven Sensing and Fuzzy Decision Framework for Safety Monitoring of Autonomous Mobile Robot Systems in Intralogistics*, Sensors 2026, 26(16), 5284. **全文 in full**（附錄表略讀 appendix tables skimmed）
實測 Measured：2 台、740 小時、4 次硬體故障；333 小時內 15 次急停；完成 486 / 506 個任務。2 robots, 740 h, 4 hardware failures; 15 emergency stops in 333 h; 486 of 506 tasks done.
對我們 For us：最好的一組數字，但很小。沒有維修時間。文中有小錯，例如近碰撞率用了不同分母。Our best numbers, but small. No repair times. Minor slips inside, such as a different denominator for near-collisions.

**A2. 2404.12785** — Staniaszek, Flatscher, Rowell, Niu, Liu, You, Skilton, Fallon & Hawes, *AutoInspect: Towards Long-Term Autonomous Industrial Inspection*, ICRA Workshop on Field Robotics 2024. **全文 in full**
實測 Measured：RACE 49 天、84 趟、25 次介入；JET 35 天、81 趟、16 次。MTBI 78 與 140 小時是**日曆時間**。RACE 49 days, 84 missions, 25 interventions; JET 35 days, 81 missions, 16. The 78 h and 140 h are **calendar time**.
注意 Note：49×24÷13 是 90，不是 78；140 則吻合【手算】。49×24÷13 gives 90, not 78; 140 fits (our arithmetic).
對我們 For us：不能和我們的工作小時相比。支持群集和「很久才出現的錯誤」（W17）。Not comparable with our working hours. Supports clusters and late bugs (W17).

**A3. 1907.12650** — Daw, Hampshire & Pender, v1 2019 *Beyond Safety Drivers: Staffing a Teleoperations System for Autonomous Vehicles*; v4 2023 *How to Staff When Customers Arrive in Batches*. **部分 partly**（正文全讀，證明未讀 main text read, proofs not）
模型 Model：成批到達的排隊。A queue with batch arrivals. "even if systems with large batch arrivals are well staffed, there will be non-trivial waiting yet low system utilization" (v4, Sec 1).
對我們 For us：用率低不代表夠人。A low utilisation does not mean enough people.

**A4. 2111.06437** — Dahiya, Akbarzadeh, Mahajan & Smith, *Scalable Operator Allocation for Multi-Robot Assistance: A Restless Bandit Approach*, 2021（IEEE Trans. Control of Network Systems）. **部分 partly**（證明未讀 proofs not read）
模擬 Simulation：故障機率是假設的（每步 0.2–0.5），最多 25 台，機器人彼此獨立。Fault probabilities are made up; up to 25 robots, independent.
對我們 For us：先救誰有差；不能拿來當故障率。Whom to help first matters; not a source for rates.

**A5. 2409.09500** — Hickert, Yan & Wu, *A Data-Informed Analysis of Scalable Supervision for Safety in Autonomous Vehicle Fleets*, 2024. **全文 in full**
實際車流加排隊模型：只有高速公路匯入，一天，1,097 處。Real traffic plus a queueing model: highway merges only, one day, 1,097 places.
對我們 For us：合併人力有用；尖峰決定人數。Pooling helps; peaks set the number.

**A6. 2505.11136** — Bischoff, Rinciog & Meyer, *Reinforcement Learning for AMR Charging Decisions: The Impact of Reward and Action Space Design*, 2025. **全文 in full**
真實訂單（89 天、40 萬筆），充電與耗電是假設。最好的學習法 581.85 秒，最好的規則 628.33 秒。Real orders (89 days, 400,000), assumed charging and drain. Best learned policy 581.85 s, best rule 628.33 s.
對我們 For us：加入可中斷充電。Add interruptible charging.

**A7. 2607.05683** — Shaji, Sobhanan & Defryn, *Deep Reinforcement Learning for Dynamic Battery Management of Autonomous Order Pickers*, 2026. **全文 in full**
模擬 Simulation：4 或 6 台，比最強對照多完成最多約 6 個**百分點**。4 or 6 robots; up to about 6 percentage **points** more orders done.
對我們 For us：規模比我們小很多，趨勢可參考，數字不行。Far smaller than ours; use the trend, not the numbers.

**A8. 1801.06703** — Merschformann, Lamballais, de Koster & Suhl, *Decision Rules for Robotic Mobile Fulfillment Systems*, 2018. **全文 in full**
輸入 Inputs：最高 1.5 m/s、加速 0.5 m/s²、舉放貨架 3 秒、撿貨 8 秒；電池無限、沒有故障。Top speed 1.5 m/s, 0.5 m/s², 3 s to lift or store, 8 s to pick; endless battery, no failures.

**A9. 2612.11098** — Franke, Kania, Öztekin, Reining & Kirchheim, *An Open-Source Framework for Early-Stage Warehouse Planning of Mobile Robot Fleets*, 2026. **全文 in full**
6 台虛擬機器人、9 張訂單、沒有故障或充電。6 virtual robots, 9 orders, no failures or charging. "designed as a feasibility check, not as a reliability, throughput or scalability benchmark" (Sec 3.2)

**A10. 2508.00724** — Li, Li, Wu & Zhou, *Petri Net Modeling and Deadlock-Free Scheduling of Attachable Heterogeneous AGV Systems*, 2025. **部分 partly**（證明與部分比較表略讀 proofs and some tables skimmed）
真實電池廠布局，假設沒有故障。第 5 台載具讓延誤 634.58→76.18，第 6 台只再到 30.91。Real battery-plant layout, fault-free vehicles. The fifth carrier cut tardiness from 634.58 to 76.18, the sixth only to 30.91.

### 另外找到的 · Further papers

**B1. 1604.04384** — Hawes 等 et al., *The STRANDS Project: Long-Term Autonomy in Everyday Environments*, 2016（IEEE Robotics & Automation Magazine 24(3), 2017）. **全文 in full**【實測】 104 天、116 公里、43 次終止。同一專案第二年，每趟時間從約 28 變 214 小時：可靠度會成長。碰撞、導航、地毯三種自動排除，900 / 2,288 次成功。104 days, 116 km, 43 run-ending events. Run length grew from about 28 to 214 h in a year. Self-recovery worked in 900 of 2,288 attempts.

**B2. 2401.01474** — Bajracharya 等 et al.（Toyota Research Institute）, *Demonstrating Mobile Manipulation in the Wild: A Metrics-Driven Approach*, 2024. **全文 in full**【實測】 六次、每次一週的商店測試；整體任務成功率 21.4%→35.7%；換平台後變差；實驗室結果明顯較好。會動手的機器人，不是搬運車。Six week-long store tests; success 21.4%→35.7%; worse after a new platform; better in the lab. A manipulator, not a carrier.

**B3. 2102.01740** — Min, Hong, King & Meeker, *Reliability Analysis of Artificial Intelligence Systems Using Recurrent Events Data from Autonomous Vehicles*, J. Royal Statistical Society C 71(4), 987–1013, 2022. **部分 partly**（正文 main text）【實測】 加州四家公司，每千英里 0.083–0.593 次；四家中三家下降。Four firms, 0.083–0.593 events per 1,000 miles; three of four fell.

**B4. 1812.08901** — Merkel, *Software Reliability Growth Models Predict Autonomous Vehicle Disengagement Events*, 2018. **部分 partly**（主要結果 main results）【實測】 Waymo 與 Cruise 的脫離事件符合「越用越可靠」的模型。Waymo and Cruise events fit a reliability-growth model. 對 W17 For W17：用舊資料當標準會過時。An old reference goes stale.

**B5. 1711.06261** — Dequeant, Lemaire, Espinouse & Vialletelle, IESM 2017. **全文 in full**【實測停機＋模擬】 STMicroelectronics Crolles 19 台、一年。13 台更差、2 台更好、3 台沒差、1 台無法判定。19 tools, one year: 13 worse, 2 better, 3 no difference, 1 undecided.

**B6. PMC10611018** — Ohori, Yamaguchi, Itaya & Matsumura, *A Machine-Learning-Based Access Point Selection Strategy for Automated Guided Vehicles in Smart Factories*, Sensors 2023, 23(20), 8588. **全文 in full**【實測】 見 Q3。只有約 4.5 分鐘的資料。See Q3. Only about 4.5 minutes of data.

**B7.** Natmeladze, Piteľ, Židek & Romaniuk, *Research on the Implementation of New Communication Technologies to Improve Quality and Stability in Motion Control of Autonomous Mobile Robots*, Technologies 2025, 13(12), 556. **部分 partly**【實測，大學走廊 university corridor】 Wi-Fi 6E 平均掉 1.71% 封包，延遲最高 3,120 毫秒，一次約 3 分鐘中斷；專用 5G 沒有掉。Wi-Fi 6E lost 1.71% of packets, delays up to 3,120 ms, one gap of about 3 min; private 5G lost none.

**B8. 2404.18313** — Scanzio, Rosani, Formis, Cavalcanti, Frascolla, Marchetto 等 et al., *Multi-Link Operation and Wireless Digital Twin to Support Enhanced Roaming in Next-Gen Wi-Fi*, WFCS 2024. **部分 partly** 說明，不是量測。A statement, not data.

**B9. PMC10749244** — Vilsen & Stroe, *Dataset of lithium-ion battery degradation based on a forklift mission profile…*, Data in Brief 52 (2024) 109861. **全文 in full**【實驗室實測 lab】 三顆 180 Ah LFP，35 / 40 / 45°C。Three 180 Ah LFP cells.

**B10.** Issametova 等 et al., *Reliability in Robotics and Intelligent Systems: Mathematical Modeling and Algorithmic Innovations*, Mathematics 2026, 14(3), 580. **部分 partly**【實測】 一個 FANUC 手臂站，5,400 小時、27 次故障。k = 1.18 配 η = 9,200 小時，和平均間隔 207 小時不一致，請小心引用。One FANUC cell, 5,400 h, 27 failures. k = 1.18 with η = 9,200 h does not fit a 207 h mean interval; cite with care.

**B11. 2611.37626** — Siwek & Świetlicka, *When Hospital Robots Ask Staff for Help: Forecasting Human Support in Robot Dispatch*, 2026. **部分 partly**（附錄未讀 appendix not read）【模擬】 每趟 2% 故障、平均 12 分鐘指數分布，都是假設。方法嚴謹，可作範本。2% faults per mission and exponential 12 min recovery are assumed. A good model for method.

**B12. 2610.02428** — Klein & Jeong, *Autonomous mobile robot operations in production logistics: a dataset of jobs, dispatch events and robot states*, 2026. **全文 in full**【實驗室實測 lab】 見 Q6；文中沒有列出故障次數，要下載資料才能算。See Q6; failure counts are not in the text, only in the data.

**B13. 2512.15215** — Brorsson 等 et al., *Infrastructure-based Autonomous Mobile Robots for Internal Logistics – Challenges and Future Perspectives*, 2025. **部分 partly** Volvo 工廠 6 台、每天最多 130 趟；機器人遇障礙就停、不繞路。沒有故障率。Six robots at Volvo, up to 130 trips a day; they stop at obstacles and do not re-plan. No failure rates.

**B14. 2511.07071** — Müller, *Multi-Agent Reinforcement Learning for Deadlock Handling among Autonomous Mobile Robots*（博士論文 dissertation）, 2025. **部分 partly**（只讀 3.1 節 Sec 3.1 only）【模擬輸入】 可用率 91 / 95 / 99%，維修 5 / 30 / 120 分鐘，8 小時 × 10 次。Availability 91 / 95 / 99%, repair 5 / 30 / 120 min, 8 h × 10 runs.

**B15.** 冬季模擬研討會 Winter Simulation Conference：Law & McComas 1999, *ExpertFit*（全文 in full）；Fischel & Lange 2020（全文 in full）；Sellen 2023（全文 in full）；Keith 等 2024（全文 in full）；Boydstun 等 2002（部分 partly）。見 Q2、Q6。See Q2 and Q6.

**B16. 2204.01079** — Manafzadeh Dizbin, *Modelling and Control of Production Systems based on Observed Inter-event Times*, 博士論文 dissertation, 2020. **部分 partly**（只讀 2.2 節 Sec 2.2 only）整理多個工廠的事件間隔有相關性。Collects evidence that factory inter-event times are correlated.

### 協調者補充的核心論文 · Core papers added later

| 論文 Paper | 讀到 Read | 有用的內容 What it gives |
|---|---|---|
| Kunze 等 et al. 2018, 1807.05196（長期自主調查 survey） | 部分 partly | STRANDS 與 Willow Garage 最長連續 28 與 13 天 longest runs 28 and 13 days |
| Carlson & Murphy 2003, ICRA, 274（*Reliability analysis of mobile robots*；是 2003，不是 2004 it is 2003, not 2004） | 摘要 abstract | 【實測】13 台、MTBF 8 小時、可用率低於 50% 13 robots, MTBF 8 h, availability under 50% |
| Carlson, Murphy & Nelson 2004, ICRA, 4987 | 摘要 abstract | MTBF 24 小時、可用率 54%；平均值 "not reliable predictors for future failures" |
| Carlson & Murphy 2005, IEEE T-RO 21(3), 423 | 摘要 abstract | 6–20 小時 6–20 h |
| Biswas & Veloso 2013, IJRR 32(14), 1679 | 摘要 abstract | 130 公里、1,082 次、182 小時；摘要沒有介入率 130 km, 182 h; no intervention rate in the abstract |
| Biswas & Veloso 2016, *The 1,000-km Challenge*, IEEE Intelligent Systems | 摘要 abstract | 4 台、1,000 公里；**要取得** must be obtained |
| Singh, Dang, Akçay, Adan & Martagan 2021, EJOR 298(3), 855 | 摘要 abstract | 可部分充電，有臨界電量 partial charging with a critical threshold |
| Zou, Xu, Gong & de Koster 2018, *Evaluating battery charging and swapping strategies in a robotic mobile fulfillment system*, EJOR 267(2), 733–753 | 摘要 abstract（全文要登入 full text needs a login） | 【模型】換電池比插電充電的作業時間最多好 4.88%；邊工作邊感應充電最好；年成本是換電池較高。(model) Swapping beats plug-in charging by up to 4.88% in throughput time; inductive charging is best; swapping costs more a year |
| Kabir & Suzuki 2018, IJPR 57(2), 624 | 摘要 abstract | 同時減少路程與等候的選站法最好 choosing stations by travel plus waiting works best |
| Arts, Boute, Loeys & van Staden 2024, EJOR 322(3), 725 | 摘要 abstract | 維護最佳化回顧，沒有我們要的數值 review, no input values |
| Momčilović & Motaei 2018；de Véricourt & Jennings 2011 | 摘要 abstract | 見 Q5 see Q5 |

**必須取得原文 · Must be obtained**（這次沒有可開的全文，多數連摘要也沒有 no full text reachable, and mostly no abstract either）：Zou 等 2018 全文 full text；Boccia 等 2022（EJOR 307(2), 590）；Kabir & Suzuki 2018（Computers & Industrial Engineering 117, 225）；Schmidt 等 2015；Ma, Zhou & Stephen 2021（Simulation Modelling Practice and Theory 106, 102146）；Kawakami & Takata 2012（**老化最相關 most relevant to ageing**）；Haque & Armstrong 2007（EJOR 179(2), 469）；de Jonge & Scarf 2020；Díaz & Fu 1997；Bang 等 2025（**斷線數字全靠它 our link numbers rest on it**）。

---

## 4. 更正 · Corrections

| 檔案 File | 現在寫 Now | 應改為 Should be |
|---|---|---|
| published-numbers.md，巡檢列 inspection row | 「人工介入平均間隔 78 小時」「場地歸屬未確認」「偏悲觀」 | **日曆時間**。場地是 RACE（UKAEA Culham）。依活動時間是每小時 1 次；JET 是每 3.3 小時 1 次。判斷改為「偏樂觀，但不同類」。**Calendar time.** The site is RACE, UKAEA Culham. Per active hour it is one per hour; JET one per 3.3 h. Verdict: optimistic, but a different kind of robot. |
| published-numbers.md，第 1 節；REPORT.md 第 103 行 | 「公開數字從 78 小時到 3,000 小時以上，差 5 到 180 倍」 | 每活動小時從 1 小時到 3,000 小時以上，看怎麼定義。小停頓約 22 小時，和我們的 17 小時接近；硬體約 185 小時。From 1 to over 3,000 active hours, depending on the definition. Small stops about 22 h, close to our 17; hardware about 185 h. |
| published-numbers.md，AMR 列 AMR row | 「約 185 小時一次」「偏悲觀」 | 數字正確。補上：333 小時 15 次急停。「偏悲觀」只適用硬體。The number is right. Add 15 emergency stops in 333 h. "Pessimistic" holds for hardware only. |
| published-numbers.md，每格 2 秒 2 s per cell | 「平均 1.3 m/s」→ Merschformann | 該文用**最高 1.5 m/s**，全文沒有 1.3。1.3 要另找來源。That paper uses a **maximum of 1.5 m/s**; 1.3 does not occur in it. Find another source. |
| published-numbers.md，裝卸 10 秒 handling | 「舉起貨架 1–3 秒」 | 可補 Merschformann：舉或放 3 秒【模擬輸入】。Add Merschformann: 3 s to lift or store (input). |
| published-numbers.md，老機器人 old robots | 「同篇的主要場地幾乎固定 · almost constant at that paper's main site」 | 誤讀：指曲線的**中段時間**，不是另一個場地。並註明 η 9,200 小時和 207 小時間隔不一致。A misreading: it means the **middle part of the time curve**, not a site. Note the mismatch between η 9,200 h and 207 h. |
| published-numbers.md，維修列 repair row | 「另一篇測 5、30、120 分鐘」 | 數字正確。原始研究是 Müller 等 2021，由 2511.07071 轉述；另有可用率 91 / 95 / 99%。The numbers are right. The study is Müller et al. 2021, reported in 2511.07071, with availability 91 / 95 / 99%. |
| published-numbers.md，第 2 節 section 2 | 「唯一找到的工廠實測約 0.001%」 | 不再是唯一：另一座工廠一趟中有 31–57% 時間訊號不足（秒級）。且 0.001% 只算超過 3 秒的，仍未核對。No longer the only one: in another factory 31–57% of one trip had a poor signal, in pieces of seconds. The 0.001% counts only losses over 3 s and is still unverified. |
| published-numbers.md，第 3 節 section 3 | 充電 2 小時「偏悲觀」 | 對快充 AMR 成立；LFP 滿充約 2.7 小時（轉引）比我們慢。改為「在範圍中間」。True against fast-charging AMRs; a full LFP charge of about 2.7 h (second-hand) is slower than ours. Say "mid-range". |
| published-numbers.md，查不到 nothing found | 「機器人自動排除故障的比例」 | 有一筆：STRANDS，每次嘗試 39%。One data point: STRANDS, 39% per attempt. |
| published-numbers.md，查不到 nothing found | 「AGV 電池在現場的實測老化」 | 仍然沒有；但有用真實堆高機負載的實驗室資料（Vilsen & Stroe）。Still none in the field; lab data under a real forklift load exists. |
| W01-W08.md，Daw 列 Daw row | 「自駕車遠端客服要排多少人」 | 只適用 v1。2023 年改名 *How to Staff When Customers Arrive in Batches*，重點是成批到達時緩衝要隨批量線性增加。True of v1 only. Retitled in 2023; the lesson is that the buffer grows linearly with batch size. |
| W01-W08.md，Hickert 列 Hickert row | 「比每車一人少 99% 以上」 | 只算高速公路匯入、一天的車流。Highway merges only, one day of traffic. |
| W01-W08.md，2607.05683 | 「最多增加 6%」「標題與作者未確認」 | 約 6 個**百分點**，4 或 6 台。Shaji, Sobhanan & Defryn，標題見 A7。About 6 percentage **points**, 4 or 6 robots; title in A7. |
| W01-W08.md，2508.00724 | 沒有作者 no authors | Li, Li, Wu & Zhou；假設沒有故障。Fault-free vehicles. |
| W09-W17.md，Franke 列 Franke row | 「摘要看不出有沒有故障」 | 全文確認：沒有故障也沒有充電，機器人是虛擬的。Full text: no failures, no charging, virtual robots. |
| W09-W17.md，WSC 2023 列 row | 沒有作者 no author | Sellen；沒有提到故障。No failures mentioned. |
| README.md；三個檔案的開頭 file headers | 「沒有打開原文」/ "No source was opened" | 對本檔列為全文或部分的論文已不成立。逐列更新「讀到」。No longer true for papers marked here as read in full or partly. Update the "Read" column row by row. |

確認無誤 · Confirmed：PMC13517933 的 740 小時、4 次、185 小時。The 740 h, 4 failures and 185 h.
沒有核對 · Not checked：廠商、ITRS、港口、電動車充電和專利的數字。Vendor, ITRS, port, car-charger and patent figures.
