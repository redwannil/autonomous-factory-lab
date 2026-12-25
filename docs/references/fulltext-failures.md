# 模型該怎麼建：從論文原文看 · How the model should be built, from the papers themselves

查詢日 Searched 2026-12-25。「讀完」「讀部分」「沒讀」都照實標示。標「手算」的數字是我們自己算的，不是論文寫的。
Papers are marked read in full, read in part, or not read. "Our arithmetic" means the paper does not state that number.

**一句話 · In one line**：「先移開」有道理，但現在的模型替它省掉了拖車、進場的人和路上的故障。補上這三件，再重跑。
Moving first makes sense, but our model leaves out the tow trip, the people on the floor and failures on the road. Add these three before running again.

## 1. 重跑前必須改 · Must change before running again

依對結論的影響排序。Ranked by effect on the conclusions. (i) 同人力先移開較好 · moving first wins with equal staff；(ii) 一人先移開約等於多一人 · one person clearing is worth about a second person；(iii) 損失遠大於停機 · loss far exceeds own down time.

| # | 選擇 Choice | 文獻 Literature | 我們 Ours | 影響 Affects | 怎麼改 Exact change |
|---|---|---|---|---|---|
| 1 | 人在場內 People on the floor | WareRover §3：替維修人員開安全走廊。Puljiz 2018、Petković 2019：全車隊停。Park 2026：只慢 0–5 秒 · safety corridor; whole fleet stops; or only 0–5 s delay | 人不擋路，也沒有禁區 · people block nothing, no closed zone | (i)(ii)(iii)，方向可能不變，大小會大變 · direction may hold, size will change a lot | 測四種：無；維修點四周 1 格；四周 3 格；全場停。人走路的路線也要算 · Test none, radius 1 cell, radius 3 cells, whole floor; include the walk in and out |
| 2 | 拖車路程 Tow trip | Ebben §6.3：九個步驟，含清路、拖行、處理貨物。Tao 2022：慢速拖行本身就塞車 · nine steps including clearing the route; slow towing itself causes congestion | 1 分鐘後機器人消失，與距離無關 · robot vanishes after 1 min at any distance | (i)(ii)，最可能翻轉 (ii) · most likely to overturn (ii) | 拖車占路走到出口，速度為正常的 1 和 1/2；另測推到最近空格。找出「移開要多久才打平」：1、2、4、8 分鐘 · Tow occupies road to the gate at full and half speed; also push to nearest free cell. Find the break-even: 1, 2, 4, 8 min |
| 3 | 故障地點 Where failures happen | Ebben：按運轉時間，44% 在單向路段。Vainshtein：發生在行走路徑上 · by operating time, 44% on one-way track; on robots' paths | 只在取放點，按任務 · only at pickup and drop-off, per job | (iii) 和繞路的效果 · and the value of detours | 改成每運轉小時的指數分布，行走中也會壞；總故障率先保持不變，再比較 · Exponential per operating hour, also while moving; keep the total rate equal first |
| 4 | 故障率與時間 Rate and durations | Lienert：MTTR 3 分（搜尋摘要）。Vainshtein：40–60 步。Müller：5/30/120 分。Lucas-Estañ：約 704 小時一次、修 38 分（手算）· see cards | 約 23–30 小時一次；修 10 分；全部固定 · one per about 23–30 h; 10 min; all fixed | 25% 和 7% 這兩個數字 · the 25% and 7% figures | 分兩類：短停 1–3 分、硬體 30–60 分。故障間隔 25、100、200、700 小時。時間用指數或對數常態 · Two classes: short stops 1–3 min, hardware 30–60 min; 25, 100, 200, 700 h between failures; exponential or lognormal times |
| 5 | 移開失敗、貨物、同時故障 Failed moves, loads, two failures | Ebben：兩個故障可互卡；移貨 15 分 · two failures can deadlock recovery; load transfer 15 min | 一定成功；不管貨物；不互擋 · always works; loads and other failures ignored | (i)(ii) | 移開失敗 0、10、30%，失敗就原地修；載貨多 0–5 分；另一台故障會擋住拖車 · Moves fail 0, 10, 30% then repair on site; 0–5 min extra if loaded; other failures block the tow |
| 6 | 規劃方法 Planner | Müller §3.1：避免鎖死最好，單向預防最差。LSMART：PIBT 與 LRGW 最好 · avoidance best, one-way prevention worst | N1–N3 自訂規則 · our own rules | (iii) 最大，(ii) 其次 | 用 PIBT 和一個滾動視窗方法重測；N1 只當最差情況 · Repeat with PIBT and one windowed planner; report N1 only as the worst case |
| 7 | 人力分工 Staff split | Ebben：拖車與維修是不同資源。Yan 2018：等工程師有空才修（搜尋摘要）· towing and repair are separate resources | 同一人移開又修理，忙碌 20–49% · same person does both, busy 20–49% | (ii) | 1–4 人；分開「移開」和「修理」的人；忙碌程度測 20–80% · 1–4 staff; separate movers and repairers; staff load 20–80% |

**建議的橫軸 · Suggested axis**：平均同時被擋的格數＝每小時故障數 × 每次擋路小時。我們約 0.41（2 人原地）與 0.13（先移開）（手算）。這樣不同的故障率與時間可以放在同一張圖。Average blocked cells = failures per hour × hours blocked: about 0.41 on site with 2 staff, 0.13 moving first (our arithmetic). It puts all rates and durations on one chart.

**可以不改 · Fine as it is**
- 可用率約 99%（手算），在 Müller 的 91–99% 內。Availability of about 99% (our arithmetic) lies inside Müller's 91–99%.
- 30 組成對種子與信賴區間；同行用 10–30 次。30 paired seeds with intervals; peers use 10–30.
- 故障車只占一格：多數論文也這樣做，前提是另外加上人的禁區。One blocked cell is common, provided the zone for people is added.
- 發現故障 30 秒：比擋路 12 分鐘短很多，但請列入敏感度測試。30 s to notice is small next to 12 min of blocking; still include it in the sensitivity runs.

## 2. 五個問題 · The five questions

### Q1 故障怎麼建模 · How failures are modelled

| 論文 Paper | 頻率 Rate | 時間 Duration | 地點 Where | 誰處理 Who | 擋住 Blocks |
|---|---|---|---|---|---|
| Ebben 2001 §6.3 | 指數，每運轉小時；MTBF 100–1500 h · exponential per operating hour | 修理 12 h（場外）；反應 1 分 · repair 12 h off road, reaction 1 min | 軌道、站點、停車區 · track, terminal, parking | 拖車 tow vehicle | 整段軌道 whole track section |
| Vainshtein 2023 | 每步 0.5% · per step | 40–60 步 steps | 行走路徑 on path | 未說明 not stated | 一格 one cell |
| WareRover 2026 | 1%（單位未說明 unit not stated） | 40 步 steps | 未說明 not stated | 人，走安全走廊 people in a corridor | 走廊 corridor |
| Müller 2021（引自論文 §3.1） | 可用率 availability 91/95/99% | 5/30/120 分 min | – | – | 車輛 vehicle |
| Okumura & Tixeuil 2023 | 最多 1–5 台 up to 1–5 crashes | 永遠 for ever | 任何點 any vertex | 無 nobody | 一點 one vertex |
| Fioravantes 2025 | 對手決定 k 次 adversary picks k | 剛好一步 one step | 任何地方 anywhere | 無 nobody | 一點 one vertex |
| Dead Zones 2026 | 每次模擬一次 once per run | 沒有結束 no end | 指定區 given zone | 無 nobody | 1×1–3×3 |
| Foit 2020 | MTBF 300–700 h | 8 h | – | 移到停車區 to parking | 不擋 nothing |

- 偵測：多數假設馬上知道；Okumura & Tixeuil 只有鄰格看得到。Most assume instant detection; Okumura & Tixeuil only detect from a neighbouring cell.
- 安全：Vainshtein §1 說這類事件 "require a safety perimeter to be enforced"。
- **沒有一篇同時有**：機器人車隊、有限人力、人進場、拖車占路。No paper read combines a robot fleet, limited staff, people entering and a tow using the road.

### Q2 產量損失 · Output loss

| 來源 Source | 條件 Setting | 損失 Loss |
|---|---|---|
| WareRover | 9 台 AGVs, 20×15 | A* 0.34→0.25, CBS 0.36→0.26, DHC 0.33→0.20，即 −26/−28/−39%（手算 our arithmetic）|
| Ebben §6.3 | 360 台 AGVs，模擬 simulated | 準時率 service level 97.2 → 96.2 (MTBF 1500 h) → 93.2 (500 h) → 68.7 (100 h) |
| Foit 2020 | 6 台 AGVs，不擋路 no blocking | −0.7%，小於停機 1.6%（手算）· below own down time 1.6% (our arithmetic) |
| Müller §3.1 圖 Fig. 3.5 | 10 台, 91%；修 repair 5/30/120 min | 目測每小時 read by eye, per hour：避免 avoidance ≈117/111/118；事後解開 recovery ≈117/98/94；預防 prevention ≈82/64/59 |
| Dead Zones | 15 台, 50×50 | 全停約損失 175 件；只封小區約 10–16 件（由圖估計）· full stop loses about 175 jobs, small zone about 10–16 (read from figures) |
| OpenRing 2026 | 20/40% 的車各停一次 stop once | 最多 up to −17%（OpenRing）、−26%（RHCR）|

**25% 和 7% · Our 25% and 7%**：沒有被證實，也沒有被推翻。沒有論文用相同的密度、規劃方法和故障。Neither confirmed nor refuted: no paper matches our density, planner and failures.

- **(i) 同人力先移開較好 · Moving first wins**：方向有實務和道路研究支持，但**沒找到機器人車隊的直接比較**。我們的 18/18 部分來自假設（免費拖車）。Direction supported by practice and road studies; no direct fleet comparison found. Our 18/18 partly follows from a free tow.
- **(ii) 約等於多一人 · Worth a second person**：**沒有文獻可以支持這個數字**。只能說「在這個模型裡」。No published support for the size; say "in this model" only.
- **(iii) 損失遠大於停機 · Loss far exceeds down time**：**要加條件**。故障擋路而且車子避不開時成立（Müller 的事後解開）；不擋路時不成立（Foit）。15–35 倍來自 N1，是最差情況。Conditional: holds when failures block and robots cannot avoid them, not when they do not block. The 15–35 times comes from N1, the worst case.

### Q3 有人比過「先移開」和「原地修」嗎 · Has anyone compared them?

**機器人和 AGV：沒找到。地鐵和道路：有。** 所以這個取捨本身不是新的。For robots and AGVs, none was found. For metro and roads, yes, so the trade-off itself is not new.

- **地鐵 Metro（最直接的比較 most direct）**：Ercolani 等人 2014 用那不勒斯 1 號線模擬「在線上修 10／20／30 分鐘」與「開到維修側線、換一列車」。結論：預估 10 分鐘內修好才值得等。一張表（每日乘客成本，中位數）：移開 175,885 €；原地修 173,002／177,938／186,624 €。原地修只有在最短時比較便宜。The simulation compares repairing on the line for 10, 20 or 30 min with moving the train to a maintenance track. Waiting pays only for repairs under about 10 min. ⚠ 只有搜尋摘要，表號和情境未核對；故障車還能自己開走。Search extracts only: table and scenario unchecked, and the faulty train could still move by itself.
- **道路 Road（讀過該段原文 passage read）**：Skabardonis 等人 1995, p. 2-6–2-7，資料來自 Cambridge Systematics 1990。擋一線、同樣 75 分鐘：車一直在車道 2,700 車時；一半時間在路肩 2,100 車時，少 22%（手算）。One lane blocked, 75 min in both cases: 2,700 vehicle-hours if the vehicle stays in the lane, 2,100 if it is on the shoulder half the time, 22% less (our arithmetic).

其他線索 · Other leads:

| 領域 Field | 來源 Source | 結果 Result | 讀到 Read |
|---|---|---|---|
| 道路 Road | Hamlin 2007, Clemson 論文 thesis, "Steer it and clear it" | 模擬 I-85：輕微事故、擋一線時，先移到路邊讓延誤少約 **11%** · simulated; moving to the roadside cuts delay about 11% | 沒讀原文；數字來自 FHWA 與 VTRC 報告的搜尋摘要 not read; figure from search extracts |
| 道路 Road | Ma, Chowdhury, Fries & Ozbay 2009, J. Transp. Eng. 135(7) 427–439 | 派車規則與巡邏車數都有影響；車越多，規則的差別越小。注意：規則是指**派車**，不是移開或原地修 · policy matters less with more patrols; "policy" means **dispatching**, not clearing against repairing | 只有摘要 abstract |
| 道路 Road | Knoop et al. 2009, EJTIR 9(4) 363–379 | 擋一線：其餘每線流量 −50%；只在路肩：−30%。**移開後仍有影響** · clearing to the shoulder does not remove the effect | 只有摘要 abstract |
| 地下 AGV Underground AGVs | Ebben 2001 §6.3 p.185 | 兩種都提到，用**論證**否決原地修，沒有模擬比較 · names both, rejects on-site repair by argument, no simulated comparison | 讀完該節 section in full |
| MAPF | Lodigiani et al. 2023 §3 | "removing or repairing the blocked agents"：兩種並列，沒比較 · both named, not compared | 讀部分 part |
| 車隊 Vehicles | Tao et al. 2022 | 提到兩種，只算拖行 · mentions both, models towing only | 讀完 full |
| 地鐵 Metro | Placido, D'Acierno, Botte, Gallo & Montella, TRB 2015 (15-0478) | 同一團隊，把隨機性加進復原策略 · same group, adds randomness to recovery choices | 只有摘要 abstract |
| 道路 Road | Fries 論文 dissertation, Clemson | PARAMICS，六種加速清理的工具、五個地點；沒看到數字 · six clearance tools, five sites; no numbers seen | 只有摘要 abstract |

Ebben p.185 對原地修的理由 · on repairing on site: "repair times will be very unpredictable and other traffic is blocked for a long time"。p.183 寫 and p.183: "no literature was found on this topic"（2001 年的說法 · as of 2001）。

**可以寫 · Safe to write**：「道路和地鐵已比較過先移開與原地處理；我們沒找到在機器人車隊、有限人力下的同樣比較。」不可以寫「第一個」。"Roads and metros have compared clearing first with dealing with it on the spot; we found no such comparison for a robot fleet with limited staff." Never write "the first".

**搜尋範圍 · Searched**：AGV／AMR、多機器人路徑規劃、道路、地鐵與鐵路、自動導引運輸、礦車、港口、醫院。礦車和港口沒找到。AGVs, path planning, roads, metro and rail, people movers, mine trucks, ports, hospitals. Nothing found for mines or ports.

### Q4 人走進機器人區 · People entering

- Puljiz 2018: "If a human needs to enter the warehouse the entire fleet of mobile robots needs to stop"；第一個原因是 first reason given: "repairing a broken robot"。背心方案：8–10 公尺減速，8 公尺內停 · vest: slow at 8–10 m, stop within 8 m.
- Petković 2019: 停到 stopped "until the worker has again left the shop floor"。
- WareRover: "the system generates a protected safety corridor for human maintenance"。
- Park 2026: 人和堆高機只造成 0–5 秒延遲，不封路 · people and forklifts only add 0–5 s; no closure.
- Bhosekar 2020（醫院 hospital）：有人靠近就停，作者認為影響很小 · AGVs stop for people nearby; called negligible.
- ISO 3691-4 原文沒看到，所以不引用任何速度上限。Text of ISO 3691-4 not seen, so no speed limit is quoted.

**可能差多少 · How much it could change（手算 our arithmetic）**：每小時約 2.3 次故障時，若人在場內全場就停：原地修每次約 12 分，合計約 28 分／小時；先移開每次約 3 分，合計約 7 分／小時（假設在場外修）。所以嚴格的安全規則**有利於先移開**。但若拖行慢、還要人陪同，優勢會縮小。以一格 2.6 公尺算，8 公尺約 3 格，禁區約 25–29 格，占 400 格的 6–7%。
At about 2.3 failures an hour with a whole-floor stop, on-site repair stops the floor about 28 min per hour and moving first about 7. Strict safety rules therefore favour moving first; a slow, escorted tow reduces that. With 2.6 m cells, 8 m is about 3 cells: a zone of 25–29 cells, 6–7% of the floor.

### Q5 審稿人會要求什麼 · What a referee would ask（我們的判斷 our judgement）

1. **最小模型 Minimal model**：路上故障、拖車占路、人的禁區、隨機時間、有限人力。Failures on the road, a tow that uses the road, a zone for people, random times, limited staff.
2. **基準 Baselines**：無故障；全部停下；不理會；重新繞路（Lienert 2019 的類別）；原地修；先移開；推到最近空格。No failure, stop all, ignore, reroute, on site, move first, push aside.
3. **規劃方法 Planners**：至少一個公開方法，例如 PIBT。At least one published planner.
4. **敏感度 Sensitivity**：故障率、修理時間、**移開時間**、禁區大小、移開失敗率、密度、人力、兩種以上路網。Rate, repair time, move time, zone size, failed moves, density, staff, two or more layouts.
5. **主要結果應是界線圖 Main result as a boundary**：移開時間 ÷ 修理時間在多少以下，先移開才划算；並和地鐵的「約 10 分鐘」對照。The ratio of move time to repair time below which moving first pays, set beside the metro result of about 10 min.
6. **同人力比較 Equal labour**：同樣人時，並報告忙碌程度。Same staff hours, with staff load reported.
7. **統計 Statistics**：暖機、成對種子、信賴區間、公開程式碼。Warm-up, paired seeds, intervals, open code.

## 3. 論文卡片 · Paper cards

### 讀完 · Read in full

- **Fioravantes, Knop, Melissinos & Opler, "When Agents Break Down in Multiagent Path Finding", arXiv 2508.03777, 2025.** 理論，沒有實驗。一次故障＝停一步；k 次最多多花 k 步。不繞路。**對我們**：只是固定路線的上限，不能和 N2、N3 比。Theory, no experiments; one malfunction is one lost step and k of them add at most k. No detours, so it does not compare with N2 or N3.
- **Okumura & Tixeuil, "Fault-Tolerant Offline Multi-Agent Path Planning", AAAI 2023, 37(10) 11647–11654 (2211.13908).** 故障車永遠擋一點；5–80 台；報告成功率和時間，**沒有產量**（附錄證明只略讀）。**對我們**：目的地被擋時，繞路無法解決，要改派工作。Crashed robots block for ever; reports success rate and time, no throughput (appendix proofs skimmed). If the destination is blocked, detours cannot help; reassign the job.
- **Yan, Zhang, Liu, Zhang, Jiang, Chen, Smith & Li, LSMART, arXiv 2602.15721, 2026.** 最多 2,000 台，10 次 × 600 秒。"how to recover from failure" 指**規劃失敗**，不是機器人故障。**對我們**：選規劃方法用，不能當故障文獻。Up to 2,000 robots. "Failure" means the planner failing, not a robot. Use it to choose planners only.
- **Xu et al., WareRover ("It Takes Two to Tango…"), arXiv 2602.13999, 2026.** 9 台、20×15、100 次；數字見 Q2。**對我們**：最直接支持加上人的走廊。Best support for adding a corridor for people. 1% 的單位沒寫，無法換算故障率。The unit of 1% is not given.
- **Ogorelysheva, Howar & Chen, "No Need to Stop the Fleet: Localized Anomaly Isolation via Dead Zones in AGV Fleets", FMAS 2026, EPTCS 457, 163–181 (2610.08524).** 5–25 台、50×50、30 種子。沒有修理、沒有人、沒有解除："a dead zone has no defined end time in our model yet" (§3)。密度約 1%，我們 15%（手算）。**對我們**：「全停」是必要的比較對象。Density about 1% against our 15% (our arithmetic); no repair, people or reopening. Full stop is a baseline we need.
- **Ebben, "Logistic Control in Automated Transportation Networks", PhD thesis, Univ. Twente 2001**（§6.3, pp. 183–201 讀完，其餘部分 · section in full, rest in part）。計畫中的地下系統，用模擬，不是實際營運。拖車速度從 6 提到 12 m/s 幫助小，3 m/s 明顯較差。**對我們**：拖車流程的最好範本，也是必引文獻。Simulated plan for an underground system. Raising tow speed from 6 to 12 m/s helps little; 3 m/s is clearly worse. Best template for the tow, and a must-cite.
- **Vainshtein, Sherma, Solovey & Salzman, "Terraforming…", SoCS 2023 (2305.11510).** 100 台；40–60 步，"verified by Amazon representative in private communication"。挪開**其他**障礙物，產量多 7–11%。**對我們**：短停的時間依據。Basis for short stops; moving other obstacles raises throughput 7–11%.
- **Tao, Čičić & Mårtensson, arXiv 2205.14070, 2022.** 公路車隊；容量 2000，故障時 800，拖行時 1000 輛／小時（假設）。"the low-speed towing process takes a long time"。**對我們**：拖行本身要算成本。The tow itself has a cost.
- **Park et al., Sensors 2026 26(13) 4139.** 10–100 台；人只造成 0–5 秒延遲。People as a small delay only.
- **Petković et al., "Human Intention Recognition for Human Aware Planning…", MED 2020 (2005.11202).** 三層區域：停、避開、減速；預測人的去向讓交付多 4%（1 人）和 29%（3 人）。Three regions: stop, keep out, slow. Better prediction adds 4% (1 person) and 29% (3 people).
- **Chen, Ju, Zhu, Liu & Hu, PLoS ONE 2025 (PMC12404558).** 道路救援隊；1/2/3 隊的最後到達 1753/861/867 秒：加人效果遞減。清理時間假設為零。Rescue teams: diminishing returns; clearing time assumed negligible.
- **Im & Jang, WSC 2025 (micsea111).** 兩頁摘要，**沒有結果** · two-page abstract, no results.
- **Parasrampuria & Barton, WSC 2024, 1728–1739.** 共用天車排程，和我們無關 · shared crane scheduling, not relevant.

### 讀部分 · Read in part

- **Müller, dissertation, OVGU Magdeburg 2025 (2511.07071)**（§2.1, 2.4–2.6, 3.1, 3.3, 4.2.6–4.4, 5, 6）：§3.1 pp. 69–71 轉述 ASIM 2021。"The avoidance strategy consistently yielded the best throughput per hour"。**對我們**：單向路網正是表現最差的「預防」類，要用避免鎖死的方法重測。One-way aisles are the worst class there; repeat with an avoidance planner.
- **Jin & Amin, arXiv 1601.00204, 2017**：事故讓隊伍回堵，平均容量夠也可能無限變長。(iii) 的理論基礎。Queues can grow without limit even with enough average capacity; theory behind (iii).
- **Bhosekar et al., arXiv 2006.10031, 2020**：醫院實例，"the AGV is moved away from the path of other AGVs and taken to maintenance area" · real hospital; moving first is practice.
- **Lucas-Estañ et al., Internet of Things 2026 102189 (2612.16578)**：各部件故障率，合計每年 12.45 次 · part failure rates, 12.45 a year in total (sum is our arithmetic).
- **Foit, Gołda & Kampa, Processes 2020 8(12) 1648**：故障車 "should be manually removed to prevent blockage" · no blocking modelled.
- **Overall et al., Future Transportation 2025 5(4) 171**：128 件事故，時間尾巴很長 · 128 incidents, long tails.
- **Darko & Park, 2207.11132**：延誤隨平均時間平方加變異數增加，所以固定時間會低估 · delay grows with mean squared plus variance, so fixed times understate it.
- **Lin et al., OpenRing, 2611.27127**；**Lodigiani et al., 2303.17422**；**Kottinger et al., 2307.11252**（簡單做法是全停 "until the breakdown is fixed"）；**Prorok et al., 2109.12343**（一台故障 "may cascade"）；**Okumura et al., 2005.13187**；**Chen et al., 2306.06455**；**Puljiz et al., 1806.00324**；**Petković et al., RCIM 57 (2019) 182–196**。
- **Skabardonis et al., "Freeway Service Patrol Evaluation", UCB-ITS-PRR-95-5, 1995**：見 Q3；回應時間少 57%（受助的拋錨車），清理時間沒有顯著差別；效益成本比 3.4 · see Q3; response 57% faster for assisted breakdowns, clearance not significantly changed, benefit-cost 3.4.
- **Skabardonis, Petty, Varaiya & Bertini, UCB-ITS-PRR-98-31, 1998**：縮短約 15 分鐘時效益成本比大於 5。擋車道時清理約 18 分，路肩約 10 分。文中說模型裡的容量損失其實會隨階段改變：擋車道、移到路邊、拖走 · benefit-cost above 5 for about 15 min saved; clearing takes about 18 min in lane, 10 on the shoulder; capacity loss changes by stage.
- **Werbińska-Wojciechowska et al., Sensors 2026 26 5284**：2 台、約 740 小時、4 次硬體故障 · two robots, four failures; authors say it is not a statistical figure.
- **Siwek & Świetlicka, 2611.37626**：每趟 0.02，平均 12 分恢復，假設值 · 0.02 per mission, mean 12 min, assumed.

### 沒讀到全文 · Not read, abstract or search extract only

- **Lienert, Stigler & Fottner, ECMS 2019 (10.7148/2019-0199)**：最接近我們。四種策略：不理會、暫停、重啟、改道；可用率 99%，MTTR 3 分，4–60 台；暫停最差，改道最好；沒有移開也沒有人力。網站擋自動存取，**投稿前一定要由人讀原文**。Closest to ours: ignore, pause, restart, reroute; pause worst, reroute best; no removal, no staff. The site refuses automated access: someone must read it before submission.
- **Yan, Dunnett & Jackson, RESS 2018 (10.1016/j.ress.2018.06.003)**：3 台；拖走以免互卡，並多加一條通往維修站的路；維修站位置重要；每 20 天保養最好，完成 13,213 趟 · three AGVs, towed, with an extra path to the repair site; site location matters; servicing every 20 days best (13,213 missions).
- **Yan, Dunnett & Jackson, RESS 219 (2021) 108264**：多載貨 AGV，著色派翠網。摘要說 "onsite corrective maintenance" 可維持高性能；重點摘要說定期保養加一台備用車可以取代它。**不清楚** onsite 是在故障地點還是在廠內，不可引用為比較。Multi-load AGVs. Onsite repair keeps performance high; periodic servicing plus a backup AGV can replace it. Unclear whether "onsite" means at the failure spot; do not cite it as a comparison.
- **Jingxiang Wang, "Impact of Failure Probability and Fleet Size on the Performance of Robotic Warehouse Systems", ISCER 2026, 103–109 (10.1109/iscer70245.2026.11681035)**：題目很接近 (iii)，投稿前要讀 · close to (iii), read before submission；24×40 格，A* 偵測故障後重新規劃；台數 × 故障機率。沒看到數字。No numbers seen.
- **Ercolani, Placido, D'Acierno & Montella, "The use of microsimulation models for the planning and management of metro systems", WIT Trans. Built Environment 135, 2014 (10.2495/CR140421)**：見 Q3；**投稿前最需要讀的原文之一** · see Q3; one of the most important to read before submission.
- **Amy Carol Hamlin 2007**：法律前後的清理時間是專家估計和文獻值，不是量測 · clearance times came from expert opinion and literature, not measurement.
- **Ma et al. 2009；Knoop et al. 2009；Pal & Sinha 2002；Lou et al. 2011；Khattak et al. 2012；Hall 2002；Daneshgar 2017** — 道路 road, see Q3.

## 4. 更正 · Corrections（docs/references/ 與 REPORT.md）

| 檔案 File | 現在 Now | 應改為 Should be |
|---|---|---|
| W09-W17.md l.82 LSMART | 「也比較故障後怎麼恢復」"also compares recovery from failures" | 比較**規劃失敗**後的恢復，沒有機器人故障 · compares recovery when the **planner** fails; no robot breakdowns |
| W09-W17.md l.85 Müller | "nothing on failed robots was seen" | §3.1 (pp. 69–71) 談故障、可用率和修理時間 · covers disruptions, availability and repair time |
| W09-W17.md l.78 Dead Zones | 「考慮安全距離」"includes safe distances" | 那是車與車的距離，不是人；一個永久區域，沒有修理；密度約 1% · gaps between robots, not people; one permanent zone, no repair, about 1% density |
| W09-W17.md l.81 WareRover | 「開源模擬器」"Open simulator" | 論文只說網上有專案頁和影片，沒說開源；補上人的安全走廊 · open source is not stated; add the corridor for people |
| W09-W17.md Franke 2026 | "does not show whether failures are included" | 論文沒有模擬故障 · no failures are modelled |
| gaps-maintenance.md l.33 | "preventing deadlock beats releasing it"; "Availability affects output more than repair time does" | **避免**最好，單向**預防最差**；修理時間的影響看策略；「可用率影響較大」在博士論文裡沒找到（ASIM 原文沒讀）· **avoidance** best, **prevention** worst; effect of repair time depends on the strategy; the availability claim was not found in the dissertation (ASIM original not read) |
| gaps-maintenance.md l.36；gaps-planning.md l.50 (2508.03777) | "Could be compared with our N2 and N3"; "authors not verified" | 不能比：沒有繞路，每次只停一步。作者：Fioravantes, Knop, Melissinos & Opler · not comparable: no detours, one step per malfunction; authors now verified |
| gaps-maintenance.md l.32 (22725067) | "title and authors not confirmed" | Yan, Dunnett & Jackson, RESS 2018 |
| gaps-maintenance.md l.24 | "Author and year not seen" | Daneshgar, 2017 |
| gaps-maintenance.md l.39 Im & Jang | "Keeps vehicles in poor health away from busy sections; 50 overhead vehicles" | 只是計畫，沒有結果 · a plan only, no results |
| gaps-planning.md l.47 Müller | 「約 7–8 台以上才明顯」"only from about 7–8 vehicles" | 博士論文沒證實，請刪除或標示未核對 · not confirmed in the dissertation; delete or mark unverified |
| gaps-planning.md l.49 Okumura | – | 補充：只有鄰格能偵測；沒有產量數字 · add: detection only from neighbouring cells, no throughput |
| gaps-maintenance.md l.25 | 搜尋摘要 "search summary"；「另一來源說」"Another source reports" | 效益成本比大於 5 就在這份報告裡，已在原文確認 · the ratio above 5 is in this very report, now confirmed in its text |
| REPORT.md l.77；gaps-planning.md l.140 Ebben | "AGV fleets have long towed failed vehicles" | 「2001 年已有模擬研究提出用救援車拖走故障車」· "A 2001 simulation study of a planned underground system already proposed towing failed vehicles" |
