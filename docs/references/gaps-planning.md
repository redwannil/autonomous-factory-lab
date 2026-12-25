# 文獻缺漏盤點 B：車隊交通、派工、互通與警報 · Literature gaps B: fleet traffic, dispatching, interoperability and alarms

> **更正（2026-12-25）：** 之後讀了許多論文的全文或部分全文，下文有些句子因此不正確。以各檔的「更正」表為準：[規劃](fulltext-planning.md)、[故障](fulltext-failures.md)、[可靠度](fulltext-reliability.md)、[更新](fulltext-updates.md)。**Correction:** many papers have since been read in full or in part, and some sentences below turned out wrong. The tables of corrections in those four files take precedence.

**讀到什麼程度 · How much was read**：約 44 次搜尋。試開 5 個原文網址，全部連不到，所以**沒有讀到任何全文**。「搜尋摘要」是搜尋工具整理的內容；「只有書目」是只確認作者、題目、年份。引用前請讀原文。

About 44 searches. Five attempts to open originals all failed, so **no full text was read**. "Search summary" is what the search tool reported; "record only" means only author, title and year were confirmed. Read the originals before citing.

## 缺漏總評 · What was missing

1. **多機路徑規劃的基礎文獻全部沒有**：定義、WHCA*、PIBT、RHCR、Kiva。The basic path-planning papers were all absent.
2. **AGV 的經典也沒有**：派工規則、單向與雙向路網、鎖死控制，1984–2006 年就有。The AGV classics on dispatching, one-way versus two-way paths and deadlock control (1984–2006) were absent too.
3. **「故障」有自己的研究支線**，包含一篇德文論文，直接研究故障怎麼改變鎖死策略的好壞。Failures have their own line of work, including a German paper on how failures change which deadlock strategy is best.
4. **標準缺安全和警報的正本**：ISO 3691-4、R15.08、IEC 62682，以及 2026 年新的 ISO 21423。Missing standards: safety, the alarm originals, and the new ISO 21423 (2026).
5. **最影響結論的缺口是移動規則**：「能不能緊跟前車」在文獻中有名稱，我們沒有說明。The gap that matters most is the movement rule: whether a robot may follow directly behind another has a name in the literature, and we never stated our choice.

## 1. 多機路徑規劃的基礎 · Foundations of multi-robot path finding

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [Stern et al., MAPF: Definitions, Variants, and Benchmarks, SoCS 2019](https://arxiv.org/abs/1906.08291) | 統一定義衝突：同格、互換、**緊跟（following）**、繞圈（cycle） · Defines the conflicts: same cell, swapping, **following**, cycle | 方法 Method：W9–W19 禁止緊跟，W20 的規劃方法允許，必須寫明 · W9–W19 forbid following, W20's planners allow it; say so | 經典 classic | 搜尋摘要 search summary |
| [Silver, Cooperative Pathfinding, AIIDE 2005](https://cdn.aaai.org/ojs/18726/18726-52-22369-1-10-20210928.pdf) | WHCA*：每台依序預約時間和格子，只看前面一段 · WHCA*: robots reserve cells in time one after another, looking ahead a limited window | 方法 Method：W20 的 "windowed" · W20's "windowed" | 經典 classic | 搜尋摘要 search summary |
| [Okumura et al., PIBT, IJCAI 2019 / Artificial Intelligence 2022](https://arxiv.org/abs/1901.11282) | 擋路的機器人暫時繼承優先權。每對相鄰格都在長度 3 以上的簡單環上時，保證到得了；所見的說明以無向圖為例 · A robot in the way inherits priority. Arrival is guaranteed if every pair of neighbouring cells lies on a simple cycle of length 3 or more; the text seen describes undirected graphs | 方法 Method：W20 的 "pibt"。單行道是否適用保證，沒有查到 · W20's "pibt"; whether the guarantee covers one-way roads was not confirmed | 經典 classic | 搜尋摘要 search summary |
| [Li et al., Lifelong MAPF in Large-Scale Warehouses (RHCR), AAAI 2021](https://arxiv.org/abs/2005.07371) | 主要實驗每 5 步重算、解 20 步內的衝突；最多 1,000 台。窗太小會鎖死，窗無限大也仍可能鎖死 · Main tests replan every 5 steps and solve conflicts 20 steps ahead, up to 1,000 robots. Small windows can deadlock, and so can an unlimited one | 方法 Method：設定的主要依據 · main reference for settings | 經典 classic | 搜尋摘要 search summary |
| [Ma et al., Lifelong MAPF for Online Pickup and Delivery (token passing), AAMAS 2017](https://arxiv.org/abs/1705.10868) | 定義「不斷接單取送貨」問題。場地符合條件（well-formed）時保證做得完 · Defines endless pickup and delivery; all jobs finish on "well-formed" floors | 延伸 Extends：同一個問題。我們在車道上取送貨，停著會擋路，可能不符合條件 · same problem; our robots stop in the lane, so our floors may not be well-formed | 經典 classic | 搜尋摘要 search summary |
| [Wurman, D'Andrea & Mountz, Kiva, AI Magazine 2008](https://doi.org/10.1609/aimag.v29i1.2082) | 數百台機器人倉庫的代表作；大型倉庫可能要 500 台以上 · The landmark system with hundreds of robots; a large site may need 500 or more | 背景 Background | 經典、業界 classic, industry | 搜尋摘要 search summary |
| [Varambally, Li & Koenig, Which MAPF Model Works Best?, SoCS 2022](https://vsumanth99.github.io/publication/mapf-model) | 考慮轉彎和加減速的模型，產量較高 · Models with turning and acceleration give more output | 方法 Method：我們沒有轉彎時間 · we have no turning time | 近期 recent | 搜尋摘要 search summary |
| [Chan et al., League of Robot Runners, ICAPS 2024](https://shchan13.github.io/publications/ChanICAPS24) | 公開競賽，用來比較持續接單的規劃方法 · Open competition for lifelong planners | 方法 Method：可用的公開基準 · a public benchmark | 近期 recent | 搜尋摘要 search summary |

## 2. PIBT 和窗口規劃的強弱 · Strengths and weaknesses of PIBT and windowed planning

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [Chen, Harabor, Li & Stuckey, Traffic Flow Optimisation, AAAI 2024](https://arxiv.org/abs/2308.11234) | 每台都走最短路是塞車的根本原因；台數超過高峰後產量下降 · Everyone taking shortest paths is a root cause of congestion; output falls beyond a peak number | 支持 Supports：W9 的高峰和 W14 的 N3 · W9's peak and W14's N3 | 近期 recent | 搜尋摘要 search summary |
| [Okumura & Nagai, Preference Construction in PIBT, SoCS 2025](https://arxiv.org/abs/2505.12623) | 同樣好的格子怎麼選，影響很大：400 台、32 × 32 格的例子中，產量至少多 40% · Tie-breaking matters: at least 40% more output in one case with 400 robots on 32 × 32 cells | 方法 Method：我們的選法要寫明，結果是下限 · state our rule; the result is a lower bound | 近期 recent | 搜尋摘要；作者未核對 search summary; authors not verified |
| [Okumura et al., winPIBT, 2019](https://arxiv.org/abs/1905.10149) | PIBT 只看一步；看多步後較少來回走 · PIBT looks one step ahead; looking further cuts back-and-forth moves | 延伸 Extends | 近期 recent | 搜尋摘要 search summary |
| [Priority Inheritance with Temporary Priority, 2022](https://arxiv.org/abs/2205.12504) | 有死路的場地，PIBT 可能鎖死；提出修正 · PIBT may deadlock where there are dead ends; offers a fix | 支持 Supports：只有一個出口的格子裡站著故障車，就像死路 · a failed robot after a single-exit cell acts like a dead end | 近期 recent | 搜尋摘要；作者未核對 search summary; authors not verified |
| [Matsui, Improvement of PIBT for Lifelong MAPD, 2025](https://www.scitepress.org/Papers/2025/132438/132438.pdf) | 擴大 PIBT 能用的場地 · Widens the floors on which PIBT works | 延伸 Extends | 近期 recent | 搜尋摘要 search summary |
| [Li & Sun, The Study of Highway for Lifelong MAPF, 2023](https://arxiv.org/abs/2304.04217) | 規定同方向走，計算快很多；場地越大，產量損失越不明顯 · Shared directions cut computing time a lot; the output loss fades on larger maps | 支持 Supports：單行道是合理設計 · one-way roads are a sensible design | 近期 recent | 搜尋摘要 search summary |

既有文獻中的 OpenRing 指出，單行道場地上三種規劃法在 126 次中鎖死 80 次；沒看到是哪三種。所以 W20 一定要報告鎖死或停滯。OpenRing, already in our list, saw three planners deadlock in 80 of 126 runs on one-way floors (which three was not seen), so W20 must report deadlock or standstill.

## 3. 延誤、故障和停住的機器人 · Delays, failures and robots that stand still

標 † 的來源後來也列入 [gaps-maintenance.md](gaps-maintenance.md)，合併時保留一處即可。Sources marked † have since been listed in gaps-maintenance.md too; keep one entry when merging.

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| † [Müller, Ulrich, Reggelin & Zadek, Einfluss von Störungen auf den Umgang mit Deadlocks, ASIM 2021（德文 German）](https://www.researchgate.net/publication/354697532_Einfluss_von_Storungen_auf_den_Umgang_mit_Deadlocks_in_einem_fahrerlosen_Transportsystem) | 比較三種鎖死策略。故障越頻繁，「事先避開」越有利；故障短時，約 7–8 台以上才明顯 · Compares three deadlock strategies. More failures favour avoidance; with short failures only from about 7–8 vehicles | **很接近 Close to ours**：故障、台數、交通規則一起比 · failures, fleet size and traffic rules together | 近期 recent | 搜尋摘要 search summary |
| [Ebben, Logistic Control in Automated Transportation Networks, 博士論文 thesis, Twente 2001](https://ris.utwente.nl/ws/files/6076788/t000000a.pdf) | 故障車由救援車拖到維修站；車隊大時，每天都可能有故障 · Recovery vehicles tow failed AGVs to repair stations; failures may occur daily | **已經做過 Already does it**：「先移開」早於 W12 二十多年 · "move first", over 20 years before W12 | 經典 classic | 搜尋摘要 search summary |
| [Okumura & Tixeuil, Fault-Tolerant Offline Multi-Agent Path Planning, AAAI 2023](https://arxiv.org/abs/2211.13908) | 機器人永久停住並擋路時，事先準備備用路線；找解是 NP 難題 · Prepares backup paths for robots that stop for good and block; finding a solution is NP-hard | 延伸 Extends：同樣的故障，但一次性任務、沒有維修 · same failure, one-shot and without repair | 近期 recent | 搜尋摘要 search summary |
| † [When Agents Break Down in Multiagent Path Finding, 2025](https://arxiv.org/abs/2508.03777) | 機器人暫停時，只讓受影響的調整；k 次故障最多多花 k 步 · Only affected robots adjust when one pauses; k breakdowns add at most k steps | 看似相反 Looks opposite：每次故障只停很短，我們停約 12 分鐘 · its pauses are short, ours last about 12 minutes | 近期 recent | 搜尋摘要；作者未核對 search summary; authors not verified |
| † [Li et al., Winning the 2020 Flatland Challenge](https://people.eng.unimelb.edu.au/pstuckey/papers/flatland.pdf) | 列車隨機故障時，只重排會經過同一路段的車，減少無謂的等待 · When trains break down at random, only those using the same track are replanned, avoiding needless waits | 支持 Supports：重新規劃能救回一部分 · replanning recovers part | 近期 recent | 搜尋摘要 search summary |
| [Ma, Kumar & Koenig, MAPF with Delay Probabilities, AAAI 2017](https://arxiv.org/abs/1612.05309) | 規劃時考慮每台延誤的機率 · Plans with each robot's chance of delay | 延伸 Extends | 經典 classic | 搜尋摘要 search summary |
| [Atzmon et al., Robust MAPF and Executing, JAIR 2020](https://jair.org/index.php/jair/article/view/11734) | 每台最多延誤 k 步，計畫仍可用 · Plans that survive up to k delays per robot | 不同 Differs：12 分鐘的故障遠超過合理的 k · a 12-minute failure is far beyond a practical k | 經典 classic | 搜尋摘要 search summary |
| [Hönig et al., Persistent and Robust Execution, RA-L 2019](https://act.usc.edu/publications/Hoenig_RAL2019.pdf) | 用動作先後關係執行計畫，機器人變慢也不相撞 · Runs plans by order of actions, safe when robots slow down | 方法 Method：真實車隊怎麼緊跟而不撞 · how real fleets follow safely | 經典 classic | 搜尋摘要 search summary |
| [Concurrent Planning and Execution in Lifelong MAPF with Delay Probabilities, AAAI 2025](https://ojs.aaai.org/index.php/AAAI/article/view/34506) | 有延誤時邊走邊改計畫，產量最多約 3 倍 · Changing plans on the move under delays gives up to about 3 times the output | 延伸 Extends：是延誤，不是故障 · delays, not failures | 近期 recent | 搜尋摘要；題目後半未核對 search summary; end of title not verified |

**沒有找到 · Not found**：好的規劃方法在「故障車停在車道」時少多少產量。4 次搜尋沒有找到數字，不代表沒有人做過。How much output good planners lose when failed robots stand in the lane: no figure in 4 searches, which does not show that nobody measured it.

## 4. 路網、派工、鎖死的經典 · Classics on paths, dispatching and deadlock

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [Egbelu & Tanchoco, Characterization of AGV dispatching rules, IJPR 1984](https://doi.org/10.1080/00207548408942459) | 派工規則的起點，分成「工作站選車」和「車選工作」 · The starting point for dispatching rules: stations choose vehicles, or vehicles choose jobs | **已經做過 Already does it**：W9 的 D1–D3 是同類規則 · W9's D1–D3 are rules of this kind | 經典 classic | 只有書目；連結未核對 record only; link not verified |
| [Egbelu & Tanchoco, Potentials for bi-directional guide-path, IJPR 1986](https://researchwith.njit.edu/en/publications/potentials-for-bi-directional-guide-path-for-automated-guided-veh/) | 模擬單向與雙向路網；雙向可提高產量，車少時尤其明顯 · Simulates one-way and two-way paths; two-way can raise output, above all with few vehicles | 不同 Differs：它的「雙向」是同一條路可對開，W19 是兩條相反的單行車道 · there one path carries both directions; W19 has two opposite one-way lanes | 經典 classic | 搜尋摘要 search summary |
| [Gaskins & Tanchoco, Flow path design for AGV systems, IJPR 1987](https://doi.org/10.1080/00207548708919869) | 路網方向設計的起點 · The starting point for choosing path directions | 背景 Background：我們的方向是固定的 · our directions are fixed | 經典 classic | 只有書目 record only |
| [Reveliotis, Conflict resolution in AGV systems, IIE Transactions 2000](https://doi.org/10.1080/07408170008967423) | 只准不會造成鎖死的移動，仍可自由選路 · Allows only moves that cannot lead to deadlock while routes stay free | 延伸 Extends：預防，我們是事後解開 · prevents, where we release afterwards | 經典 classic | 搜尋摘要 search summary |
| [Fanti, Event-based controller to avoid deadlock and collisions, IJPR 2002](https://doi.org/10.1080/00207540110118073) | 即時分區管制，移動前先看一步 · Real-time zone control that looks one step ahead | 延伸 Extends | 經典 classic | 搜尋摘要 search summary |
| [Vis, Survey of AGV design and control, EJOR 2006](https://econbiz.de/Record/survey-of-research-in-the-design-and-control-of-automated-guided-vehicle-systems-vis-iris/10005236932) | AGV 設計與控制的綜述 · Survey of AGV design and control | 背景 Background | 綜述 survey | 只有書目 record only |
| [Le-Anh & de Koster, Review of AGV design and control, EJOR 2006](https://repub.eur.nl/pub/11875) | 涵蓋路網、台數、派工、充電、鎖死 · Covers paths, fleet size, dispatching, batteries and deadlock | 背景 Background：和 W2、W9 的題目幾乎相同 · nearly the topics of W2 and W9 | 綜述 survey | 搜尋摘要 search summary |

## 5. 台數上限與交通流 · Largest useful fleet and traffic flow

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [Analysis and Optimization of RMFS Considering Congestion, Applied Sciences 2021](https://doi.org/10.3390/app112110446) | 排隊模型：台數增加時，塞車時間階梯式上升 · Queueing model: congestion time rises in steps with fleet size | 支持 Supports：W9 | 近期 recent | 搜尋摘要；作者未核對 search summary; authors not verified |
| [Alonso-Llanes et al., Single file motion of robot swarms, 2024](https://arxiv.org/abs/2403.08683) | 真的小型機器人排成一列：流量先隨台數上升，過了門檻就下降 · Robots in single file: flow rises with their number, then falls past a threshold | 支持 Supports：「先升後降」和道路車流相同 · rise then fall, as in road traffic | 近期 recent | 搜尋摘要；是否實機未核對 search summary; use of real robots not verified |
| [Amazon, Congestion Prediction for Large Fleets of Mobile Robots](https://cdn.amazon.science/8c/e5/80b4bc184aebb861fa764f8173cc/congestion-prediction-for-large-fleets-of-mobile-robots.pdf) | 用學習方法預測數百到數千台的塞車延誤 · Learns to predict congestion delays for hundreds to thousands of robots | 延伸 Extends | 業界 industry | 搜尋摘要；年份未核對 search summary; year not verified |
| †（見第 3 節 see section 3） [Lienert, simulationsbasierte Durchsatzanalyse, 博士論文 thesis, TU München 2021（德文 German）](https://mediatum.ub.tum.de/doc/1577706/1577706.pdf) | 用模擬研究路線、鎖死處理和台數對產量的影響 · Simulates how routing, deadlock handling and fleet size affect output | **已經做過 Already does it**：W9 的問題組合 · W9's set of questions | 近期 recent | 搜尋摘要 search summary |

沒有找到直接把都市車流的「巨觀基本圖」用在倉庫機器人的論文（2 次搜尋）。No paper applying the macroscopic fundamental diagram of city traffic directly to warehouse robots was found in 2 searches.

## 6. 互通、安全、警報、網路 · Interoperability, safety, alarms, network

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [ISO 21423:2026, Communications and interoperability](https://www.iso.org/standard/86749.html) | 工業移動機器人和車隊管理系統之間的通訊；2026 年 10 月出版；不是安全標準 · Communication between mobile robots and fleet managers; published October 2026; not a safety standard | 延伸 Extends：W10 要提到，已不只是 VDA 5050 · W10 should name it beside VDA 5050 | 標準 standard | 搜尋摘要 search summary |
| [ISO 3691-4:2023, Driverless industrial trucks](https://www.iso.org/standard/83545.html) | 無人搬運車的安全要求；新版草案審查中 · Safety requirements for driverless trucks; a new edition is in draft | 限制 Limitation：我們沒有安全距離，也沒有人員進場的規則 · we model no safe distances and no rules for people entering | 標準 standard | 搜尋摘要 search summary |
| [ANSI/A3 R15.08，第 1 部 Part 1 (2020)、第 2 部 Part 2 (2023)、第 3 部 Part 3 (2026)](https://blog.ansi.org/ansi/ansi-a3-r15-08-1-2020-r2026-mobile-robot-safety/) | 美國標準：製造商、系統整合、使用者 · US standard for makers, integrators and users | 限制 Limitation：同上 · as above | 標準 standard | 搜尋摘要 search summary |
| [ISA-18.2 / IEC 62682 警報數量（Yokogawa 說明 article）](https://www.yokogawa.com/us/library/resources/media-publications/implementing-alarm-management-per-the-ansi-isa-182-standard-control-engineering/) | 每人每小時約 6 個可接受，約 12 個是上限 · About 6 an hour per person is acceptable, about 12 the most that can be managed | **修正 Corrects**：12 是上限，不是建議值 · 12 is the limit, not the target | 標準（二手） standard, second-hand | 搜尋摘要 search summary |
| [Alarm management by the numbers, Chemical Engineering](https://www.chemengonline.com/alarm-management-numbers/) | 10 分鐘內超過 10 個就叫「警報洪水」 · More than 10 in 10 minutes is an "alarm flood" | **和 W11 衝突 Conflicts with W11**：若只有 1 人，每小時 65 個約是每 10 分鐘 11 個 · for one person, 65 an hour is about 11 every 10 minutes | 業界 industry | 搜尋摘要 search summary |
| [Sauer, 博士論文 dissertation, Würzburg](https://opus.bibliothek.uni-wuerzburg.de/files/29923/Sauer_Christian_Dissertation.pdf) | 把移動機器人和無線網路放在一起模擬 · Simulates mobile robots and their wireless network together | 延伸 Extends：W11 的斷線是假設的 · W11's outages are assumed | 近期 recent | 搜尋摘要；題目和年份未核對 search summary; title and year not verified |

## 7. 中文與日文 · Chinese and Japanese

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [杨洪玖等，国防科技大学学报 2024（中文 Chinese）](http://journal.nudt.edu.cn/gfkjdxxb/article/html/202404011) | 在路線規劃中加入交通規則、轉彎成本和「熱度」成本，不容易鎖死 · Adds traffic rules, turning costs and "heat" costs to path planning; deadlock is less likely | 相近 Close to：W14 的 N3 · W14's N3 | 近期 recent | 搜尋摘要 search summary |
| [小泉・増山, システム制御情報学会論文誌 23(5), 2010（日文 Japanese）](https://www.jstage.jst.go.jp/article/iscie/23/5/23_5_91/_pdf/-char/ja) | 鎖死後怎麼最快恢復；某些情況是 NP 難題。也指出人工恢復很花時間 · How to recover from deadlock fastest; NP-hard in some cases. Notes that recovery by hand takes long | **支持 Supports**：W10 的「等人來解」 · W10's wait for a person | 經典 classic | 搜尋摘要 search summary |
| [複数台移動ロボットのタスク割当と経路計画の最適化, SCI 2024（日文 Japanese）](https://www.jstage.jst.go.jp/article/sci/SCI24/0/SCI24_520/_pdf/-char/ja) | 同時決定派工和路線；把故障和充電列為未來工作 · Chooses jobs and routes together; lists failures and charging as future work | 支持 Supports：故障仍是待研究的題目 · failures remain open | 近期 recent | 搜尋摘要；作者未核對 search summary; authors not verified |

中文找了 2 次、日文 2 次，沒有找到專門研究「故障車擋路、少多少產量」的論文。Two searches each in Chinese and Japanese found no paper on output lost to failed robots blocking roads.

## W20 需要的 · For the planner comparison

1. **移動規則要一樣。** 緊跟前車是一種獨立的規則（Stern 等人）。至少要有「原本走法」「原本走法＋可緊跟」「規劃方法」三組，否則會把規則的好處算成規劃的好處。**Same movement rule.** Following is a rule of its own (Stern et al.). Compare at least the old route, the old route with following, and the planner; otherwise the rule's gain is credited to the planner.
2. **窗口和重算週期要試幾組。** RHCR 主要用 20 步、每 5 步重算；WHCA* 常見設定是 16 步。建議試 8、16、32，用另一組種子挑選，並報告全部結果。**Try several windows.** RHCR mainly uses 20 steps and replans every 5; 16 is a common WHCA* setting. Test 8, 16 and 32, choose on separate seeds and report all.
3. **不要把 "windowed" 叫做 RHCR。** 依序預約時，順序不好就有機器人找不到路。要換順序重試，並報告「找不到路」的比例。**Do not call "windowed" RHCR.** With reservations in a fixed order some robots find no path. Retry with other orders and report how often no path is found.
4. **目標要接得上。** RHCR 讓機器人一直有事做；窗口內到了取貨點，應該接著規劃到卸貨點。**Plan past the pickup.** RHCR keeps robots busy; when the pickup falls inside the window, plan on towards the drop-off.
5. **取送貨停在車道上要特別說明。** 文獻通常假設到達後馬上有新目標，不停留。這對兩種方法都不利。**State that robots stop in the lane.** The literature usually gives a new goal on arrival with no stop, so our floor is harder for both planners.
6. **PIBT 的保證不能直接套用。** 所見的說明以無向圖為例；單行道和只有一個出口的格子符合條件；站著不動或故障的機器人不在保證之內。**Do not claim PIBT's guarantee.** The text seen covers undirected graphs; one-way roads and single-exit cells are covered, standing or failed robots are not.
7. **知道的事要一樣多。** 故障 30 秒後才會被發現，規劃方法不應該更早知道。**Same knowledge.** A failure is noticed after 30 seconds; planners must not know sooner.
8. **指標：** 每小時完成數、同種子差異、故障造成的損失、停滯時間、找不到路的比例、每步計算時間，以及 2 到 3 種以上的密度。**Measures:** jobs per hour, same-seed differences, loss to failures, time at a standstill, share of plans without a path, computing time per step, over several densities.

來源 Sources：Stern 2019、Silver 2005、Okumura 2019/2022、Li 2021、Okumura & Nagai 2025、[WHCA* 設定的回顧 review of WHCA* settings, 2026](https://arxiv.org/abs/2606.03735)（作者未核對 authors not verified）。第 4、7 點是看我們的程式得到的建議。Points 4 and 7 come from reading our code.

## 必須引用 · Must cite

1. **Stern et al. 2019**：定義和移動規則 · definitions and movement rules
2. **Li et al. 2021 (RHCR)**：持續接單倉庫的標準比較對象 · the standard comparison for warehouses with endless jobs
3. **Okumura et al. 2019/2022 (PIBT)**：W20 的方法 · a method in W20
4. **Silver 2005 (WHCA*)**：W20 的方法 · a method in W20
5. **Müller et al. 2021 (ASIM)**：故障、台數、鎖死策略一起比較，最接近我們 · failures, fleet size and deadlock strategy together; closest to ours
6. **Ma et al. 2017 (MAPD)**：定義我們的取送貨問題 · defines our pickup and delivery problem
7. **Okumura & Tixeuil 2023**：機器人停住並擋路的規劃 · planning for robots that stop and block
8. **Le-Anh & de Koster 2006**：AGV 台數、派工、鎖死的綜述 · survey of AGV fleet size, dispatching and deadlock

已在清單中的 Lienert 等人 2019 也必須引用。Lienert et al. 2019, already listed, is also a must. 備選 Next in line：Wurman 2008、Egbelu & Tanchoco 1984、Reveliotis 2000、Ebben 2001。

## 對我們結論的影響 · Effect on our claims

**2026-12-25 已處理。** 以下保留作為紀錄：「現在」是修改前的句子。**Handled on 2026-12-25.** Kept as a record: "now" shows the text before the change.

| 檔案 File | 現在的句子 Sentence now | 建議 Suggested |
|---|---|---|
| `REPORT.md` 結論 5 conclusion 5 | 「兩種場地都有台數上限，之後越加越少。Both floors have a largest useful fleet, after which output falls.」 | 等 W20 完成再定。先加條件：「在機器人不能緊跟前車、走固定最短路時」。Settle after W20; until then add "when robots take fixed shortest routes and may not follow directly behind each other" |
| `docs/findings/W09-multi-robot.md` 第 2 節 section 2 | 「**約 60 台（每 100 格 15 台）達到高峰，再多就減產。**」 "Output peaks near 60 robots, 15 per 100 cells, then collapses" | 同樣加條件，並引用 Stern 等人的「緊跟」定義。Add the same condition and cite the "following" rule |
| `docs/findings/W09-multi-robot.md` 第 3 節 section 3 | "Traffic control is a requirement, not an optimisation." | 加「在這種移動規則下」。Add "under this movement rule" |
| `docs/findings/W11-observability.md` 限制 Limitations | "Guidance found in the references is near 12 per person per hour" | 改為「約 6 個可接受，12 個是上限」。"about 6 is acceptable and 12 the most that can be managed" |
| `docs/findings/W19-two-way.md` 場地 The floor | "Each road has two lanes in opposite directions; robots keep right." | 加一句：這不是文獻中的「雙向路網」（同一車道可對開）。Add that this is not the "bidirectional path" of the AGV literature, where one lane carries both directions |
| `REPORT.md` 哪些是新的 What is new | "Not found in about 50 searches is only the same trade-off expressed as repair staff for a robot fleet." | 句子可以保留；前面補上 Ebben 2001：AGV 車隊早已用救援車拖走故障車。The sentence can stay; add before it that AGV fleets already towed failed vehicles (Ebben 2001) |

「人數相同時，先移開較好」和「故障代價遠大於停機時間」：沒有找到相反的來源，但都還沒用好的規劃方法驗證，要看 W20。No source was found against "moving first wins with equal staff" or "a failure costs far more than its down time", but neither has been tested with a good planner; W20 decides.
