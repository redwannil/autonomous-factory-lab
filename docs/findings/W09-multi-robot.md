# 任務怎麼派、機器人該放幾台？· Dispatching jobs and sizing the fleet

機器人在 20 × 20 格的單行道場地搬貨，每格只能有一台。每種情境 30 班（種子 0–29），每班 4 小時，數字為各班中位數。所有輸入皆為假設。

Robots carry jobs on a 20 × 20 floor of one-way roads, one robot per cell. 30 four-hour shifts per scenario (seeds 0–29); figures are medians across shifts. Every input is an assumption.

- **D1** 隨機派 · oldest job, random idle robot
- **D2** 派最近的 · oldest job, nearest idle robot
- **D3** 挑最近的配對 · closest pair of any waiting job and idle robot

**鎖死**是一圈機器人互相等待，永遠動不了。第 1、2 節由控制中心讓整圈同時前進一格來解開；第 3 節不解開，只記錄。

A **deadlock** is a ring of robots each waiting for the next, forever. In sections 1 and 2 a controller moves the whole ring on by one cell; section 3 only records it.

## 1. 派工規則 · Dispatch rules (E35)

![等待 Waits](../../results/w9_wait.svg)

20 台，單位為秒。100% 工作量是 D1 在不塞車時剛好忙得過來的量。20 robots, in seconds; 100% load is what D1 could just carry without traffic.

| 工作量 Load | 平均 Mean D1 | D2 | D3 | 最久 Longest D1 | D2 | D3 | D3 平均，不塞車 Mean without traffic |
|---|---|---|---|---|---|---|---|
| 50% | 31 | 11 | 11 | 86 | 54 | 59 | 11 |
| 80% | 36 | 19 | 17 | 118 | 94 | 97 | 15 |
| 95% | 148 | 78 | 24 | 328 | 235 | 181 | 20 |
| 110% | 1,161 | 991 | 36 | 2,063 | 1,825 | 395 | 28 |

- **不忙時，派最近的就夠了。** D2 和 D3 幾乎一樣，比隨機派少等約五到六成。**When quiet, sending the nearest robot is enough**: D2 and D3 are alike and both cut waits by roughly 50–60%.
- **很忙時，D3 才拉開差距。** 95% 工作量下，D3 平均等 24 秒，D2 要 78 秒。這時閒置的機器人很少，D2 沒得挑，D3 還能挑任務。**When busy, only D3 holds up**: 24 seconds against 78 at 95% load. With few idle robots D2 has nothing to choose from, while D3 can still choose among jobs.
- **塞車對接近滿載的系統傷害最大。** 只有約 5% 的時間被堵住，D2 在 95% 工作量下的等待卻從 32 秒變成 78 秒。**Traffic hurts most near capacity**: being blocked about 5% of the time raises D2's mean wait at 95% load from 32 to 78 seconds.
- 110% 時 D1、D2 的任務會越積越多，等待取決於模擬多久。At 110% load D1 and D2 fall ever further behind, so their waits depend on run length.

## 2. 機器人台數 · Fleet size (E36)

![台數 Fleet size](../../results/w9_size.svg)

隨時有 50 個任務在等，每小時完成數。Jobs per hour with 50 jobs always waiting.

| 台數 Robots | 每 100 格 Per 100 cells | D1 | D2 | D3 | D3 每台 Per robot | D3 被堵時間 Time blocked |
|---|---|---|---|---|---|---|
| 10 | 2.5 | 453 | 457 | 640 | 64 | 3% |
| 20 | 5 | 877 | 895 | 1,242 | 62 | 6% |
| 40 | 10 | 1,635 | 1,689 | 2,305 | 58 | 13% |
| 50 | 12.5 | 1,946 | 2,027 | 2,755 | 55 | 17% |
| 60 | 15 | 2,159 | 2,288 | 3,130 | 52 | 21% |
| 70 | 17.5 | 1,758 | 1,906 | 3,114 | 44 | 33% |
| 80 | 20 | 1,028 | 1,097 | 1,938 | 24 | 63% |
| 100 | 25 | 694 | 719 | 1,170 | 12 | 82% |
| 150 | 37.5 | 435 | 456 | 761 | 5 | 92% |

- **在這裡的規則下，約 60 台（每 100 格 15 台）達到高峰，再多就減產。** 這裡的機器人走固定最短路、停在路上裝卸，而且前一格空了才能進。允許緊跟前車並用較好的規劃時，高峰會延後很多，試跑到 260 台還在增加（[全文筆記](../references/fulltext-planning.md)，尚未正式實驗）。 100 台的產量比 30 台還少。**Under the rules used here output peaks near 60 robots, 15 per 100 cells, then collapses**; robots take fixed shortest routes, load on the road and enter a cell only once it is empty. If they may follow each other and plan better, the peak comes much later: in a trial output still rose at 260 (not yet a published experiment): 100 robots deliver less than 30.
- 70 台很不穩定：D3 的 P5–P95 是每小時 2,694–3,377。高峰只能說在 60–70 台附近。Results at 70 vary widely, so the peak is only known to lie around 60–70.
- **派工規則改變高度，沒有明顯改變崩潰的位置。** D3 省下空車路程，產量多約四成，但同樣在 80 台前垮掉。**Dispatch changes the height, not clearly the breaking point.** D3 saves empty travel and delivers about 40% more, but also collapses before 80.
- **D3 的代價是不公平。** 60 台時最久等待約 20 分鐘，D2 約 6 分鐘。偏遠的任務會一直被插隊。**D3's price is fairness**: with 60 robots the longest wait is about 20 minutes against 6 for D2, because far-off jobs keep being passed over.

## 3. 鎖死 · Deadlock

![鎖死 Deadlocks](../../results/w9_locks.svg)

不解開時，30 班中鎖死的班數，括號為鎖死班次的時間中位數（分鐘），任務不斷。Shifts deadlocked out of 30 without release, with median minutes to deadlock among them, always busy.

| 台數 Robots | D1 | D2 | D3 |
|---|---|---|---|
| 5 | 1/30 (168) | 0/30 | 0/30 |
| 10 | 2/30 (140) | 3/30 (207) | 0/30 |
| 15 | 9/30 (98) | 9/30 (50) | 9/30 (123) |
| 20 | 28/30 (65) | 26/30 (83) | 28/30 (60) |
| 25 | 30/30 (35) | 29/30 (43) | 29/30 (26) |
| 30 | 30/30 (19) | 30/30 (16) | 30/30 (14) |
| 40 | 30/30 (5) | 30/30 (11) | 30/30 (6) |

20 台、不同工作量時鎖死的班數。Deadlocked shifts with 20 robots by load.

| 工作量 Load | D1 | D2 | D3 |
|---|---|---|---|
| 50% | 5/30 | 0/30 | 0/30 |
| 80% | 19/30 | 3/30 | 8/30 |
| 95% | 27/30 | 26/30 | 19/30 |
| 110% | 23/30 | 22/30 | 24/30 |

- **沒有解鎖規則，30 台以上每班都鎖死，** 遠早於產量的高峰。在這種移動規則下（前一格空了才能進），交通管理不是最佳化，而是必要條件。**Without release every busy shift with 30 or more robots deadlocks**, long before output would peak. Under this movement rule, where a robot enters a cell only once it is empty, traffic control is a requirement, not an optimisation.
- 連 5 台也曾鎖死一次，所以「台數少」不等於安全。Even five robots deadlocked once, so a small fleet is not proof of safety.
- 任務少時，D2、D3 較少鎖死，因為路上的車比較少。With light work D2 and D3 deadlock less, since fewer robots are travelling.

## 相關研究 · Related work

業界和學界的做法，以及和這裡的差別：[參考文獻 references](../references/W09-W17.md)。What others do and how this differs.

## 限制 · Limitations

- 高峰和鎖死的台數取決於場地、單行道和裝卸時佔住道路的假設，不能套用到其他場地。Peak and deadlock sizes depend on this floor, its one-way roads and handling that blocks the road; they do not transfer.
- 機器人不會繞路，也沒有避免鎖死的規則。真實系統通常兩者都有，會比這裡好。Robots never detour and nothing prevents deadlocks in advance; real systems usually do both and would do better.
- 解鎖每 20 秒檢查一次，並假設整圈能同時移動。Release checks every 20 seconds and assumes a whole ring can move at once.
- D3 沒有等待上限，加上後會較公平，但沒有測試。D3 has no waiting limit; adding one would be fairer but was not tested.
- 沒有故障、充電、加減速或人工介入。No failures, charging, acceleration or human help.
- 任務平均分布在場內，真實倉庫通常有熱點，會更早塞車。Jobs are spread evenly; real hot spots would jam sooner.

## 重現 · Reproduce

    python3 -m experiments.w09_fleet

四核心約 3 分鐘。About 3 minutes on four cores.

[w9_load_shifts.csv](../../results/w9_load_shifts.csv) · [w9_load_summary.csv](../../results/w9_load_summary.csv) · [w9_size_shifts.csv](../../results/w9_size_shifts.csv) · [w9_size_summary.csv](../../results/w9_size_summary.csv) · [w9_locks.csv](../../results/w9_locks.csv) · [EXPERIMENTS.md](../EXPERIMENTS.md)
