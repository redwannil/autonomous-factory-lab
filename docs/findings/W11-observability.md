# 多久回報一次，才能及時發現問題？· How often must robots report?

W10 假設互卡一發生，系統 20 秒內就會知道。這裡改成只能靠機器人的定期回報，而且回報可能遺失。所有輸入皆為假設。

W10 assumed a jam is known within 20 seconds. Here the control room has only regular reports, some of them lost. Every input is an assumption.

## 1. 機器人停擺 · Silent robots (E43)

連續幾次沒收到回報就發警報。1,000 台，遺失 5%。「零星」是一筆一筆掉；「斷線」是一段時間全部收不到，平均遺失率相同。

An alarm is raised after several missing reports in a row. 1,000 robots, 5% lost, either one by one or in outages with the same average share.

![停擺警報 Silence alarms](../../results/w11_silence.svg)

| 間隔 × 連續幾次 Interval × misses | 發現時間 中位數/P95（秒）Delay median/P95 (零星 single) | 每小時回報 Reports/h | 每小時誤報 False alarms/h：零星 single | 斷線 10 秒 outages 10 s | 斷線 60 秒 60 s | 斷線 300 秒 300 s |
|---|---|---|---|---|---|---|
| 2 秒 × 3 | 5 / 6 | 1,800,000 | 214 | 10,905 | 2,758 | 590 |
| 2 秒 × 5 | 9 / 10 | 1,800,000 | 0.5 | 7,326 | 2,580 | 582 |
| 10 秒 × 3 | 25 / 29 | 360,000 | 43 | 1,621 | 1,975 | 552 |
| 10 秒 × 5 | 45 / 50 | 360,000 | 0.1 | 236 | 1,417 | 516 |
| 30 秒 × 3 | 74 / 88 | 120,000 | 14 | 45 | 871 | 467 |
| 30 秒 × 5 | 134 / 148 | 120,000 | <0.1 | 0.4 | 326 | 382 |
| 60 秒 × 3 | 148 / 177 | 60,000 | 7.1 | 7.6 | 270 | 363 |
| 60 秒 × 5 | 268 / 297 | 60,000 | <0.1 | <0.1 | 39 | 244 |

圖中真的警報比例，假設每小時有 60 台真的停擺（W1 的失敗率）。The chart assumes 60 real stops an hour, W1's failure rate.

- **平均遺失率不夠用，要看怎麼掉。** 同樣遺失 5%、10 秒回報、連續 5 次，零星時幾乎沒有誤報，斷線 60 秒時每小時約 1,400 次。**An average loss rate is not enough.** At the same 5%, 10-second reports and five misses give almost no false alarms with single losses and about 1,400 an hour with 60-second outages.
- **回報更頻繁解決不了斷線。** 重點是等待時間要比斷線長，代價是較晚發現：60 秒 × 5 次把誤報降到約 39 次，但中位數要 4.5 分鐘才發現。**Reporting more often does not fix outages.** What helps is waiting longer than they last: 60 seconds × 5 cuts false alarms to about 39, but takes a median 4.5 minutes to notice a stop.
- 斷線長達 300 秒時，測過的設定都壓不住誤報。這時機器人其實「失聯」了，只靠回報無法和停擺區分。With 300-second outages no tested setting keeps false alarms low; from reports alone, a lost link looks just like a stopped robot.

## 2. 互卡 · Jams (E44)

行進中的機器人位置多久沒變就發警報。40 台、10 秒回報、斷線遺失 5%、人員 2 分鐘到場，30 班中位數。

An alarm is raised when a travelling robot has not moved for a set time. 40 robots, 10-second reports, 5% lost in outages, help within 2 minutes, medians of 30 shifts.

![互卡時間 Time jammed](../../results/w11_jam.svg)

| 門檻 Threshold | 發現時間（秒）Delay | 每小時警報 Alarms/h | 真的比例 Real | 有互卡在等人的時間 Time jammed | 每小時完成（P5–P95）Jobs/h |
|---|---|---|---|---|---|
| 立刻知道 Known at once | — | — | — | 7% | 1,486 (1,459–1,511) |
| 20 秒 | 8 | 66 | 67% | 9% | 1,486 (1,459–1,533) |
| 30 秒 | 20 | 65 | 82% | 10% | 1,486 (1,461–1,532) |
| 60 秒 | 37 | 114 | 90% | 20% | 1,474 (1,390–1,515) |
| 120 秒 | 67 | 239 | 90% | 51% | 1,364 (1,006–1,516) |

- **門檻 20–30 秒最划算。** 產量和立刻知道幾乎一樣；拉長到 120 秒，產量中位數少約 8%，最差的班次少約三成。**A threshold of 20–30 seconds works best**: output matches instant knowledge, while 120 seconds costs about 8% at the median and about 30% in the worst shifts.
- **門檻太長，警報反而更多。** 互卡沒處理時，後面會排更多機器人，每台都會發警報。**Long thresholds raise more alarms, not fewer**, because an untreated jam gathers a queue and every robot in it raises one.
- **警報數遠多於互卡數。** 30 秒門檻下，每小時約 65 個警報，對應約 3 圈互卡。實務上需要合併同一起事件的警報。**Alarms far outnumber jams**: about 65 an hour for about 3 rings, so alarms from one incident need grouping.

回報間隔，門檻固定 60 秒。Reporting interval, threshold fixed at 60 seconds.

| 間隔 Interval | 發現時間（秒）Delay | 每小時警報 Alarms/h | 真的比例 Real | 有互卡在等人的時間 Time jammed | 每小時完成（P5–P95）Jobs/h |
|---|---|---|---|---|---|
| 2 秒 | 39 | 85 | 88% | 15% | 1,482 (1,372–1,515) |
| 10 秒 | 37 | 114 | 90% | 20% | 1,474 (1,390–1,515) |
| 30 秒 | 47 | 86 | 89% | 17% | 1,478 (1,356–1,516) |
| 60 秒 | 54 | 79 | 88% | 19% | 1,479 (1,367–1,516) |

- **門檻比回報頻率重要。** 門檻固定時，2 秒和 60 秒回報的結果差不多。間隔的作用是限制門檻能設多短：至少要收到兩次回報，才知道有沒有動。**The threshold matters more than the interval.** At a fixed threshold, reporting every 2 or 60 seconds gives similar results. The interval limits how short a threshold can be, since it takes two reports to see that a robot has not moved.
- **遺失率在這裡影響不大。** 門檻 60 秒時，0% 到 20%、零星或斷線，每小時完成數的中位數都在 1,472–1,480 之間。漏掉回報只會晚一點發現，而且互卡時通常有好幾台一起發警報。**Loss hardly matters here**: from 0 to 20%, single or in outages, median output stays within 1,472–1,480 an hour. A lost report only delays an alarm, and several robots usually raise one for the same jam.

## 3. 機器人台數 · Fleet size

![真的警報 Real alarms](../../results/w11_true.svg)

| 台數 Robots | 門檻 Threshold | 每小時警報 Alarms/h | 其中誤報 False/h | 有互卡在等人的時間 Time jammed |
|---|---|---|---|---|
| 20 | 30 秒 | 0.0 | 0.0 | 0% |
| 20 | 120 秒 | 0.0 | 0.0 | 0% |
| 30 | 30 秒 | 6.7 | 0.4 | 2% |
| 30 | 120 秒 | 6.3 | 0.3 | 4% |
| 40 | 30 秒 | 64.6 | 13.9 | 10% |
| 40 | 120 秒 | 238.9 | 23.9 | 51% |
| 60 | 30 秒 | 1,591.7 | 418.0 | 68% |
| 60 | 120 秒 | 768.1 | 89.9 | 76% |

- 30 台以下，門檻怎麼設差別都不大。Up to 30 robots the threshold makes little difference.
- **60 台時，觀測救不了交通問題。** 一小時上千個警報，大部分時間仍有互卡。W10 的結論不變：這時需要的是共享交通資訊。**At 60 robots monitoring cannot fix traffic**: over a thousand alarms an hour at a 30-second threshold, and still jammed most of the time. As in W10, the answer there is shared traffic data.
- 人員要 10 分鐘才到場時，門檻怎麼設都看不出明顯差別，因為等人的時間遠超過發現的時間。When help takes 10 minutes the threshold makes no clear difference: waiting for people outweighs noticing.

## 相關研究 · Related work

業界和學界的做法，以及和這裡的差別：[參考文獻 references](../references/W09-W17.md)。What others do and how this differs.

## 限制 · Limitations

- 最佳門檻只適用於這個場地、速度和人員到場時間。The best threshold belongs to this floor, speed and help time.
- 互卡的設定是一次改一項，沒有測所有組合。Jam settings were varied one at a time, not in every combination.
- 人力沒有上限，誤報不會拖慢救援，實際會更糟。People are unlimited, so false alarms never slow real help; in practice they would.
- 回報只會遺失，沒有延遲、錯誤或時鐘誤差。Reports are lost but never late, wrong or mistimed.
- 每台的斷線互相獨立。真實的死角會讓同一區的機器人同時失聯。Outages are independent; a real dead zone would silence neighbours together.
- 警報沒有合併。警報管理標準的說明是每人每小時約 6 個可接受、約 12 個是上限，30 秒門檻的約 65 個遠高於此，必須先合併同一起事件。Alarms are not grouped. Guidance based on ISA-18.2 and IEC 62682 ([references](../references/gaps-planning.md)) calls about 6 an hour per person acceptable and about 12 the most that can be managed; the 65 at a 30-second threshold are far above both, so alarms from one jam must be grouped first.

## 重現 · Reproduce

    python3 -m experiments.w11_observe

四核心約 3 分鐘。About 3 minutes on four cores.

[w11_silence.csv](../../results/w11_silence.csv) · [w11_jam_shifts.csv](../../results/w11_jam_shifts.csv) · [w11_jam_summary.csv](../../results/w11_jam_summary.csv) · [EXPERIMENTS.md](../EXPERIMENTS.md)
