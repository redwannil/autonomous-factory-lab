# 文獻缺漏檢查：維修、充電、瓶頸、故障擋路 · Literature gaps: staffing, charging, bottlenecks, blocked roads

> **更正（2026-12-25）：** 之後讀了許多論文的全文或部分全文，下文有些句子因此不正確。以各檔的「更正」表為準：[規劃](fulltext-planning.md)、[故障](fulltext-failures.md)、[可靠度](fulltext-reliability.md)、[更新](fulltext-updates.md)。**Correction:** many papers have since been read in full or in part, and some sentences below turned out wrong. The tables of corrections in those four files take precedence.

查詢日 2026-12-25，共 35 次搜尋。試開 5 個網站（Nottingham、FHWA、SAGE、arXiv、CORE），全部打不開，所以**沒有讀過任何全文**。「摘要」指搜尋結果中有引用原文摘要；「搜尋摘要」指只看到搜尋工具的整理。引用數字前請先讀原文。

Searched 2026-12-25, 35 searches. Five sites were tried (Nottingham, FHWA, SAGE, arXiv, CORE) and none opened, so **no full text was read**. "Abstract" means the search result quoted the abstract; "search summary" means only the search tool's summary was seen. Read the original before citing a number.

## 1. 缺漏總評 · What was missing

1. **道路交通的「先清車道」研究完全沒有引用。** 那裡早就在研究先移開、派幾組人、能少多少延誤。**Road traffic research on clearing the lane first was missing entirely.** It has long studied moving vehicles first, crew numbers and delay saved.
2. **AGV 與維修排隊的經典綜述都沒有。** 審稿人會先找這幾篇。**The classic AGV and machine-repair surveys were missing**; reviewers look for them first.
3. **鐵路與晶圓廠天車的故障車研究沒有。** 兩者都是「一台停住，後面全停」。**Failed vehicles in rail and in chip-fab overhead transport were missing**; in both, one stopped vehicle holds up those behind.
4. **德文研究很相關，但沒查過。** 中文、日文和台灣論文這次仍沒找到直接對應的。**German work is close to ours and had not been searched.** Nothing directly matching turned up in Chinese, Japanese or Taiwanese theses.
5. **仍然沒找到「先清路抵得上幾位維修人員」的數字。** 這不證明沒人做過。**A figure for how many repairers clearing first is worth was still not found**, which does not prove that none exists.

## 2. 各主題的新來源 · New sources by topic

### 2.1 先移開還是原地修：道路 · Move first or repair on site: roads

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [FHWA, Traffic Incident Management Quick Clearance Laws, FHWA-HOP-09-005](https://ops.fhwa.dot.gov/publications/fhwahop09005/index.htm) | 美國約一半的州要求輕微事故先把車移出車道。它引用 Smith 等人 2003：三線道擋住一線，容量少 63%；擋住兩線，少 77%。路肩上的車也會降低容量。About half of US states require vehicles in minor crashes to leave the lanes first. It cites Smith et al. 2003: blocking one of three lanes cuts capacity 63%, two lanes 77%. Vehicles on the shoulder still reduce capacity. | **已經有人做 Already does it**：「先移開」是法規與標準做法。容量損失大於被擋的比例，支持我們「擋路比停機貴」。**也有衝突**：我們假設移開後完全沒有影響，路肩的結果說不一定。Moving first is law and standard practice. Capacity falls by more than the share blocked, as in our results. **One conflict**: we assume a moved robot costs nothing more; the shoulder result says otherwise. | 業界 industry | 搜尋摘要，含原文片段 search summary with quotes |
| [Hall, Incident dispatching, clearance and delay, Transportation Research Part A, 2002](https://ideas.repec.org/a/eee/transa/v36y2002i1p1-16.html) | 該派現在最近的處理小組，還是等更近的一組空出來？等待會增加不確定性與延誤。Send the closest free crew now, or wait for a closer one? Waiting adds uncertainty and delay. | 方法 Method：同時看小組派遣、清除時間和車流延誤。我們的人員先到先修。Joins crew dispatch, clearance time and traffic delay. Our crew works first come, first served. | 經典 classic | 摘要 abstract |
| [Yin, tow-truck allocation, Networks and Spatial Economics, 2006](https://ideas.repec.org/a/kap/netspa/v6y2006i3p221-234.html) | 把拖車分配到各路段，讓最壞情況的總行車時間最小。Assigns tow trucks to road sections to minimise the worst total travel time. | **接近 Close to ours**：直接連結拖車數量分配與車流。Ties tow resources directly to traffic flow. | 經典 classic | 摘要 abstract |
| [A Comprehensive Mixed-Integer Programming Model to Optimize the Performance of Freeway Service Patrol Programs, University of Maryland dissertation](https://drum.lib.umd.edu/handle/1903/21116) | 一起決定巡邏路段、拖車台數和分配，在延誤與成本間取捨。作者與年份未看到。Chooses patrol sections, number of trucks and allocation together, trading delay against cost. Author and year not seen. | **部分已經做過 Partly does it already**：「多一組人值多少延誤」是它的核心題目，而且算了成本，我們沒有。What one more crew is worth in delay is its core question, and it counts cost; we do not. | 方法 method | 摘要 abstract |
| [Skabardonis, Petty, Varaiya & Bertini, Freeway Service Patrol evaluation, Los Angeles, 1998](https://econpapers.repec.org/RePEc:cdl:itsrrp:qt3920p806) | 用現場資料估計巡邏拖車的效益。另一來源說：事件縮短約 15 分鐘時，效益成本比超過 5。Field data on the benefit of patrol tow trucks. Another source reports a benefit-cost ratio above 5 for incidents about 15 minutes shorter. | 支持 Supports：清得快很值得，而且是真實資料，我們沒有。Faster clearing pays, with real data, which we lack. | 經典 classic | 搜尋摘要 search summary |
| [Li, Pereira & Ben-Akiva, Overview of traffic incident duration analysis and prediction, 2018](https://link.springer.com/article/10.1186/s12544-018-0300-1) | 回顧事件持續時間的資料與模型。Reviews data and models for how long incidents last. | 方法 Method：清除時間是隨機分布。我們固定 1 分鐘與 10 分鐘。Clearing times are random; ours are fixed at 1 and 10 minutes. | 綜述 survey | 摘要 abstract |

### 2.2 先移開還是原地修：AGV、倉庫、天車 · AGVs, warehouses, overhead transport

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [Nottingham repository 22725067](https://nottingham-repository.worktribe.com/OutputFile/22725067)（題名與作者未確認 title and authors not confirmed） | 模擬派車把故障 AGV 拖到維修站，並有避免互卡的規則。每 20 天定期保養時產量最好。Simulates a vehicle that tows a failed AGV to the repair site, with rules against deadlock. Servicing every 20 days gave the best output. | **已經有「拖走」的流程 Already models towing**，含拖車路程；我們沒有。摘要沒看到和原地修理比較。Includes the tow's trip, which we lack. No comparison with on-site repair was seen. | 近期 recent | 搜尋摘要 search summary |
| [Müller, Ulrich, Reggelin & Zadek, Einfluss von Störungen auf den Umgang mit Deadlocks, ASIM 2021（德文 German）](https://www.researchgate.net/publication/354697532_Einfluss_von_Storungen_auf_den_Umgang_mit_Deadlocks_in_einem_fahrerlosen_Transportsystem) | 故障與互卡一起模擬。可用率對產量的影響大於修理時間；故障多時，預防互卡比事後解開好。Simulates failures and deadlock together. Availability affects output more than repair time does; with frequent failures, preventing deadlock beats releasing it. | **可能有衝突 May conflict**：我們說擋路多久最重要。也質疑我們「事後解開」的規則。需先讀原文。We say the time a robot blocks the road matters most. It also questions our release-afterwards rule. Read it first. | 近期 recent | 搜尋摘要；第二次搜尋只確認書目，沒確認結果 search summary; a second search confirmed the citation, not the findings |
| [Lienert, Methodik zur simulationsbasierten Durchsatzanalyse FTF-basierter Kommissioniersysteme, TUM 博士論文 dissertation, 2021（德文 German）](https://mediatum.ub.tum.de/1577706) | 倉庫車隊的產量模擬方法，也談車輛故障時的處理。它說規劃時通常忽略車輛可用率。A method for simulating fleet output, including what to do when a vehicle fails. It says planning usually ignores vehicle availability. | **方法最接近 Closest method**。作者就是 2019 年那篇故障處理論文的作者。By the author of the 2019 failure-handling paper already in our list. | 方法 method | 搜尋摘要 search summary |
| [Li, Pogromsky, Adriaansen & Udding, Collision and deadlock avoidance with a fault-tolerance capability, 2016](https://journals.sagepub.com/doi/10.5772/62685) | 單一環路上，一台故障可能擋住整個系統。控制規則考慮故障車占住的區域。On a single loop one breakdown can block everything. Its control rules allow for zones held by a broken vehicle. | 支持 Supports，並延伸 and extends：預防互卡時就考慮故障車。Allows for failed vehicles while preventing deadlock. | 近期 recent | 搜尋摘要 search summary |
| [When Agents Break Down in Multiagent Path Finding, 2025](https://arxiv.org/abs/2508.03777v1) | 機器人會暫停一段時間，不重排全部路線，只在附近調整。Robots pause for a time; nearby ones adjust instead of replanning everything. | **方法 Method**：可和我們的 N2、N3 比較。只談暫停，沒看到移開或人力。Could be compared with our N2 and N3. Only pauses; no removal or staff seen. | 近期 recent | 摘要 abstract |
| [Li et al., Scalable Rail Planning and Replanning: Winning the 2020 Flatland Challenge, ICAPS 2021](https://people.eng.unimelb.edu.au/pstuckey/papers/flatland.pdf) | 格子鐵路，列車隨機故障一段時間；只重排受影響的車。Grid railway with random temporary failures; only affected trains are replanned. | 方法 Method：現成的公開比較題目，含故障。A public benchmark that already includes failures. | 近期 recent | 搜尋摘要 search summary |
| [KAIST 碩士論文 master's thesis, Network risk-adaptive abnormality response policy for OHT vehicle, 2024](https://dspace.kaist.ac.kr/handle/10203/321468) | 天車停住會擋住其他車。依停在哪裡決定處理方式。A stopped overhead vehicle holds up others; the response depends on where it stops. | **延伸 Extends**：我們所有位置都用同一種處理。We treat every location the same. | 近期 recent | 摘要 abstract |
| [Im & Jang, risk-aware dispatching, Winter Simulation Conference 2025](https://www.informs-sim.org/wsc25papers/micsea111.pdf) | 狀況差的車不派到繁忙路段；50 台天車的模擬。Keeps vehicles in poor health away from busy sections; 50 overhead vehicles. | 延伸 Extends：在故障前就避免擋路。Avoids blocking before the failure. | 近期 recent | 搜尋摘要 search summary |
| [Congestion-aware dynamic routing in automated material handling systems, Georgia Tech](https://core.ac.uk/download/4684606.pdf) | 會看塞車的路線比固定路線更快從故障恢復。連結與內容的對應未完全確認。Routes that react to traffic recover from a breakdown faster than fixed ones. The match of link and content is not fully confirmed. | 支持 Supports W14：N3 比 N1 好。N3 beats N1. | 方法 method | 搜尋摘要 search summary |
| [BVL 17237, FTS-Selbststeuerung 結案報告 final report, 2013（德文 German）](https://www.bvl.de/files/1951/2125/2131/2133/17237_Schlussbericht_FTS-Selbststeuerung_20131002.pdf) | 比較集中與分散控制；其中一個情境是故障車擋住所在路段。Compares central and decentral control; in one scenario a failed vehicle blocks its section. | 支持 Supports：擋路早已是測試情境。Blocking was already a test case. | 業界 industry | 搜尋摘要 search summary |

### 2.3 先移開還是原地修：鐵路與自駕計程車 · Rail and robotaxis

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [Zhu et al., Collaborative optimization of rescue operation and timetable rescheduling under metro train failure, 2023](https://worldtransitresearch.info/research/10146) | 救援和改點一起規劃：滯留乘客少 28.6%，救援時間多 5%。Plans rescue and timetable together: 28.6% fewer stranded passengers for a 5% longer rescue. | **修正我們的想法 Qualifies ours**：清得最快不一定最好，要和其他車的路線一起看。The fastest clearing is not always best; it depends on what the others do. | 近期 recent | 摘要 abstract |
| [Train Rescheduling for a Metro Line Under Train Rescue Operation, TU Dresden 等](https://fis.tu-dresden.de/portal/en/publications/train-rescheduling-for-a-metro-line-under-train-rescue-operation(a386c368-b21c-42da-a855-87beeed08b21).html) | 後車把故障列車推走，分五個階段。The next train pushes the failed one away, in five stages. | **已經做過 Already does it**：先推走是標準做法，而且由其他車輛來推，不需要多派人到場。Pushing it away is standard, and another vehicle does it. | 近期 recent | 摘要 abstract |
| [Metro Service Delay Recovery: Comparison of Strategies and Constraints Across Systems](https://trid.trb.org/view/778640) | 比較六家地鐵的恢復方式；用哪種要看延誤類型。Compares recovery in six metros; the choice depends on the kind of delay. | 修正 Qualifies：沒有一種做法永遠最好。No single way is always best. | 經典 classic | 搜尋摘要 search summary |
| [Analyse und Simulation von Entstörungsstrategien bei der Automatisierung …（德文博士論文 German dissertation）](https://d-nb.info/960455620/34) | 用模擬比較地鐵自動化後的排除故障策略。Simulates fault-clearing strategies for automated metros. | **很可能相關 Probably close**：無人車輛加現場排障人員。Driverless vehicles plus people who clear faults. | 經典 classic | 搜尋摘要；作者據稱為 Zastrow，另外 2 次搜尋沒找到 search summary; author given as Zastrow; not found again in 2 more searches |
| [TechCrunch, Waymo roadside assistance, 2026](https://techcrunch.com/2026/03/25/waymo-robotaxi-roadside-assistance-emergency-first-responders) | 約 70 人同時監看約 3,000 台車；停住的車有時靠警消移開。About 70 people watch some 3,000 vehicles at a time; stuck ones are sometimes moved by police or firefighters. | 延伸 Extends W1、W12：真實的人車比，但那是遠端監看，不是維修。A real staffing ratio, for remote watching, not repair. | 業界 industry | 搜尋摘要 search summary |
| [TechCrunch, Cruise robotaxis blocked traffic, 2022](https://techcrunch.com/2022/06/30/cruise-robotaxis-blocked-traffic-for-hours-on-this-san-francisco-street/) | 約 60 台車同時失去連線 90 分鐘，至少十幾台停在一個路口。Nearly 60 vehicles lost contact for 90 minutes and at least a dozen stopped at one crossing. | 支持 Supports W16：整區斷線是真實事件。但 W16 沒有地圖，沒算到擋路。Area outages are real. W16 has no map, so it leaves out the blocking. | 業界 industry | 搜尋摘要 search summary |

### 2.4 AGV 綜述與問題互相影響 · AGV surveys and interacting failures

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [Vis, Survey of research in the design and control of AGV systems, 2006](https://ideas.repec.org/r/eee/ejores/v170y2006i3p677-709.html) | 回顧 AGV 的設計與控制。多數模型適合工廠，不太適合大型系統。Reviews AGV design and control. Most models suit factories better than large systems. | 背景，必引 Background, must cite | 經典綜述 classic survey | 摘要 abstract |
| [Le-Anh & De Koster, A review of design and control of AGV systems, 2006](https://ideas.repec.org/a/eee/ejores/v171y2006i1p1-23.html) | 路網、台數、派工、電池、路線和鎖死。Road layout, fleet size, dispatch, batteries, routing and deadlock. | 背景，必引 Background, must cite：涵蓋我們多數題目。看到的摘要沒有列出故障。Covers most of our topics; the abstract seen does not list failures. | 經典綜述 classic survey | 摘要 abstract |
| [De Ryck, Versteyhe & Debrouwere, AGV systems, state-of-the-art control algorithms, 2020](https://lirias.kuleuven.be/2348226) | 把控制分成五項工作；趨勢是由車輛自己決定。Splits control into five tasks; the trend is towards vehicles deciding for themselves. | 背景 Background：我們是集中控制。Ours is central. | 綜述 survey | 摘要 abstract |
| Fragapane et al., Planning and control of autonomous mobile robots for intralogistics, EJOR 294(2), 405–426, 2021 | 自走機器人的規劃與控制綜述。Review of planning and control for mobile robots. | 背景，必引 Background, must cite | 綜述 survey | 只看到書目 citation only |
| [Olaizola-Arregui, Mediavilla & Onieva, Automated Disruption Management in Intralogistic Systems, IEEE Access, 2025](https://ieeexplore.ieee.org/document/11030584/) | 檢視 2018–2024 年 1,406 篇。很少研究同時處理多種干擾。Screens 1,406 papers from 2018–2024. Few handle several disruptions at once. | **支持 Supports W16**：這是我們題目少見的最好證據，比「8 次搜尋沒找到」有力。The best evidence that our question is rare, stronger than "not found in 8 searches". | 綜述 survey | 摘要 abstract |

### 2.5 維修人力 · Repair staffing

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [Stecke & Aronson, Review of operator/machine interference models, 1985](https://informahealthcare.com/doi/abs/10.1080/00207548508904696) | 一個人顧多台機器時，機器互相等待的模型與分類。Models of machines waiting for one another when a person tends several. | **已經做過 Already does it**：W1 就是這個問題。W1 is this problem. | 經典綜述 classic survey | 摘要 abstract |
| [Haque & Armstrong, A survey of the machine interference problem, 2007](https://iaorifors.com/paper/61470) | 更新 1985 年的綜述，轉向隨機模型與排隊方法。Updates the 1985 review; more random models and queueing methods. | 同上。W15＋W16 已列出這篇，但只有題名，缺作者與年份。Same. Listed under W15+W16 by title only, without authors or year. | 經典綜述 classic survey | 摘要 abstract |

### 2.6 充電與電池老化 · Charging and ageing

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [McHaney, Modelling battery constraints in discrete event AGV simulations, 1995](https://informahealthcare.com/doi/abs/10.1080/00207549508904859) | AGV 模擬常忽略電池，並提供幾種納入的方法。AGV simulations often leave out batteries; gives several ways to include them. | 方法 Method：W2 的源頭文獻。The starting point for W2. | 經典 classic | 摘要 abstract |

這次沒找到直接談 AGV 車隊電池老化如何影響產量的來源。只做了 1 次涵蓋老化的搜尋，**這個缺口仍在**。No source tying battery ageing in an AGV fleet to output was found. Only 1 search covered ageing, so **this gap is still open**.

### 2.7 產線瓶頸 · Bottlenecks

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [Kuo, Lim & Meerkov, Bottlenecks in serial production lines: a system-theoretic approach, 1996](https://emis.muni.cz/journals/HOA/MPE/Volume2_3/276.html) | 瓶頸是「改善它，整體產量增加最多」的機台，可從堵住與缺料的時間找出來。The bottleneck is the machine whose improvement raises output most; it shows in blocked and starved times. | **已經做過 Already does it**：W3 的「改善哪一站才有用」就是這個定義。W3's "where improvement pays" is this definition. | 經典 classic | 摘要 abstract |
| [Chiang, Kuo & Meerkov, c-bottlenecks in serial production lines, 2001](https://emis.muni.cz/journals/HOA/MPE/Volume7_6/578.html) | 把上面的定義推廣到其他產線。Extends that definition to other lines. | 方法 Method：W12 的「下一份資源加什麼」也是同樣想法。W12's "what to add next" is the same idea. | 經典 classic | 搜尋摘要 search summary |

### 2.8 中文、日文與台灣論文 · Chinese, Japanese and Taiwanese sources

| 來源 Source | 內容 What it shows | 和我們的關係 Relation to ours | 類型 Kind | 讀到 Read |
|---|---|---|---|---|
| [雲林科技大學碩士論文，考慮避免鎖死和最短路徑下無人搬運車路徑的決策](https://ndltd.ncl.edu.tw/cgi-bin/gs32/gsweb.cgi/login?o=dnclcdr&s=id%3D%22098YUNT5031062%22.&searchmode=basic) | 找最短又不會鎖死的路線。Shortest routes that avoid deadlock. | 背景 Background：沒看到故障車。No failed vehicles seen. | 論文 thesis | 搜尋摘要 search summary |
| [清華大學（新竹）碩士論文，機器學習於無人搬運車系統之派車應用](https://www.airitilibrary.com/Article/Detail/U0016-1803201914440688) | 派車學習，加上考慮未來壅塞的路線。Learned dispatch plus routes that expect congestion. | 背景 Background：接近我們的 N3。Close to our N3. | 論文 thesis | 搜尋摘要 search summary |
| [JSME 期刊 journal, Ser. C, 38(4), 818, 1995](https://www.jstage.jst.go.jp/article/jsmec1993/38/4/38_4_818/_article/-char/ja) | AGV 延誤後重新排定路線。題名與作者未記錄。Reschedules AGV routes after a delay. Title and authors not recorded. | 背景 Background：談延誤，不是故障擋路。About delay, not blocking. | 經典 classic | 摘要 abstract |

中文 3 次、日文 1 次搜尋，沒有一篇直接談「先移開還是原地修」。這可能是搜尋工具對這些語言較弱，應在台灣碩博士論文網、CNKI 和 CiNii 直接再查。Three searches in Chinese and one in Japanese found nothing on moving first or repairing on site. The search tool may be weak in these languages; search the Taiwanese thesis site, CNKI and CiNii directly.

### 2.9 未確認，先不要引用 · Not verified, do not cite yet

| 來源 Source | 情況 Status |
|---|---|
| Palm, 1947（機器互相等待的早期研究 early machine interference work） | 搜尋沒找到。not verified |
| Goolsby, 1971（事故降低道路容量 capacity lost to incidents） | 搜尋沒找到；改引 FHWA。not verified; cite FHWA instead |
| Ganesharajah et al., 1998（AGV 製造系統綜述 AGV manufacturing survey） | [可能的連結 possible link](https://link.springer.com/article/10.1023/A:1018936219150) 有出現，但沒有題名。link appeared without a title; not verified |
| Kabir & Suzuki（AGV 電池管理 battery management） | 只知道別篇有引用它。only known as cited by others; not verified |
| Dallery & Gershwin；Subramaniyan（產線與瓶頸綜述 line and bottleneck reviews） | 搜尋沒找到。not verified |
| 礦場、港口和隧道的「拖走或原地修」模擬 tow-or-repair studies for mines, ports and tunnels | 各 1 次左右的搜尋沒找到。about one search each, nothing found |

## 3. 必須引用 · Must cite

論文題目為「先移開還是原地修」時，依重要性排列。For a paper on "move first versus repair on site", most important first.

1. **Lienert, Stigler & Fottner, 2019**（已在清單 already listed）：同樣用模擬比較倉庫車輛故障的處理方式，最接近我們。The closest: simulated ways to handle failed warehouse vehicles.
2. **Yan, Dunnett & Jackson, 2018**（已在清單 already listed）：已經把「拖走再修」放進 AGV 維修模型。Already puts tow-then-repair in an AGV maintenance model.
3. **FHWA-HOP-09-005**：道路上「先移開」已是法規，並有容量損失數字。Moving first is already law on roads, with capacity figures.
4. **Hall, 2002**：處理小組、清除時間與延誤的基礎模型。The basic model of crews, clearing time and delay.
5. **Yin, 2006**：拖車資源怎麼分配才能減少塞車，最接近「多一組人值多少」。How to place tow trucks against congestion; nearest to "what is one more crew worth".
6. **Haque & Armstrong, 2007**（連同 with Stecke & Aronson, 1985）：共用維修人力的理論。The theory of a shared repair crew.
7. **Le-Anh & De Koster, 2006**（連同 with Vis, 2006）：AGV 領域的共同起點。The common starting point for AGV work.
8. **When Agents Break Down in Multiagent Path Finding, 2025**：審稿人會問，更好的繞路是否讓先移開變得不必要。Reviewers will ask whether better detours make moving first unnecessary.

## 4. 對我們結論的影響 · Effect on our claims

**2026-12-25 已處理。** 以下保留作為紀錄：「現在」是修改前的句子。**Handled on 2026-12-25.** Kept as a record: "now" shows the text before the change.

**1. 「至少」要改成「大約」 · "At least" should be "about"**

- 檔案 File：`REPORT.md`，第 3 節 section 3
- 現在 Now：「先清路至少抵得上多一個人。」 "Clearing the road first is worth at least one extra person."
- 問題 Problem：單行道避塞車時，差距是 -3 到 +5，誤差最大 ±36，所以「至少」沒有證明；而且只測了 1 人對 2 人、兩個場地。On the one-way floor with N3 the differences are -3 to +5 with margins up to ±36, so "at least" is not shown, and only one person against two was tested, on two floors.
- 建議 Suggested：「在測過的兩個場地，1 人先清路和 2 人原地修理相比，結果較好或分不出高下；前提是移開只要 1 分鐘。」 "On the two floors tested, one person clearing first did better than two repairing on site, or no clear difference was found, given that moving a robot takes one minute."

**2. 新意的說法太強 · The novelty claim is too strong**

- 檔案 File：`REPORT.md`，「哪些是新的？」 "What is new?"
- 現在 Now："Not found elsewhere: the size of one trade-off, how much repair staff clearing the road is worth."
- 問題 Problem：道路研究早已一起計算拖車組數、清除時間與延誤。Road research has long weighed tow crews, clearing time and delay together.
- 建議 Suggested：「道路交通早已研究清除速度與拖車數量的取捨。我們沒找到的，是在機器人車隊中把先移開換算成維修人力。」 "Road traffic research already weighs clearing speed against the number of tow crews. What we did not find is moving first expressed as repair staff in a robot fleet." 搜尋次數也要更新 Update the search count too.

**3. 「都比較好」要說明原因 · Explain why it always wins**

- 檔案 File：`REPORT.md`，第 3 節 section 3
- 現在 Now："With equal staff, moving a failed robot off the road first always beat repairing it on site"
- 問題 Problem：模型讓擋路時間從到場 2 分鐘加修理 10 分鐘，變成 2 分鐘加 1 分鐘，而且一定成功。36 次全勝有一部分是假設帶來的。The model cuts blocking from 2 + 10 minutes to 2 + 1, and moving never fails. Part of the 36 wins comes from that assumption.
- 建議 Suggested：句尾加上「假設移開只要 1 分鐘、一定成功，且移開後不再影響交通」。Add "assuming a move takes 1 minute, always works and has no further effect on traffic".

**4. W12＋W14 的「差別」段落 · The "What is different here" paragraph for W12+W14**

- 檔案 File：`docs/references/W09-W17.md`
- 現在 Now："Weighing both against one more person was not found in about 14 searches, but that is a comparison, not a new method."
- 建議 Suggested：句子仍成立，但要補上道路、鐵路和天車都已有相近研究。The sentence still holds; add that roads, rail and overhead transport have close work.

**5. W16 可以說得更有根據 · W16 can rest on better evidence**

- 檔案 File：`docs/references/W09-W17.md`，W15＋W16
- 現在 Now："Thirteen robot problems in one model of 1,000 robots, alone and together, was not found in 8 searches."
- 建議 Suggested：加上 Olaizola-Arregui 等人 2025 的綜述：很少研究同時處理多種干擾。Add the 2025 review: few studies handle several disruptions at once.

**6. 限制要補一項 · One more limitation**

- 檔案 File：`docs/findings/W12-production-readiness.md`、`docs/findings/W14-detour.md`
- 補充 Add：移開的機器人不再影響交通；但道路研究發現，停在路肩的車仍會降低容量。Moved robots no longer affect traffic, yet road studies find that vehicles on the shoulder still reduce capacity.

**不用改的 · No change needed**：W1、W3 已說明「大致沒有新意」，補上經典文獻即可。W2 沒找到推翻它的來源。W1 and W3 already say that they are mostly not new; adding the classics is enough. Nothing found overturns W2.
