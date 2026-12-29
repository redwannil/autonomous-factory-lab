# 路徑規劃文獻精讀 A · Path-planning papers read in full, A

日期 Date：2026-12-25。「全文」＝正文讀完；「部分」＝註明讀到哪裡；「未讀」＝沒拿到或沒讀。頁碼是所讀版本的頁碼。
"Full" = the whole main text was read; "partly" says how far; "not read" = not obtained or not opened. Page numbers are those of the version read.
標「讀圖」的數字是從圖上目測，不是論文寫出的數字。標「我們的計算」的是用論文數字算出來的。
"Read off a figure" marks values estimated by eye, not printed in the paper. "Our arithmetic" marks values computed from printed ones.

---

## 1. 重跑前必須改 · Must change before running again

依對結論的影響排序。Ranked by effect on conclusions.

| # | 模型的選擇 Modelling choice | 文獻的做法 What the literature does | 我們 Ours | 影響哪些結論 Consequence | 怎麼改 What to change exactly |
|---|---|---|---|---|---|
| 1 | **能不能緊跟前車 Following** | 規劃論文的標準是「可以緊跟，不可互換」（Stern 2019 p.2、p.6；RHCR p.3；PIBT；Morag p.48）。禁止緊跟是**執行**的安全規則：預約系統、ADG、有延誤的規劃（Varambally p.192–193；SMART p.4；Ma 2017 延誤版 p.3）。Planning papers allow following and forbid swapping. Forbidding it is an **execution** safety rule: reservation systems, ADG, planning with delays | W9–W19 禁止，但每 10 步讓整圈一起前進一格，兩者矛盾。W9–W19 forbid it, yet every 10 ticks a closed ring advances all at once, which contradicts the rule | W9「每 100 格 15 台後崩潰」、REPORT 結論 5、W19 的高峰。我們的試跑：只改這一條，單行道高峰由 60 台移到 100 台，產量約 +60%（見第 2 節）。W9's "15 per 100 cells, then collapse", REPORT conclusion 5, W19's peaks. In our trial this one change moves the one-way peak from 60 to 100 robots and lifts it by about 60% | 每個結論都用兩種規則各跑一次，並命名：「預約系統（不可緊跟）」和「標準 MAPF（可緊跟）」。不可緊跟時，整圈前進要改成有代價的人工或系統解鎖，或明說是例外。Run every claim under both rules and name them "reservation system (no following)" and "standard MAPF (following)". Without following, make ring release a costed intervention or state it as an exception |
| 2 | **在哪裡取放貨 Where robots stop** | 停靠點不擋主路：端點（Ma 2017 p.2）、貨架旁端點與邊緣工作站（Zhang 2023）、工作站排隊區（RAWSim-O）、死路（Fujitani 2022）。Stops lie off the main road: endpoints, cells beside shelves with stations at the edge, queuing zones, dead ends | 每一格都可能是取放點，停 5 步在主路上，90% 的格子又是路口。Any cell can be a stop; robots stand 5 ticks in the main road, and 90% of cells are crossings | 高峰位置、故障代價、先移開的好處，都可能被放大。試跑：可緊跟時，改用側邊停靠把單行道高峰由 100 移到 200 台。Peak, cost of a failure and gain from moving first may all be inflated. Trial: with following, side bays move the one-way peak from 100 to 200 robots | 主場地改為：貨架區塊、停靠點在路邊或短支線、邊緣工作站有排隊區。原場地留作「最壞情況」。停留時間試 0、2、5、8 步。Main floor: storage blocks, stops beside the road or on short spurs, edge stations with a queue zone. Keep the present floor as a worst case. Try stops of 0, 2, 5 and 8 ticks |
| 3 | **目的地被故障車佔住 Goal held by a failed robot** | 停用的機器人以原地為目標、優先權最低，可被推開（Jiang 2024 §4.2）；永久故障要移除或修復（Lodigiani 2023）。Disabled agents take their own cell as goal and lowest priority; a permanent failure must be removed or repaired | 去那裡的機器人優先權一直升高、不讓路，等於第二台故障車。A robot heading there gains priority for ever and never yields: a second obstacle | 直接影響「先移開 vs 原地修」（W14、W19、W20 的 B、C、D），偏袒先移開。Bears directly on "move first vs repair on site"; favours moving first | 已知目的地不可達時：換任務；若已載貨，優先權降到最低並以目前格為目標。兩種做法都報告。When the goal is known to be unreachable: take another job; if loaded, lowest priority with the present cell as goal. Report with and without |
| 4 | **台數怎麼選 Fleet sizes** | 每種方法有自己的高峰，常以「各自最高產量」比較（Morag p.51–52）。Each method has its own peak; "maximal throughput" is compared | W20 對所有方法用同樣 60、80、38、51 台。同樣台數對舊規則已過高峰，對 PIBT 還很空。W20 uses the same 60, 80, 38, 51 for all: past the peak for the old rule, light traffic for PIBT | D（故障代價 ≥5 倍）和 A（高峰後下降）混進「離高峰多遠」。D and A get mixed with "how far from the peak" | 保留相同台數，另加各方法自己高峰的 70% 和 100%。Keep the common sizes and add 70% and 100% of each method's own peak |
| 5 | **高峰附近只看平均 Averages near the peak** | 同一設定的各次結果會分成「正常」和「幾乎停擺」兩群，平均會騙人；要跑夠久（Kuckling 2024）。Runs of one setting split into "fine" and "nearly stopped"; the mean hides this and long runs are needed | 多半報平均和差異；W9 在 70 台已看到很大的散布。Mostly means and differences; W9 already saw wide spread at 70 | W9、W19 高峰與台數建議。W9 and W19 peaks and fleet advice | 報告每班分布、停擺班次比例、每半小時產量；高峰附近另跑 3 倍長。Report the distribution over shifts, the share that collapse, output per half hour; near the peak also run 3 times as long |
| 6 | **"windowed" 和文獻有落差 "windowed" departs from the literature** | 到達後繼續規劃到窗尾（Silver p.119–120），或接下一個目標（RHCR）。找不到路時有明確的補救規則（Morag §3.5）。更強的對照是 RHCR＋PBS。Search continues to the end of the window or to the next goal; a stated fail policy exists; RHCR with PBS is the stronger baseline | 到目標加取放時間就停；進場的機器人不在預約表。Stops at the goal plus handling; robots entering at gates are not in the table | 試跑中到 140 台（單行）和 128 台（雙行）它不輸 PIBT，更高密度沒測。若 W20 看到它崩潰，可能只是這些落差造成。In our trial it matched PIBT up to 140 (one-way) and 128 (two-way) robots; higher was not tested. A collapse in W20 might come only from these gaps | 見第 2 節問題 5 的清單；若要說「成熟的規劃方法」，加 RHCR＋PBS。See the list under question 5; add RHCR with PBS before speaking of "established planners" |
| 7 | **沒有公開地圖 No public map** | 公開地圖加公開種子。Public maps and scenarios | 只有自己的兩種場地。Only our two floors | 論文會被問：程式對嗎？結果能搬到別處嗎？Reviewers will ask whether the code is right and whether it generalises | 先在 random-32-32-10 和 warehouse-33-36 重現已發表的 PIBT 曲線，再加自己的場地。First reproduce published PIBT curves on random-32-32-10 and warehouse-33-36 |
| 8 | **沒有轉彎時間 No turning time** | 考慮轉彎通常改變產量：計畫含轉彎時較好（Varambally 表 1–2），執行時間差約三成（Yan 2025）。Planning with turns usually raises real throughput; execution time differs by about 30% | 轉彎免費。Turns are free | 絕對產量偏高；規則之間的排名未知。Absolute output too high; effect on rankings unknown | 先寫為限制，再做一次敏感度檢查（轉 90° 加 1 步）。State as a limit, then one sensitivity run with 1 tick per 90° turn |

### 這些沒問題 · What is fine as it is

- **固定路線＋不可緊跟不是稻草人。** Varambally 等人說這種「預約系統」在業界廣泛使用（p.192），它在他們的分揀場也是先升後降。The old rule is not a straw man: "the single-agent framework is widely used in industry" (Varambally p.192), and it also peaks and falls on their sorting floor.
- 單行道交錯：和 GGO 的 crisscross、RHCR 分揀場的方向設計同類。Alternating one-way lanes match crisscross guidance and RHCR's directed sorting map.
- 中央規劃、任務永遠不缺、成對種子、30 個種子。Central planning, endless jobs, paired seeds, 30 seeds.
- 7,200 步、前 900 步不計：比多數論文（200–5,000 步）長；高峰附近除外。7,200 ticks with 900 of warm-up: longer than most papers (200–5,000 steps), except near the peak.
- PIBT 程式忠於論文（問題 4）。The PIBT code is faithful (question 4).
- W20 把「規則」和「規劃方法」分開比較，這是對的。W20 rightly separates the rule from the planner.
- 「停在路上取放」並非沒人做：Tang 等人的倉庫也停 2、4、8 步，但在貨架通道和工作站車道。Stopping in the lane has a precedent (Tang et al.: 2, 4 or 8 steps), but in storage aisles and station lanes.

### W20 開跑前的設計 · W20: the design it needs before it runs

W20 **沒有在執行，也還不該照現在的設計執行**。W20 **is not running and should not be run as it stands**.

1. **先驗證程式 Validate first**：在一張公開地圖重現已發表的 PIBT 曲線；對不上就先查原因，不調參考值。Reproduce a published PIBT curve on one public map; if it does not match, find out why, never adjust the reference.
2. **走法 Modes（5 種保留，再加 1）**：保留現有五種，再加「fixed、不可緊跟」（真正的 W9 規則）。現在的 "queues, no following" 同時改了兩件事，和 "fixed + following" 無法直接比。Keep the five and add "fixed, no following", the true W9 rule; without it the effect of the rule on fixed routes cannot be read.
3. **場地 Floors**：單行、雙行 ×「停在路上」和「停在路邊」。On the road and beside the road, on both floors.
4. **台數曲線 Size curve**（10 種子 seeds）：單行 one-way 40、60、80、100、120、140、170、200、260、320；雙行 two-way 26、38、51、64、80、100、128、160、200。間隔要夠密才找得到高峰。Close enough to locate a peak.
5. **故障 Failures**（30 種子 seeds）：共同台數（60、80；38、51）＋各方法高峰的 70% 和 100%。Common sizes plus 70% and 100% of each method's own peak.
6. **修 #3 和 "windowed"**，再用種子 1000–1009 重新選窗。Fix #3 and "windowed", then choose the window again on seeds 1000–1009.
7. **改判定 A Change claim A**：現在是「最好的台數勝過最大台數」。改為每種方法各報三選一：「下降」（高峰 1.3 倍台數時明確較低）、「走平」、「測不到高峰」，並附高峰密度。不要合成一個「成立」。Now "best beats the largest tried". Report per method one of three: falls (clearly lower at 1.3 times the peak fleet), levels off, or no peak reached, with peak density. Do not merge into one verdict.
8. **B、C、D 可以保留**，但結論只能說「在這個場地、這兩種規劃方法」。D 要在各自高峰或以下判定。B, C and D can stay, limited to this floor and these two planners; judge D at or below each method's own peak.
9. **多報 Also report**：停擺班次比例、每半小時產量、每步計算時間、沒有路的比例（已有）。Share of collapsed shifts, output per half hour, computing time per tick, share without a path (already there).
10. 規則要在看正式種子前寫死。Fix all rules before looking at the published seeds.

---

## 2. 六個問題 · The six questions

### 問題 1：移動規則 · Movement rule

- 四種主要衝突：同格、互換（edge/swapping）、緊跟、繞圈。Conflicts: vertex, swapping, following, cycle.
- **標準是可以緊跟。Following is standard.** Stern 2019 p.2: "Most work on search-based MAPF algorithms … forbid swapping conflicts, but allow following conflicts". 基準比較也一樣 The benchmark too, p.6: "following and cycle conflicts were allowed".
- 禁止緊跟就等於也禁止繞圈和互換。Forbidding following forbids the rest: "forbidding following conflicts implies cycle conflicts and swapping conflicts are also forbidden" (p.2)。所以我們「不可緊跟，但整圈可以動」在定義上不一致。So "no following, yet rings may turn" is not a consistent rule.
- **誰禁止？Who forbids it?**
  - 有延誤的規劃：後車可能撞上沒走成的前車。With delays a follower "could otherwise enter the vertex of some other agent that unsuccessfully tries to leave" (Ma, Kumar & Koenig 2017, p.3).
  - ADG 執行 execution: "ADG only allows movements into empty space to ensure delay safety" (SMART p.4)。
  - 業界的預約系統 industrial reservation systems: "A cell can be reserved only if its current value in the reservation map is zero" (Varambally p.192)。
  - RMFS 模擬 simulation (Merschformann 2017): "the distance for robots traveling in a convoy is at least one arc"。
  - 1-robust 計畫：同一格前後使用要隔超過 1 步，因此不能緊跟（我們的推論）。1-robust plans need more than 1 step between uses of a cell, so following is out (our inference from Varambally p.193).
- **效果 Effect**：一條車道上，不可緊跟時每步流量最多 ½；可緊跟時可接近車輛密度（我們的計算）。On one lane the flow is at most ½ per tick without following; with it, up to the density of robots (our arithmetic). 我們的試跑 our trial：

試跑：每小時任務數，沒有故障和充電，4,500 步（前 900 不計），種子 1000–1002，只在我們的暫存副本上跑，**不是正式結果**。停在路邊假設停靠位不限，偏樂觀。
Trial: jobs per hour, no failures or charging, 4,500 ticks (900 warm-up), seeds 1000–1002, in a scratch copy, **not a published result**. Side bays are unlimited, which is optimistic.

| 單行道 One-way, 400 格 cells | 40 | 60 | 80 | 100 | 140 | 200 | 260 |
|---|---|---|---|---|---|---|---|
| 路上停，固定路線，不可緊跟（W9）· stop on road, fixed, no following | 2,308 | **3,111** | 2,032 | 1,252 | 897 | 592 | 461 |
| 路上停，固定路線，可緊跟 · + following | 2,434 | 3,469 | 4,371 | **5,026** | 3,954 | 2,520 | 1,970 |
| 路上停，避塞車，可緊跟 · + avoid queues | 2,361 | 3,291 | 4,037 | 4,588 | **5,251** | 5,078 | 3,453 |
| 路上停，PIBT | 2,444 | 3,507 | 4,450 | 5,302 | 6,683 | 7,919 | 8,094 ↑ |
| 路上停，windowed | 2,476 | 3,587 | 4,600 | 5,530 | 7,074 | – | – |
| 路邊停，固定路線，不可緊跟 · side bays, fixed, no following | 2,341 | 3,379 | **3,784** | 1,679 | 1,085 | 778 | 636 |
| 路邊停，固定路線，可緊跟 · side bays + following | 2,426 | 3,607 | 4,761 | 5,890 | 8,027 | **9,708** | 5,177 |
| 路邊停，避塞車，可緊跟 · side bays + avoid queues | 2,423 | 3,600 | 4,733 | 5,834 | 7,789 | **9,211** | 8,447 |
| 路邊停，PIBT · side bays, PIBT | 2,430 | 3,621 | 4,785 | 5,929 | 8,122 | 11,022 | 12,848 ↑ |

| 雙行道 Two-way, 256 格 cells | 26 | 38 | 51 | 64 | 90 | 128 | 160 |
|---|---|---|---|---|---|---|---|
| 路上停，固定路線，不可緊跟 · as W9 | 1,353 | **1,752** | 1,745 | 1,329 | 861 | 680 | 592 |
| 路上停，固定路線，可緊跟 · + following | 1,446 | 2,004 | 2,505 | **2,867** | 2,658 | 1,998 | 1,722 |
| 路上停，避塞車，可緊跟 · + avoid queues | 1,425 | 1,977 | 2,462 | 2,849 | **3,314** | 3,064 | 2,336 |
| 路上停，PIBT | 1,447 | 2,018 | 2,557 | 3,026 | 3,672 | 4,126 | 4,182 ↑ |
| 路上停，windowed | 1,456 | 2,041 | 2,595 | 3,069 | 3,759 | 4,220 | – |
| 路邊停，固定路線，不可緊跟 · side bays, no following | 1,419 | 1,994 | **2,343** | 1,880 | 1,089 | 778 | 726 |
| 路邊停，固定路線，可緊跟 · side bays + following | 1,470 | 2,149 | 2,862 | 3,549 | 4,823 | **5,152** | 4,170 |
| 路邊停，避塞車，可緊跟 · side bays + avoid queues | 1,467 | 2,141 | 2,854 | 3,520 | 4,775 | 6,128 | 6,362 ↑ |
| 路邊停，PIBT · side bays, PIBT | 1,471 | 2,143 | 2,870 | 3,556 | 4,859 | 6,392 | 7,015 ↑ |

粗體＝高峰；↑＝到最大台數還在增加；–＝沒跑。沒有列「路邊停＋windowed」：它仍預約停靠時的主路格子，結果不公平。
Bold = peak; ↑ = still rising at the largest fleet; – = not run. "Side bays + windowed" is left out: it still reserves the road cell during a stop, so the result would be unfair.
讀法 Reading：低密度時各走法差不多；差別幾乎都在高密度。**高峰的位置主要由規則和場地決定，不是「每 100 格 15 台」這種通則。** At low density all modes are close; nearly all differences lie at high density. **The rules and the floor set the peak; "15 per 100 cells" is not a general figure.**

### 問題 2：產量曲線的形狀 · Shape of throughput against robots

三種都有，看方法和地圖。All three shapes occur, depending on planner and map.

| 論文 Paper | 方法 Planner | 地圖（可走格）Map (free cells) | 高峰，每 100 格 Peak per 100 cells | 之後 Beyond it |
|---|---|---|---|---|
| Varambally 2022, Fig. 3a | 預約系統，各走最短路 · reservation system, shortest paths | 分揀場，單行 one-way sorting floor (≈2,570) | 600 台 ≈ 23（讀圖 figure） | 800 台約少三成 about 30% lower（讀圖 figure） |
| 同上 same; RHCR 2021 | RHCR＋PBS，w=10 | 同上 same | 1,000 台 = 38.9%，還在升 still rising | 沒測到高峰 no peak reached |
| Chen 2024, Table 1 | RHCR-PBS | sortation 33×57 (1,564) | 400 = 26 | 600: −41%，1,000: −68%（我們的計算 our arithmetic） |
| Chen 2024, Table 1 | 加流量引導的 PIBT · guided PIBT | 同上 same | 600–800 = 38–51 | 1,000: −11% |
| Zhang 2024 (GGO), Fig. 5 | RHCR，沒有引導 no guidance | warehouse-33-36 (948) | 150 = 16 | "quickly drops after 150 agents" |
| Zhang 2024 (GGO) | PIBT，沒有引導 no guidance | 同上 same | ≈400 = 42（讀圖 figure） | 慢慢下降 gentle fall |
| Morag 2023, Table 2, Fig. 3 | RHCR＋依序規劃 prioritised planning, w=10 | empty-48-48 (2,304) | 425 = 18 | 急降 sharp fall |
| Morag 2023, Table 2 | 同上 same | warehouse-10-20-10-2-1 (5,699) | 375 = 7 | 只試到 400 台，看不出 tried only up to 400 agents, so unclear |
| Jiang 2024, Fig. 7 | WPPL，含轉彎 with turning | Game (43,151) | 2,500 = 6 | 4,000: 約 about −46%（讀圖 figure） |
| Okumura & Nagai 2025, Fig. 4 | PIBT，選空格 vacancy rule | random-32-32-10 (922) | 200 後走平 levels off from 22 | 到 43 仍平 flat to 43 |
| Okumura & Nagai 2025, Fig. 4 | PIBT | warehouse (9,766) | 3,000 = 31（讀圖 figure） | 4,000: −7…−10% |
| Jiang 2025, Fig. 8 | PIBT，沒有引導 no guidance | Warehouse, 8,000–12,000 台 robots | ≈9,000（讀圖 figure） | 12,000 約少三至四成 about 35–40% lower（讀圖 figure）；加靜態引導就一直升 rises throughout with static guidance |

- **結論 In short**：公開的高峰從每 100 格 2–7 台（大地圖、通道窄或計算時間有限）到 40 台以上。我們的 15 和 16–20 在範圍內，但只有和「預約系統」或「沒有引導的 RHCR」比時才相像。Published peaks run from 2–7 per 100 cells (large maps with narrow passages or limited planning time) to over 40. Our 15 and 16–20 lie inside, but resemble only the reservation system or unguided RHCR.
- 急降多見於依序規劃和 RHCR；PIBT 多半走平或緩降。Sharp collapse is typical of prioritised planning and RHCR; PIBT mostly levels off or falls gently.
- 高峰的原因：Chen 2024 p.6: "there is a peak agent density, beyond which adding more agents decreases throughput due to increasingly severe congestion"。
- **Varambally Fig. 3a 是和 W9 最像的已發表結果。必須引用，W9 的形狀不是新發現。** **Varambally Fig. 3a is the closest published twin of W9. It must be cited; the shape of W9's curve is not new.**

### 問題 3：取放時間 · Do robots stand in the aisle?

**名詞陷阱 Trap**：MAPD 論文的 "service time" 是「任務發出到完成」，不是取放時間。In MAPD papers "service time" is release to completion, not handling time.

| 論文 Paper | 停多久 Stop | 停在哪 Where |
|---|---|---|
| Stern, RHCR, PIBT, GGO, Chen, Jiang | 0：到了就換目標 a new goal on arrival | – |
| Ma 2017 (MAPD) p.2 | 0 | 只能停在端點，"where they cannot block other agents" · only at endpoints |
| Fujitani 2022 | 0：立刻裝好 loads at once | 裝卸 "are often performed in dead-ends" · 死路 |
| Varambally 2022 p.197 | 裝卸貨架 2 秒，工作站 5 秒 · 2 s to attach or detach, 5 s at a station | 貨架格、工作站 shelf cells and stations |
| Merschformann 2017 | 貨架 3 秒，工作站 10 秒 · 3 s and 10 s | 貨架格、工作站排隊區 shelf cells, station queue zone |
| Zhao 2024 | "the loading time is negligible" | 投遞口在通道旁，裝貨站在邊緣 outlets beside aisles, stations at the edge |
| Tang 2026 | 2、4、8 步 steps | **通道裡 in the aisle**: "a servicing robot blocks everyone behind it" |

- 停 5 步的長度不算特別；**停在主路的任意一格才特別**。讀過的論文中沒有一篇這樣做。Five ticks is not unusual; **stopping at any cell of the main road is**. No paper read here does that.
- 依 Ma 2017 定義 1，我們的場地**一定不是 well-formed**：每一格都是取放點，所以任兩點之間都得經過其他取放點。By Ma's Definition 1 our floors are **certainly not well-formed**: every cell is an endpoint, so any longer path crosses others.
- **較標準的場地 A more standard floor**：雙向主幹道＋一格寬的單行儲位通道；貨架區塊（例如 2×4 或 2×5）；停靠點在貨架側；工作站在邊緣，各有 3–5 格排隊區。尺寸是我們的建議。Main roads, one-way storage aisles, shelf blocks, stops on the shelf side, stations at the edge with 3–5 queue cells each. The sizes are our suggestion.

### 問題 4：PIBT

**保證的條件 The guarantee**：Theorem 1（p.11）：任兩個相鄰格都在一個簡單環上時，每台在 diam(G)·|A| 步內到達目標。If every pair of adjacent cells lies on a simple cycle, each agent reaches its goal within diam(G)·|A| steps.
- **適用單行道 It covers one-way roads.** p.3: "PIBT works with both directed and undirected graphs"; p.12: "a directed ring satisfies the condition even though it is not biconnected"。
- 我們檢查了兩個場地的每一段路：都在簡單環上（長 4–8、4–10），也沒有對開的路。**條件成立**；只有一個出口的格子也沒問題。We checked every arc of both floors: all lie on simple cycles and none is opposed. **The condition holds**, single-exit cells included.
- 保證不包含：站著取放的、故障的機器人；「所有機器人同時在目標上」；效率。Not covered: robots that stand or have failed; all agents at goals at once; efficiency.
- 弱點 Weaknesses：只看一步；會來回走（winPIBT）；有死路時可能鎖死（Fujitani）；"even a low failure rate in a single instance of MAPF can accumulate over time"（Zang 2025, App. B.4）。Looks one step ahead, oscillates, may deadlock with dead ends.
- 平手時怎麼選很重要：Okumura & Nagai 在一個例子中比隨機選多 40% 以上。Tie-breaking matters: over 40% above random ties in one case.

**逐行比較 `factory/planners.py` pibt() 和 Algorithm 1（p.9）· Line by line**

| 項目 Item | 論文 Paper | 我們 Ours | 判斷 Verdict |
|---|---|---|---|
| 優先權 Priority | 沒到目標就 +1，到了歸零 · +1 until the goal, then reset | 目前這趟走了多久 · ticks since this trip began | 相同 same |
| 優先權平手 Equal priority | 每台固定的小數 fixed ε | 編號 robot number | 相同 same |
| 選格順序 Order of cells | 距離，再看有沒有人 · distance, then occupied or not | 相同 same | 相同 same |
| 最後平手 Last tie | 隨機 random；"we consider that the randomness contributes to solving extremely dense situations" (App. B) | 格子編號最小 lowest cell number | **不同 differs**：可能造成固定偏向 may cause a fixed bias |
| 繼承、回溯、原地 Inherit, backtrack, stay | 有 yes | 有 yes | 相同 same |
| 互換檢查 Swap check | 有 yes | 沒有 none | 不需要：沒有對開的路 not needed, no opposed arcs |
| 繞圈 Rotations | 允許 allowed | 允許 allowed | 相同 same |
| 站著的機器人 Standing robots | 都要參與 all take part | 固定障礙 fixed obstacles | **不同 differs**：保證失效 guarantee lost |
| 載貨優先 Loaded first（Algorithm 3, MAPD） | 有任務者優先 agents with tasks first | 沒有 none | **不同 differs** |
| 目標不可達 Unreachable goal | 不會發生 cannot happen | 優先權一直升 priority keeps rising | **不同 differs**：第 1 節 #3 section 1 #3 |
| 進場機器人 Robots entering | 沒有 none | PIBT 之後由 resolve() 決定 · settled afterwards by resolve() | **不同 differs**：可推翻 PIBT 的決定 can overrule PIBT |

我們的檢查 Our check：兩場地、4 種密度（20–100%）、各 150 個隨機狀態、全部參與時，最高優先者每次都走到最想去的格子，沒有兩台同格，resolve() 沒改過計畫。On both floors at four densities (20–100%), 150 random states each, with all robots taking part, the highest priority robot always got its best cell, no two shared a cell, and resolve() changed nothing.
**結論 Verdict：忠實 faithful**；寫「PIBT，站著的機器人視為障礙，平手取最小編號」。Describe it as "PIBT with standing robots as obstacles and lowest-number ties".

### 問題 5：窗口規劃 · Windowed planning and RHCR

**設定 Settings**
- Silver 2005（原始論文，全文 original, full）：窗試過 8、16、32；"An intermediate choice (16 in these environments) appears to give the most robust overall performance"（p.122）。走到一半重算 recompute half-way（p.119）。窗要等於最長的預期瓶頸 "the duration of the longest predicted bottleneck"。**我們的 16 步、8 步重算有原始依據。Our 16 with replanning every 8 has a primary source.**
- RHCR：每 5 步重算；倉儲地圖 w=20（≤140 台），分揀地圖 w=5、10、20、∞；1,000 台只用 w=5、10。Replans every 5 steps; w=20 on the fulfilment map (≤140 agents); on the sorting map 1,000 agents only with w=5 and 10.
- 其他 Others：Morag 窗 10、每 3 步；GGO w=10、h=5；Veerapaneni 2025："W = 5 is common"。
- 順序 Order：輪流當最高優先（Silver p.119）；隨機重排直到成功（RHCR）；找不到路就跳過、其他人繼續，最後選最好的一次（Morag 的 Persist）。Rotate the top priority; random restarts until solved; or skip the failed agent and go on ("Persist").
- 目標在窗內 Goal inside the window：RHCR 一直加目標，直到走得滿 h 步；Silver 搜尋到窗尾。RHCR adds goals until the path lasts h steps; Silver searches to the end of the window.
- 鎖死 Deadlock："using too small a value for the time horizon may generate deadlocks"（RHCR p.5）；"all existing windowed approaches can become stuck in deadlock or livelock"（Veerapaneni 2025）。RHCR 的補救：加大 w。RHCR's remedy: enlarge w.

**比較 `Windowed` 和 WHCA*（commit da16374 的版本）· Against WHCA***

| 項目 Item | 論文 Papers | 我們 Ours | 判斷 Verdict |
|---|---|---|---|
| 時空 A*、真實距離、預約表 Space-time A*, true distance, table | 有 yes | 有 yes | 相同 same |
| 窗與重算 Window, replanning | 16，走到一半 half-way | 16，每 8 步全部一起 all together every 8 | 相同 same；Silver 建議錯開以省時 Silver staggers to save time |
| 順序 Order | 輪流 rotate（Silver）；隨機 random（RHCR） | 等最久者先；失敗者移到最前，最多 5 次 · longest wait first; failed ones to the front, up to 5 orders | 合理 reasonable；次數少，RHCR 重試到成功或逾時 few tries |
| 都失敗時 When all orders fail | Morag：保留失敗最少的計畫，再讓找不到路的**原地停並重查別人的計畫**（IStay）· then conflicting agents stay and others' plans are rechecked | 保留失敗最少的，但沒路的機器人**不預約自己的格子** · keeps the best, but a robot without a path **reserves nothing** | **不同 differs**：別人會計畫穿過它，由 resolve() 當步擋下。接近 Persist＋IStay，但別人不會提早繞開 others plan through it and are stopped only on the spot |
| 到達後 After the goal | 搜尋到窗尾，或接下個目標 to the window's end or the next goal | 到目標＋取放就停 stops after handling | **不同 differs** |
| 單台重算 Single replans | RHCR 稱為 Method (3)，會較差 a weaker method | 兩次全體重算之間使用 used between full replans | 可接受，要寫明 acceptable, state it |
| 進場機器人 Robots entering | – | 不在預約表 not in the table | **要修 fix** |
| 故障與取放中 Failed or handling | – | 當作障礙到預計結束 obstacles until the expected end | 合理 reasonable |

- 找不到路很少見：短測中佔計畫的 0.2–2%。所以「不預約」影響可能不大，但很容易修。Having no path is rare: 0.2–2% of plans in short tests, so the gap may matter little, but it is easy to close.
- **最少要修 Fix at least**：(a) 沒路的機器人預約自己的格子到下次重算，並重新規劃與它衝突的；(b) 搜尋到窗尾，取貨後接著規劃到卸貨；(c) 進場機器人納入；(d) 前 5 次失敗後再試隨機順序。(a) reserve the cell of a robot without a path and replan those it blocks; (b) plan to the window's end and on to the drop-off; (c) include entering robots; (d) add random orders.
- **結論 Verdict**：是「簡化的 WHCA*」，名稱 "windowed" 正確，不可叫 RHCR，也不能代表最好的窗口規劃。A simplified WHCA*. "windowed" is the right name; it is not RHCR and does not stand for the best windowed planning.

### 問題 6：怎樣才算公平比較 · What a fair comparison needs

| 項目 Item | 文獻常見 Common practice | 建議我們 For us |
|---|---|---|
| 對照 Baselines | PIBT；RHCR＋PBS（或依序規劃）；流量引導；MAPD 用 token passing；大規模用 WPPL | PIBT＋RHCR(PBS)＋一種引導（單向路已算靜態引導）＋預約系統 reservation system |
| 地圖 Maps | Stern 基準庫：random、room、game、warehouse；warehouse-33-36；sortation 33×57 | 自己的 2 種＋至少 2 張公開地圖 our 2 plus at least 2 public maps |
| 指標 Metrics | 每步完成目標數、計算時間、成功率；另有「超過一半在等」＝塞車（Zhang 2023、GGO）· goals per step, runtime, success rate; congestion = more than half waiting | 加上塞車定義、停擺比例 add this definition and the share of collapsed runs |
| 長度 Length | 200（Morag）、1,000（GGO、Okumura）、5,000（RHCR、Zhang 2023）步 steps | 7,200 足夠 enough；高峰附近加長 longer near the peak |
| 暖機 Warm-up | 多半沒寫；OpenRing 前五分之一，Zhao 30 分鐘 · mostly unstated; OpenRing the first fifth, Zhao 30 min | 900 步可，附產量隨時間的圖 fine; show output over time |
| 重複 Repeats | 3（Varambally）、8（Jiang 2025）、24–25、50、100；Kuckling 96 | 30 可 fine；高峰附近 100 near the peak |
| 誤差 Uncertainty | 標準誤或 95% 區間 standard error or 95% interval | 成對 95% 區間，較好 paired 95% interval, better |

---

## 3. 論文卡片 · One card per paper

### 指定的 15 篇 · The 15 assigned papers（全部全文 all full）

1. **Stern, Sturtevant, Felner, Koenig, Ma, Walker, Li, Atzmon, Cohen, Kumar, Boyarski, Barták. "Multi-Agent Pathfinding: Definitions, Variants, and Benchmarks." SoCS 2019.** arXiv 1906.08291。全文 full。
   定義衝突並提供基準地圖，每張 25 組情境。Defines conflicts and benchmark maps, 25 scenarios each. → 我們：寫清楚規則；引用它。For us: state the rule and cite it.
2. **Okumura, Machida, Défago, Tamura. "Priority Inheritance with Backtracking for Iterative Multi-agent Path Finding." IJCAI 2019；Artificial Intelligence 310, 2022.** arXiv 1901.11282v5。全文 full。
   MAPD 測試：21×35 格、500 個任務、10–50 台、100 組，和 token passing 比。MAPD test on 21×35 cells, 500 tasks, 10–50 agents, 100 instances. → 保證涵蓋單行道。The guarantee covers one-way roads.
3. **Okumura, Nagai. "Lightweight and Effective Preference Construction in PIBT for Large-Scale Multi-Agent Pathfinding." arXiv 2025.** 2505.12623。全文 full。會議名稱沒在文中核實 venue not verified in the text。
   "≥ 40% throughput improvement over vanilla PIBT"（400 台、random-32-32-10）。比「先選空格」（我們的規則）約多 27%（讀圖 figure）。→ 我們的 PIBT 是下限。Ours is a lower bound.
4. **Li, Tinka, Kiesel, Durham, Kumar, Koenig. "Lifelong Multi-Agent Path Finding in Large-Scale Warehouses." AAAI 2021.** 2005.07371。全文 full。
   倉儲 33×46：60/100/140 台得 2.33/3.56/4.55（每步）。分揀 37×77、單行：400→12.41、1,000→28.77（w=10、PBS），幾乎直線上升。5,000 步。Throughput per step; nearly linear on the one-way sorting map. → 有方向的路加好的規劃，到 38.9% 還沒有高峰。Directed roads with a good planner show no peak up to 38.9%.
5. **Ma, Li, Kumar, Koenig. "Lifelong Multi-Agent Path Finding for Online Pickup and Delivery Tasks." AAMAS 2017.** 1705.10868。全文 full。
   21×35、500 個任務、10–50 台；81×81、1,000 個任務、100–500 台。取放時間 0。Zero handling time. → 我們的場地不是 well-formed。Our floors are not well-formed.
6. **Fejziaj, Hassona, Marszalek. "On dynamic multi-agent pathfinding methods: review, simulations and modifications." arXiv 2026.** 2606.03735。全文 full。
   一次性任務、1–10 台、8 張小地圖、只看得到附近；WHCA*（W=16）失敗率最低，9%。One-shot, 1–10 agents, partial view. → 和我們的規模差很遠，不能拿來支持窗口設定；改引 Silver。Too small to support our settings; cite Silver.
7. **Jiang, Zhang, Veerapaneni, Li. "Scaling Lifelong Multi-Agent Path Finding to More Realistic Settings: Research Challenges and Opportunities." SoCS 2024.** 2404.16162。全文 full。
   Game 地圖 2,500 台達高峰（約 5.4），3,000 台約 3.35（讀圖 figure）。Random（819 格）100/200/400/600/800 台：3.20/5.69/4.79/2.44/1.04。停用部分機器人，或手工引導，可減輕。Disabling agents or manual guidance helps. → 它自己就有「高峰後崩潰」；也有停用機器人的處理方法。It shows collapse itself, and how to treat disabled agents.
8. **Zhang, Jiang, Bhatt, Nikolaidis, Li. "Guidance Graph Optimization for Lifelong Multi-Agent Path Finding." IJCAI 2024, 311–320.** 2402.01446v2。全文 full。
   三種方法、**八張**地圖；1,000 步 × 50 次。Three planners, **eight** maps. → 我們的單行道就是「很硬的引導」。Our one-way lanes are a hard form of guidance.
9. **Zang, Zhang, Jiang, Chen, Harabor, Stuckey, Li. "Online Guidance Graph Optimization for Lifelong Multi-Agent Path Finding." AAAI 2025.** 2411.16506v2。全文 full。
   線上更新比離線最多高 30.75%，比人工設計最多高 52.42%。Up to 30.75% over offline, 52.42% over human-designed. → RHCR 在小倉庫超過 200 台時 "drops to almost zero"。
10. **Chen, Harabor, Li, Stuckey. "Traffic Flow Optimisation for Lifelong Multi-Agent Path Finding." AAAI 2024.** 2308.11234v5。全文 full。
    sortation 33×57：RHCR 在 200/400/600/800/1,000 台得 6.0/11.1/6.5/5.2/3.5；引導 PIBT 得 5.0/9.1/11.4/11.5/10.2。→ 同一地圖，兩種方法形狀不同。Same map, different shapes.
11. **Li, Sun. "The Study of Highway for Lifelong Multi-Agent Path Finding." arXiv 2023.** 2304.04217。全文 full。
    嚴格單向的產量損失：3×3 區塊 −41.4%，15×15 區塊 −3.8%；計算快 1.8–16.6 倍；密度固定 5%。密度升到 20% 時，有單向路持續上升，沒有的開始下降。Loss from strict one-way roads by map size; at 20% density one-way roads win on trend. → 小場地的單行道可能吃虧。On small floors one-way roads may cost a lot.
12. **Lin, Nguyen, Zhang, Kawahara. "OpenRing: Deadlock-Free Execution of Any Planner on AGV Floors with One-Way Lanes." arXiv 2026.** 2611.27127。全文 full。
    PBS、PIBT、LaCAM 以固定先後順序執行時，126 次鎖死 80 次；加防護 0 次。理想格子模型中，PIBT 自由選路 0/60、0/72 次。Deadlocks arise when the order of the plan is binding in continuous execution; in the ideal cell model free-route PIBT had none. → 鎖死來自「按計畫順序執行」，不是規劃方法本身。防護要求每段路能放兩台："single-cell floors need a coarser guard"，不能直接用在 W9 場地。The guard cannot be used on W9's floor as it is.
13. **Fujitani, Yamauchi, Miyashita, Sugawara. "Deadlock-Free Method for Multi-Agent Pickup and Delivery Problem Using Priority Inheritance with Temporary Priority." Procedia Computer Science, 2022.** 2205.12504。全文 full。
    雙向路＋樹狀死路；50 個任務、5–40 台、200 次。Undirected main area plus tree-shaped dead ends. → 裝卸放在死路時可用。Useful if our stops become spurs.
14. **Alonso-Llanes, Garcimartín, Zuriguel. "Single file motion of robot swarms." arXiv 2024.** 2403.08683。全文 full。
    真實機器人（11 cm）在直徑 2 m 的環上：流量先升後降，轉折在 15–18 台，24–30 台時堵塞時間劇增。Real robots on a ring; the turn lies between 15 and 18 robots. → 支持「單一車道有高峰」，不支持特定數字。Supports a peak on a lane, not our number.
15. **Ma, Kumar, Koenig. "Multi-Agent Path Finding with Delay Probabilities." AAAI 2017.** 1612.05309。全文 full。
    30×30、35 台、一次性任務。→ 我們「不可緊跟」的正式理由。The formal reason for our no-following rule.

### 加讀，改變了結論的 · Added papers that changed the conclusions

16. **Silver. "Cooperative Pathfinding." AIIDE 2005, 117–122.** 全文 full。32×32、20% 障礙、最多 100 台；窗 16 時失敗不到 2%。→ 窗口設定的原始依據。Primary source for the window.
17. **Varambally, Li, Koenig. "Which MAPF Model Works Best for Automated Warehousing?" SoCS 2022, 190–198.** 全文 full（不含參考文獻 without the reference list）。Gazebo、600 個貨架、50 台、8 個工作站、1,000 秒 × 3 次。w=12、PP：標準 0.243、加轉彎 0.283、連續時間最高 0.305。→ 業界的預約系統＝W9 的規則，有先升後降的圖。The industrial reservation system is W9's rule, with a published peak and fall.
18. **Morag, Stern, Felner. "Adapting to Planning Failures in Lifelong Multi-Agent Path Finding." SoCS 2023, 47–55.** 全文 full（不含結尾幾行與參考文獻 except the last lines and references）。8 張公開地圖、25–1,000 台、200 步、25 組。只重排快要衝突的機器人＋保留部分計畫，最高產量例如 336→600。Replanning only agents about to conflict and keeping partial plans raised peak output, for example from 336 to 600. → 我們的 "windowed" 應採用同樣補救。Our "windowed" should use the same remedy.
19. **Kuckling, Luckey, Avrutin, Vardy, Reina, Hamann. "Do We Run Large-scale Multi-Robot Systems on the Edge? More Evidence for Two-Phase Performance in System Size Scaling."** 2310.11843。全文 full；會議未核實 venue not verified。單向倉庫、每種設定 96 次。→ 高峰附近看分布，不看平均。Look at distributions near the peak.
20. **Tang, Zhang, Chan, Bıyık, Koenig, Chen. "Late Autumn: LLM Agents Specialize a General Multi-Robot Planner for One Warehouse." arXiv 2026.** 2611.02391。全文 full。691 格、100 台、停 4 步。→ 停在通道裡的先例。Precedent for stopping in the aisle.
21. **Merschformann, Xie, Erdmann. "Multi-Agent Path Finding with Kinematic Constraints for Robotic Mobile Fulfillment Systems." arXiv 2017.** 1706.09347。部分 partly（缺證明附錄 all but the proof appendix）。24 小時 × 10 次、32–146 台。→ 不可緊跟、工作站排隊區。No following; queue zones.
22. **Yan, Li, Kang, Zheng, Zhang, Chen, Zhang, Harabor, Smith, Li. "Advancing MAPF Toward the Real World: A Scalable Multi-Agent Realistic Testbed (SMART)." arXiv 2025.** 2503.04798v3。全文 full。→ ADG 只允許移入空格；整圈一起前進在 ADG 下不可行。ADG moves only into empty space, so rings cannot turn.

### 加讀，作為佐證 · Added as support

| 論文 Paper | 讀到 Read | 對我們 For us |
|---|---|---|
| Zhang, Fontaine, Bhatt, Nikolaidis, Li, "Multi-Robot Coordination and Layout Design for Automated Warehousing", IJCAI 2023 (2305.06436) | 正文全讀，附錄部分 main text; appendix partly | 人工佈局上 RHCR 在 200 台（21/100）成功率 0%；產量隨時間變差 RHCR fails at 200 agents on the human layout; output decays with time |
| Veerapaneni, Saleem, Li, Likhachev, "Windowed MAPF with Completeness Guarantees", AAAI 2025 (2410.01798) | 正文全讀，附錄部分 main text; appendix partly | 窗口方法都可能鎖死 windowed methods can all get stuck |
| Yan, Li, Kang, Smith, Li, "Analyzing Planner Design Trade-offs for MAPF under ADG-based Realistic Execution", arXiv (2512.09736) | 全文 full | 轉彎模型少 27–33% 執行時間 the rotation model saves 27–33% of execution time |
| Jiang, Wang, Veerapaneni, Duhan, Sartoretti, Li, "Deploying Ten Thousand Robots…", ICRA 2025 (2410.21415) | 全文 full | 靜態 crisscross 引導把 PIBT 由 19.39 提到 39.34 static guidance doubles PIBT |
| Ma, Hönig, Kumar, Ayanian, Koenig, "Lifelong Path Planning with Kinematic Constraints for Multi-Agent Pickup and Delivery", AAAI 2019 (1812.06355) | 幾乎全讀 nearly all | 250 台略降 slight drop at 250 |
| Okumura, Tamura, Défago, "Time-Independent Planning for Multiple Moving Agents", AAAI 2021 (2005.13187) | 幾乎全讀 nearly all | 移動時占兩格，等於不可緊跟 occupying two cells while moving forbids following |
| Lodigiani, Basilico, Amigoni, "Robust Multi-Agent Pickup and Delivery with Delays", arXiv 2023 (2303.17422) | 大部分 most (pp. 1–7) | 永久故障要「移除或修復」a permanent failure must be removed or repaired |
| Zhao, Lin, He, Dai, "Robotic Sorting Systems…", arXiv 2024 (2404.04832) | 部分 partly (pp. 1–34 of 48) | 單行場地的設計範例；表格數字未核對，不引用 one-way layout example; table values not checked, so not quoted |
| Merschformann, Xie, Li, "RAWSim-O", arXiv 2017 (1710.04726) | 部分 partly (≈ pp. 1–12) | 工作站排隊區 queuing zones |
| Mantel & Landeweerd, "Design and operational control of an AGV system", IJPE 41, 1995 | 部分 partly | 每區一次一台 one AGV per zone |
| Okumura, Tamura, Défago, "winPIBT", arXiv 2019 (1905.10149) | 部分 partly (pp. 1–2 及搜尋 and searches) | PIBT 會來回走 PIBT oscillates |
| Okumura, Tixeuil, "Fault-Tolerant Offline Multi-Agent Path Planning" (2211.13908) | 部分 partly (pp. 1–2) | 故障永久擋路 crashed agents block for ever |
| Fioravantes, Knop, Melissinos, Opler, "When Agents Break Down in Multiagent Path Finding", arXiv 2025 (2508.03777) | 部分 partly (pp. 1–3) | 只談短暫停頓 short pauses only |

### 必須另外取得，或未讀 · Must be obtained, or not read

- **Hönig, Kiesel, Tinka, Durham, Ayanian, "Persistent and Robust Execution of MAPF Schedules in Warehouses", RA-L 4(2), 2019, doi 10.1109/lra.2019.2894217**：未讀 not read。內容只由 Varambally p.194–195 和 SMART 間接得知。Known only through those two. ADG 的原始論文，投稿必引。The original ADG paper; a must-cite.
- TUM 2018 (Performance Analysis in RMFS)、Matsui 2025：未讀 not read。
- Zhang, Chen, Harabor, Le Bodic, Stuckey, "Concurrent Planning and Execution in Lifelong Multi-Agent Path Finding with Delay Probabilities", AAAI 2025：只核對書目，全文未讀 record checked, text not read。
- 2608.26759、2612.17322、2412.04256、2505.22753、1801.06703：已下載，未讀 downloaded, not read。

---

## 4. 更正 · Corrections to docs/references

| 檔案 File | 現在 Wording now | 應改為 Correct wording |
|---|---|---|
| `gaps-planning.md` §1 PIBT | 「所見的說明以無向圖為例」「單行道是否適用保證，沒有查到」· "the text seen describes undirected graphs"; "was not confirmed" | 論文明說有向圖也適用（p.3、p.11–12）；我們兩個場地的路都符合條件。保證不包含站著或故障的機器人。The paper covers directed graphs and both our floors meet the condition; standing or failed robots are not covered |
| `gaps-planning.md` W20 第 6 點 item 6 | 「單行道、站著不動的機器人和只有一個出口的格子，都不符合」· "one-way roads, standing robots and single-exit cells fall outside it" | **錯 Wrong.** 單行道和單一出口格**符合**；只有站著或故障的機器人不符合。One-way roads and single-exit cells are covered; only standing or failed robots are not |
| `gaps-planning.md` §1 RHCR | 「主要實驗每 5 步重算、解 20 步內的衝突；最多 1,000 台…窗無限大也仍可能鎖死」· "solve conflicts 20 steps ahead, up to 1,000 robots… and so can an unlimited one" | 20 步只用在倉儲地圖（≤140 台）；1,000 台是分揀地圖、w=5 或 10。w=∞ 的問題是有一台永遠輪不到，不是鎖死。w=20 only on the fulfilment map (≤140); 1,000 agents with w=5 or 10 on the sorting map. The w=∞ example is one agent never served, not deadlock |
| `gaps-planning.md` W20 第 2 點 item 2 | "RHCR mainly uses 20 steps…; 16 is a common WHCA* setting" | RHCR 用 5、10、20 步。16 是 Silver 2005 在他的地圖上選出的值（8、16、32 中）。RHCR uses 5, 10 and 20. Silver (2005) chose 16 from 8, 16 and 32 for his maps |
| `gaps-planning.md` 來源行 source line | 「WHCA* 設定的回顧 review of WHCA* settings, 2026（作者未核對）」 | 不是設定的回顧。Fejziaj、Hassona、Marszalek：動態環境中 1–10 台的比較，WHCA* 固定用 16。改引 Silver。Not a review of settings but a comparison with 1–10 agents; cite Silver |
| `gaps-planning.md` §1 Ma 2017 | 「可能不符合條件」· "may not be well-formed" | **一定不符合**：每格都是取放點。Certainly not: every cell is an endpoint |
| `gaps-planning.md` §1 Varambally | 「考慮轉彎和加減速的模型，產量較高」 | 大致正確 broadly right；補上：50 台、3 次重複；並補上更重要的一點：業界預約系統先升後降（Fig. 3a）。Add: 50 robots, 3 runs, and above all Fig. 3a |
| `gaps-planning.md` §2 Okumura & Nagai | 「產量至少多 40%…作者未核對」 | 比**隨機**平手多 40%；比我們用的「先選空格」約多 27%（讀圖）。作者已核對。Over **random** ties; about 27% over our vacancy rule (figure). Authors verified |
| `gaps-planning.md` §2 Temporary Priority 2022 | 「作者未核對」；沒說圖的種類 | Fujitani、Yamauchi、Miyashita、Sugawara；無向圖，主區＋樹狀死路。Undirected graph only |
| `gaps-planning.md` §2 Li & Sun | 「場地越大，產量損失越不明顯 → 支持單行道」· "supports" | 補上：小場地損失可達 41%（3×3 區塊）。我們的場地小，所以是**提醒**，不只是支持。Add: up to 41% lost on small maps; ours is small, so this is a warning too |
| `gaps-planning.md` §2 OpenRing 段 paragraph | 「沒看到是哪三種」· "which three was not seen" | PBS、PIBT、LaCAM，在計畫順序必須遵守時。理想格子模型中 PIBT 沒有鎖死。Under a binding order; none for PIBT in the ideal cell model |
| `gaps-planning.md` §3 Concurrent Planning | 「題目後半未核對」 | 題目已核對 title verified: "Concurrent Planning and Execution in Lifelong Multi-Agent Path Finding with Delay Probabilities"（Zhang, Chen, Harabor, Le Bodic, Stuckey）。3 倍的數字仍未核對 the figure of 3 times is still unchecked |
| `gaps-planning.md` §5 Alonso-Llanes | 「是否實機未核對」 | 是實機：11 cm 機器人、2 m 環。Real robots |
| `gaps-planning.md` §5 末 end | 「沒有找到直接把巨觀基本圖用在倉庫機器人的論文」 | 補上相近的：OpenRing 命題 6 給出環的基本圖；Kuckling 2024 研究單向倉庫的兩相現象；Varambally Fig. 3a。Add close ones: OpenRing Prop. 6, Kuckling, Varambally Fig. 3a |
| `gaps-planning.md` W20 第 5 點 item 5 | 「文獻通常假設到達後馬上有新目標，不停留」 | 正確 right；補上例外 add exceptions: Tang 2026（2、4、8 步）、Varambally（工作站 5 秒 5 s at stations） |
| `W09-W17.md` GGO | 「在四張地圖上」· "on four maps" | **八張 eight** |
| `W09-W17.md` OpenRing | "three planners deadlock in 80 of 126 runs… none with the guard" | 補上：在計畫順序必須遵守時；每段至少要放得下兩台，W9 場地不適用。Add: with a binding order; needs two places per segment, so not W9's floor |
| `W09-W17.md` Jiang 2024 | 「把『最佳台數』列為未來題目」 | 正確 right；補上它自己也量到高峰後大跌（2,500 → 3,000 台），以及停用機器人的處理。Add its own peak and collapse, and how it treats disabled agents |
| `W09-W17.md` W9「我們的差別 What is different」 | 「80 台前的崩潰，有一部分是因為不避塞車、也不預防鎖死」 | 補上第三個原因，而且影響很大：不可緊跟。形狀已有先例（Varambally Fig. 3a）。Add a third, large cause: no following. The shape has a precedent |
| `docs/findings/W09-multi-robot.md` 第 51 行 line 51 | "Output peaks near 60 robots, 15 per 100 cells, then collapses" | 加「不可緊跟、走固定最短路、停在路上取放時」。`gaps-planning.md` 說已處理，但這一行沒看到條件。Add "with fixed shortest routes, no following and stops on the road"; the gaps file says this was handled, but the line shows no condition |
| `REPORT.md` 第 48 行 line 48 | 「兩種場地都有台數上限，之後越加越少」 | 加同樣條件；在可緊跟＋PIBT 下，試跑沒有看到下降。Add the same condition; under PIBT with following our trial saw no fall |
| `docs/references/README.md`，兩檔開頭 both file headers | 「所有來源都只看過搜尋摘要」· "Every source was seen only as a search summary" | 不再正確：上列論文已讀全文。No longer true for the papers above |

**通用更正 General**：`gaps-planning.md` §1 Silver 一列的「讀到」可改為全文 the Silver row can now say "full text"。

沒有發現問題的句子 Checked and correct：Stern 2019；Chen 2024；Zang 2025 的 30.75%；winPIBT；Fioravantes 的「k 次最多多 k 步」· "at most k steps for k breakdowns"（只看摘要層級 abstract level）。

## 補充 2026-12-29：死路與 PIBT · Addendum: dead ends and PIBT

- [Matsui, Improvement of PIBT-based Solution Method for Lifelong MAPD Problems to Extend Applicable Graphs, 2025](https://www.scitepress.org/Papers/2025/132438/132438.pdf)：為有死路的地圖加入換位操作。讀了摘要與部分段落。Adds a swap operation for maps with dead ends. Abstract and parts read.
- [Okumura & Nagai 2025](https://arxiv.org/abs/2505.12623) 圖 4 的數值改由 PDF 向量圖量出；作者公開的程式只閱讀，沒有執行。Fig. 4 was measured from the vector figure; the authors' published program was read, not run.
- 關係 Relation：[W27](../findings/W27-loose-ends.md) B。
