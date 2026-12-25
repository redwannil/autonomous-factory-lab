# 假設與公開數字對照 · Our assumptions against published numbers

> **更正（2026-12-25）：** 之後讀了許多論文的全文或部分全文，下文有些句子因此不正確。以各檔的「更正」表為準：[規劃](fulltext-planning.md)、[故障](fulltext-failures.md)、[可靠度](fulltext-reliability.md)、[更新](fulltext-updates.md)。**Correction:** many papers have since been read in full or in part, and some sentences below turned out wrong. The tables of corrections in those four files take precedence.

**怎麼做的。** 2026-12-25 用中、英、日、德文做了 44 次公開網路搜尋，把找到的數字和我們的假設放在一起。數字只供對照，沒有拿來調整任何結果。

**限制。**
- **沒有打開任何原文。** 試開 3 個最重要的網站（AutoStore、ITRS、PMC），都連不到。所有數字都只來自搜尋摘要，引用前請核對原文。
- **幾乎沒有公開的實測資料。** 沒找到大型倉儲車隊的實測故障率、維修時間或人力比。多數數字是廠商規格、路線圖目標，或別人模擬用的假設。
- **「故障」的定義各不相同。** 有的只算硬體壞掉，有的只算整個系統停下。我們的「故障」是任何需要人來處理 10 分鐘的停止，所以不能直接相除。
- 「查無」只代表這幾次搜尋沒找到，不代表沒有。

**How it was made.** 44 public web searches on 2026-12-25, in Chinese, English, Japanese and German, set beside our assumptions. The numbers are for comparison only. No result was tuned to them.

**Limits.**
- **No source was opened.** The three most important sites tried (AutoStore, ITRS, PMC) could not be reached. Every number comes from a search summary. Check the original before citing it.
- **There is almost no public measured data.** No measured failure rate, repair time or staffing ratio was found for a large warehouse fleet. Most numbers are vendor specifications, roadmap targets, or assumptions in other people's simulations.
- **"Failure" means different things.** Some sources count only broken hardware, others only stops of the whole system. Ours is any stop that needs a person for 10 minutes, so the numbers cannot simply be divided.
- "Not found" means not found in these searches, not that nothing exists.

**數字的種類 · Kinds of number**：【實測 measured】【廠商 vendor claim or data sheet】【目標 target】【模擬假設 simulation input】【手算 our arithmetic】

**判斷的方向 · Direction of the verdict**：「偏樂觀」是真實情況可能比我們的假設更差；「偏悲觀」是可能更好。"Optimistic" means reality is likely worse than we assume; "pessimistic" means likely better.

「讀到」一欄全部是「只有搜尋摘要」，表中寫「摘要」。Everything in the "Read" column is "search summary only", written "summary".

## 對照表 · The table

| 假設 Assumption | 我們的值 Ours | 公開數字 Published | 條件 Conditions | 判斷 Verdict | 來源 Source | 讀到 Read |
|---|---|---|---|---|---|---|
| **故障率：倉儲系統** Failure rate: storage system | 每次任務 0.1%；一分鐘一次時，約 16.7 工作小時一次 · 0.1% per job; at one job a minute, one per 16.7 working hours | 超過 3,000 小時；系統可用率 99.7% · over 3,000 hours; 99.7% uptime | 【廠商】全部機器人的運轉時數 ÷ **系統**故障次數；自動排除的錯誤可能沒算 · total robot running hours ÷ **system** failures; errors cleared automatically may not count | **偏悲觀 pessimistic** | [AutoStore](https://www.autostoresystem.com/benefits/reliable), [FAQ](https://www.autostoresystem.com/faq/general) | 摘要 summary |
| 故障率：晶圓廠搬運 Failure rate: chip-factory transport | 約 1,000 次任務一次 · one per about 1,000 jobs | 每 15,000–55,000 次（2007 年版）、25,000–65,000 次（2015 年版）搬運一次 · one per 15,000–55,000 moves (2007), 25,000–65,000 (2015) | 【目標】不是實測；只算供應商造成的非計畫故障；有軌道的系統 · not measured; only unscheduled failures caused by the supplier; systems on rails | **偏悲觀 pessimistic** | [ITRS 2007](https://www.semiconductors.org/wp-content/uploads/2018/08/2007Factory.pdf), [ITRS 2015](https://www.semiconductors.org/wp-content/uploads/2018/06/7_2015-ITRS-2.0-Factory-Integration.pdf) | 摘要 summary |
| 故障率：AMR 實驗 Failure rate: AMR test | 同上 same | 約 740 運轉小時、4 次硬體故障，約 185 小時一次 · about 740 hours, 4 hardware failures, one per about 185 hours | 【實測】2 台，類倉庫的實驗場地，樣本很小 · 2 robots, warehouse-like test area, very small sample | **偏悲觀 pessimistic** | [Digital twin paper, PMC13517933](https://pmc.ncbi.nlm.nih.gov/articles/PMC13517933/) | 摘要 summary |
| 故障率：長期自主巡檢 Failure rate: long autonomous inspection | 同上 same | 人工介入平均間隔 78 小時 · 78 hours between interventions | 【實測】不算輕微介入；49 天測試場地（場地歸屬未確認）；介入常集中發生 · minor ones left out; 49 days at a test site (which site is not confirmed); interventions came in clusters | **偏悲觀 pessimistic** | [AutoInspect, 2024](https://arxiv.org/abs/2404.12785) | 摘要 summary |
| 故障率：野外機器人 Failure rate: field robots | 同上 same | 6–20 小時一次 · one per 6–20 hours | 【實測】2005 年前的搜救與軍用機器人，環境差很多 · search-and-rescue and military robots before 2005, a much harsher setting | 合理 plausible，但不是工廠 but not a factory | [Carlson & Murphy](https://www.bohrium.com/paper-details/how-ugvs-physically-fail-in-the-field/812275122579701761-2461) | 摘要 summary |
| 故障率：AGV 研究的假設 Failure rate used in AGV research | 同上 same | 每台每年 12 次 · 12 per vehicle per year | 【模擬假設】由各子系統的故障率加總 · summed from subsystem rates | **偏悲觀 pessimistic** | [Yan, Dunnett & Jackson](https://nottingham-repository.worktribe.com/OutputFile/22725067) | 摘要 summary |
| **維修 10 分鐘** Repair, 10 min | 固定 10 分鐘 · fixed 10 min | 約 8 分鐘（500 秒）、27 分鐘（1,620 秒）、30–45 分鐘；另一篇測 5、30、120 分鐘 · about 8 min (500 s), 27 min (1,620 s), 30–45 min; another sweeps 5, 30 and 120 min | 【模擬假設】港口 AGV 與港口設備；30–45 分鐘據稱來自設備商資料庫，機種不明 · port AGVs and port equipment; 30–45 min is said to come from a maker's database, equipment type unclear | 重開機：合理 plausible for a reset；硬體維修：**偏樂觀 optimistic** for hardware | [Port AGV design](https://www.researchgate.net/publication/4297055_Design_of_an_automated_transportation_system_in_a_seaport_container_terminal_for_the_reliability_of_operating_robots), [Port study](https://www.researchsquare.com/article/rs-8806875/latest.pdf), [Deadlock study](https://arxiv.org/abs/2511.07071) | 摘要 summary |
| 人員 2 分鐘到場 Person arrives in 2 min | 2 分鐘 · 2 min | 沒有數字 none | — | **查無 not found** | — | — |
| 1 分鐘移開故障車 Moving a failed robot in 1 min | 一定成功 · always works | 沒有時間數字。專利描述：先用長桿按重置，不行再拖或推 · no time given. A patent describes a reset with a long rod, then towing or pushing | 半導體天車，不是地面機器人 · overhead vehicles in chip factories, not floor robots | **查無 not found** | [US 12441374](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12441374) | 摘要 summary |
| 30 秒發現故障 Noticing a failure in 30 s | 30 秒 · 30 s | 沒有數字 none | — | **查無 not found** | — | — |
| **每次充電工作 8 小時** Work per battery, 8 h | 滿電 8 小時；20% 以上可用 6.4 小時 · 8 h full; 6.4 h above 20% | MiR600：8 小時 20 分；OTTO 1500：10 小時（90% 到 10%）；MiR250：10 小時以上或 13 小時 · MiR600: 8 h 20 min; OTTO 1500: 10 h (90% to 10%); MiR250: over 10 h, or 13 h | 【廠商】MiR 為滿載；MiR250 新舊版不同 · MiR at full load; the MiR250 sheets differ by year | 合理 plausible，略短 a little short | [MiR600](https://www.hartfiel.com/wp-content/uploads/2024/04/MiR600-Specs.pdf), [OTTO 1500](https://res.cloudinary.com/wernerelectric/image/upload/f_pdf,q_auto:good/Yaskawa/OTTO-1500-SPEC.pdf), [MiR250](https://howtorobot.com/sites/default/files/2021-02/MiR250%20_%20Mobile%20Industrial%20Robots.pdf) | 摘要 summary |
| **充電 2 小時** Charging, 2 h | 0→100% 120 分鐘；充 1 分鐘工作 4 分鐘 · 120 min for 0→100%; 1 min of charge gives 4 min of work | 10→90%：OTTO 60 分鐘；MiR600 45 或 70 分鐘；MiR250 約 70 分鐘。充 1 分鐘約工作 10 分鐘 · 10→90%: OTTO 60 min, MiR600 45 or 70 min, MiR250 about 70 min. About 10 min of work per minute | 【廠商】快充；比例為 MiR250 公布值，也與 OTTO 相符【手算】· fast charging; the ratio is MiR250's own and also fits OTTO (our arithmetic) | **偏悲觀 pessimistic** | 同上 as above | 摘要 summary |
| 充電 2 小時（較慢的系統）Charging, slower system | 同上 same | 每天約工作 20 小時、至少充 4 小時，約 5 比 1 · about 20 h of work and at least 4 h of charging a day, about 5 to 1 | 【廠商】AutoStore R5 | 合理 plausible | [Kardex FAQ](https://info.kardex.com/ppc/general/faq/as/amer) | 摘要 summary |
| 電池剩 70–100% Battery capacity left | 平均分布 · spread evenly | 至少 3,000 次完整循環才低於 80%；R5 電池壽命 2–4 年（每天超過 16 小時）· at least 3,000 full cycles before falling below 80%; R5 battery life 2–4 years at over 16 h a day | 【廠商】照我們的用法 3,000 次約 3.5 年【手算】。有指南建議 80–85% 就換 · at our use 3,000 cycles take about 3.5 years (our arithmetic). One guide says to plan replacement at 80–85% | 略**偏悲觀** slightly pessimistic | [MiR600](https://www.hartfiel.com/wp-content/uploads/2024/04/MiR600-Specs.pdf), [AutoStore robots FAQ](https://www.autostoresystem.com/faq/robots) | 摘要 summary |
| 每格 2 秒 2 s per cell | 沒有定義一格多長 · cell length not defined | 平均 1.3 m/s | 【模擬假設】倉儲研究常用值；一格 2 秒等於約 2.6 公尺【手算】· common in warehouse studies; 2 s then means a cell of about 2.6 m (our arithmetic) | 合理 plausible，要看格子大小 depends on cell size | [Merschformann et al.](https://arxiv.org/abs/1801.06703), [RMFS study](https://www.sciencedirect.com/science/article/pii/S036083522600567X) | 摘要 summary |
| 裝卸 10 秒 Handling, 10 s | 取、放各 10 秒 · 10 s each | 舉起貨架 1–3 秒；專利例子 10 秒；教科書例題 45 秒 · 1–3 s to lift a shelf; 10 s in a patent example; 45 s in a textbook example | 【模擬假設】都不是實測 · none is measured | 合理 plausible | [RMFS study](https://www.sciencedirect.com/science/article/pii/S036083522600567X), [US 6882910](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6882910), [AGV chapter](https://nitsri.ac.in/department/Mechanical%20Engineering/MEC_405_Unit_1,_AGV_analysis_pdf.pdf) | 摘要 summary |
| 機器人密度 Robots per area | 每 100 格 10–20 台，產量在 20 台左右到頂 · 10–20 per 100 cells, output peaks near 20 | 菜鳥無錫：近 700 台、近 3 萬平方公尺，約每 1,000 平方公尺 23 台 · Cainiao Wuxi: about 700 in nearly 30,000 m², about 23 per 1,000 m² | 【媒體報導】面積含非行走區。一格 2.6 公尺時，等於每 100 格約 16 台【手算】· press report; area includes space robots do not use. With 2.6 m cells, about 16 per 100 cells (our arithmetic) | 合理 plausible | [第一財經 Yicai, 2021](https://www.yicai.com/news/101132241.html) | 摘要 summary |
| 1,000 台配 12 人 12 people for 1,000 robots | 每人約 83 台 · about 83 each | 沒有比例。Amazon 只說新廠的維修職位多約 25% · no ratio. Amazon says only that a new site needs about 25% more maintenance roles | 【廠商】沒有公布該廠台數 · the site's robot count was not disclosed | **查無 not found** | [TechCrunch, 2024](https://techcrunch.com/2024/10/12/amazons-tye-brady-discusses-the-next-generation-robotic-warehouses/) | 摘要 summary |
| 安裝失敗 1% Failed installs, 1% | 1%（嚴苛 5%）· 1% (severe 5%) | 0.5–2% | 【廠商】物聯網裝置，沒說怎麼量 · IoT devices, method not stated | 合理 plausible，證據弱 weak evidence | [WayTronic](https://www.wtsoundic.com/ota-firmware-update-best-practices-for-iot-voice-devices/) | 摘要 summary |
| 退版失敗 1% Failed rollbacks, 1% | 1%（嚴苛 5%）· 1% (severe 5%) | 沒有數字 none | — | **查無 not found** | — | — |
| 更新 10 分鐘 Update, 10 min | 離線 10 分鐘 · 10 min offline | 機械手臂控制器 8–12 或 15–20 分鐘；MiR 電池韌體 2–5 分鐘 · arm controller 8–12 or 15–20 min; MiR battery firmware 2–5 min | 前者不是移動機器人，且兩個說法不同；後者只是電池韌體 · the first is not a mobile robot and two sources differ; the second is battery firmware only | 合理 plausible，證據弱 weak evidence | [UR guide](https://industrialmonitordirect.com/blogs/knowledgebase/universal-robots-software-update-complete-field-guide), [MiR release note](https://hartfiel.zendesk.com/hc/en-us/articles/27637825763995-MiR-Software-Release-Note-Date-6-19-2024-Version-3-5-2) | 摘要 summary |
| **5% 的時間斷線，每次 60 分鐘** Offline 5% of the time, 60 min each | 每台每天約 1.2 次 · about 1.2 a day per robot | 108 天、80 台 AGV：1,164 次、共約 5,489 秒。平均 4.7 秒一次，每台約 7 天一次，約 0.001% 的時間 · 108 days, 80 AGVs: 1,164 losses, about 5,489 s in all. Mean 4.7 s, one per vehicle about every 7 days, about 0.001% of the time | 【實測】美國一座汽車廠的 Wi-Fi，只算超過 3 秒的。平均為手算。第二次搜尋沒能再確認這些數字；單一工廠 · Wi-Fi in one US car plant, only losses over 3 s. Means are our arithmetic. A second search could not confirm the figures; one site only | **偏悲觀 pessimistic** | [Bang et al., ICTC 2025](https://nsl.cau.ac.kr/papers/ictc/ictc2025-bang-wifi-anomaly.pdf) | 摘要 summary |
| 全廠斷線一次 60 分鐘 Whole-site cut, 60 min | 48 小時內一次 · once in 48 h | 只有零星故事 · anecdotes only | 沒有具名調查 · no named survey | **查無 not found** | — | — |
| 2% 感測器異常 Bad sensors, 2% | 一半誤停、一半漏看 · half stop falsely, half miss things | 沒有數字 none | 只有實驗室和模擬的成功率 · only success rates from labs and simulations | **查無 not found** | — | — |
| **老機器人故障 3 倍** Old robots fail 3 times as often | 最老的 20% · oldest 20% | 故障率隨時間只略增（Weibull k = 1.18）；同篇的主要場地幾乎固定 · rises only slightly with age (Weibull k = 1.18); almost constant at that paper's main site | 【實測】一個機械手臂工作站，18 個月。k = 1.18 時，年齡 10 倍約只多 1.5 倍【手算】· one robot-arm cell, 18 months. With k = 1.18, ten times the age gives only about 1.5 times the rate (our arithmetic) | **偏悲觀 pessimistic**，但不是移動機器人 but not mobile robots | [MDPI Mathematics, 2026](https://www.mdpi.com/2227-7390/14/3/580) | 摘要 summary |
| 12 小時後才出現的錯誤 Bug that appears after 12 h | 之後失敗率 5 倍 · then fails 5 times as often | 沒有「多久後出現」的分布 · no data on how late bugs appear | 只有單一案例和偵測方法 · single cases and methods only | **查無 not found** | — | — |
| 充電樁 5% 的時間故障 Chargers broken 5% of the time | 每次 4 小時 · 4 h each time | 故障比例：加州 Level 2 約 3.8%；灣區約 27%。修復 18–39 天 · share not working: California Level 2 about 3.8%; Bay Area about 27%. Repairs took 18–39 days | 【實測】公共電動車充電樁，不是工廠；比例是單次抽查 · public car chargers, not a factory; the shares are snapshots | 比例合理 share plausible；修復時間可能**偏樂觀** repair time perhaps optimistic | [CEC 2026](https://www.energy.ca.gov/sites/default/files/2026-11/CEC-600-2026-034.pdf), [Bay Area, Electrek](https://electrek.co/2024/08/05/ev-charger-reported-uptime-vs-actual-uptime/), [KBB](https://www.kbb.com/car-news/study-finds-repair-delays-prolong-ev-charger-outages/) | 摘要 summary |

部分連結是依搜尋結果的標題對應，未開啟確認：維修列的兩篇港口研究、灣區研究、充電樁維修天數，以及手臂控制器的更新時間。Some links were matched to their numbers by title and not opened: the two port studies in the repair row, the Bay Area study, the charger repair days and the arm controller update times.

## 最需要修正的 · Most in need of change

離公開數字最遠的 5 個。建議是「多測一個範圍」，不是改掉原本的值。The five furthest from published numbers. The advice is to test a wider range, not to replace the original value.

### 1. 故障率 0.1% · Failure rate 0.1%

- **差多少 Gap**：我們約 17 小時一次。公開數字從 78 小時到 3,000 小時以上，差 5 到 180 倍。We have one per 17 hours. Published figures run from 78 to over 3,000 hours, 5 to 180 times rarer.
- **改測 Test**：每次任務 0.03%、0.01%、0.002%，也保留 0.1% 代表「小停頓都算」。每一級都搭配較長的維修（見第 2 點）。0.03%, 0.01% and 0.002% per job, keeping 0.1% for "every small stop counts". Pair each with longer repairs (see 2).
- **可能改變的結論 What could change**：
  - **W1「十個人夠嗎」**：0.01%、10 分鐘維修時，1,000 台平均只需約 1 個人，不是 10 個【手算】。At 0.01% and 10-minute repairs, 1,000 robots need about 1 person on average, not 10 (our arithmetic).
  - **W12、W14、W19「先清路」和「故障的代價遠大於停機時間」**：故障少，先移開的好處也會變小。W13 只測到一半的故障率，沒有測到這麼低。With few failures, clearing first gains less. W13 tested only half the rate, not rates this low.
  - **W5、W17「分批檢查能擋住壞版本」**：故障越少，越難看出變差。一批 100 台做 12,000 次任務，失敗率加倍時抓到的機會，會從約 69% 降到約 10%（0.01%）【手算】。壞版本的代價也會變小，所以要重跑才知道結果。Fewer failures make a worse version harder to see. For 100 robots doing 12,000 jobs, the chance of catching a doubled rate falls from about 69% to about 10% at 0.01% (our arithmetic). A bad version also costs less then, so only a rerun can tell.
  - **W7「至少 1,498 次測試」**：故障率低 10 倍，測試量約要多 10 倍。Ten times fewer failures need about ten times more tests.

### 2. 斷線 5%、每次 60 分鐘 · Offline 5% of the time, 60 minutes each

- **差多少 Gap**：唯一找到的工廠實測約 0.001%，平均 4.7 秒。我們的時間比例高出數千倍。The one factory measurement found gives about 0.001% and a mean of 4.7 seconds. Our share of time is thousands of times higher.
- **改測 Test**：(a) 3–10 秒、每台每週一次；(b) 1–5 分鐘、共 0.1% 的時間；(c) 60 分鐘只用在整區或全廠斷線。(a) 3–10 s, once a week per robot; (b) 1–5 min, 0.1% of the time in total; (c) 60 min only for a whole area or site.
- **可能改變的結論 What could change**：
  - **W16「單台斷線少 3.17% 產量」**：手上的工作夠做 15 分鐘，幾秒的斷線幾乎沒有代價，這一項可能降到接近零。Robots hold 15 minutes of work, so losses of seconds cost almost nothing and this item may fall to near zero.
  - **W6 的 R3 設計**：它只在斷線時才和 R2 不同。斷線很少時，兩者幾乎一樣。R3 differs from R2 only when links are lost. With rare losses they are almost the same.
  - **W11「斷線時誤報很多」**：結論的方向應該不變，但次數可能遠低於報告。The direction should hold, but false alarms may be far fewer than reported.

### 3. 充電 2 小時 · Charging, 2 hours

- **差多少 Gap**：快充的 AMR 充 1 分鐘可工作約 10 分鐘，我們只有 4 分鐘。AutoStore R5 約 5 分鐘，和我們接近。Fast-charging AMRs work about 10 minutes per minute of charge; ours work 4. AutoStore's R5 gets about 5, close to ours.
- **改測 Test**：10→90% 充 45、60、90 分鐘，工作 8–10 小時；再加一種「每次只充 10–15 分鐘」。45, 60 and 90 min for 10→90% with 8–10 h of work, plus a pattern of short 10–15 min charges.
- **可能改變的結論 What could change**：
  - **W2「約需 208 座充電樁」**：以 OTTO 1500 的數字，約 98 座【手算】。錯開第一次充電的好處應該還在。With OTTO 1500's figures, about 98 (our arithmetic). Staggering the first charge should still help.
  - **W12 每 4 台配 1 座樁**：可能配得太多。One charger per 4 robots may be too many.
  - **W17「趁充電更新，24 小時內完成」**：這是最需要重看的。充電次數變少、同時在充電的機器人變少，更新會更慢。現在約 96–97% 的班次來得及，只比 95% 的標準高一點。每次只充 10–15 分鐘時，10 分鐘的更新也幾乎排不進去。This matters most. Fewer and shorter charges make the rollout slower, and today 96–97% of runs finish in time, just above the 95% limit. With charges of 10–15 minutes, a 10-minute update barely fits.

### 4. 維修固定 10 分鐘 · Repair always takes 10 minutes

- **差多少 Gap**：別人的研究用 8 到 45 分鐘，有的測到 120 分鐘。沒找到倉儲機器人的實測。Other studies use 8 to 45 minutes, one up to 120. No measurement for warehouse robots was found.
- **改測 Test**：兩種混合：多數 2–5 分鐘的重置，少數 30–120 分鐘的硬體維修，再加上長短不一的時間。A mix: mostly 2–5 minute resets and a few 30–120 minute hardware repairs, with varying lengths.
- **可能改變的結論 What could change**：
  - **W1、W16 的人力**：平均相同時，長短不一也會讓等候變長，W16「問題互相放大」的人數門檻會移動。With the same mean, varied lengths still make queues longer, and the crew size at which W16's problems grow together would shift.
  - **W12「1 人先移開勝過 2 人原地」**：維修越久，先移開應該越有利；只需重置時，移開可能不值得。W13 只測了 5 和 20 分鐘。Longer repairs should favour clearing first; when a reset is enough, moving the robot may not pay. W13 tested only 5 and 20 minutes.

### 5. 老機器人故障 3 倍 · Old robots fail 3 times as often

- **差多少 Gap**：唯一找到的資料顯示只略增，約 1 到 1.5 倍，而且是機械手臂。The only data found shows a slight rise, about 1 to 1.5 times, and for robot arms.
- **改測 Test**：1.0、1.2、1.5、2 倍，保留 3 倍作為嚴苛情境。1.0, 1.2, 1.5 and 2 times, keeping 3 as the severe case.
- **可能改變的結論 What could change**：
  - **W16「老機器人在全部之中少 6.25%」**：這是排名第二的問題，可能大幅下降；12 人也可能就夠。It ranks second among the problems and may fall sharply; 12 people may then be enough.
  - **W17「好版本被退掉，是因為比較標準過時」**：這個結果來自機隊實際 0.14%、帳面 0.10%。若老機器人只多 1.2 倍，實際約 0.104%，差距幾乎消失【手算】。This comes from a real rate of 0.14% against a nominal 0.10%. At 1.2 times, the real rate is about 0.104% and the gap nearly disappears (our arithmetic).

**看起來站得住的 · What looks sound**：電池工作時間、裝卸時間、車速、機器人密度和安裝失敗率，都落在公開數字的範圍內。但除了密度來自媒體報導，其餘都是廠商或模擬的數字。Battery run time, handling time, speed, robot density and failed installs all lie within published ranges. Density comes from a press report; the rest are vendor or simulation figures.

## 完全查不到的 · Nothing found

- 大型倉儲車隊的**實測**故障率和維修時間，包括 Amazon、Ocado、Geek+、海柔（Hai Robotics）、快倉（Quicktron）· **Measured** failure rates and repair times for large warehouse fleets, including Amazon, Ocado, Geek+, Hai Robotics and Quicktron
- 半導體天車的實測故障間隔或維修時間；只有定義和目標 · Measured failure intervals or repair times for overhead vehicles in chip factories; only definitions and targets
- 一個人能照顧幾台機器人 · How many robots one person can look after
- 人員多久到場、多久能把故障車移開、多久才發現故障 · How long a person takes to arrive, to move a failed robot, or to notice a failure
- 機器人自動排除故障的比例和時間（我們用 90%、2 分鐘）；AutoStore 只有文字說明 · The share of failures robots clear by themselves and how long it takes (we use 90% and 2 minutes); AutoStore only describes the feature
- 退版失敗率、移動機器人的更新時間、更新後多久才出現錯誤 · Failed rollback rates, update times for mobile robots, how long after an update bugs appear
- 感測器異常的比例 · The share of robots with bad sensors
- 倉庫全廠斷網多常發生、多久 · How often and how long a whole warehouse loses its network
- AGV 電池在現場的實測老化、工廠充電樁的故障率 · Measured battery ageing of AGVs in use, and failure rates of factory chargers
- 同一任務派給兩台的比例、等零件的比例和時間：這次沒有專門搜尋 · Jobs given to two robots, and how often repairs wait for parts: not searched specifically this time
