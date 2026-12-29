# 壞版本塞滿維修人力時，何時該叫人支援？· A bad update swamps the repair crew: when to call for help?

> **更新 Update（2026-12-29）：** 接上地圖後，叫人支援仍有效，但損失由 2.2% 變 6.5%；再保留 200 台舊版可降到 2.1%。見 [W26](W26-joined.md)。With the map joined in, calling help still works, but 6.5% is lost instead of 2.2%; with 200 robots held back as well it is 2.1%.

[W23](W23-update-tests.md) 發現，安裝 12 小時後才出現的錯誤很難及早抓到，損失會到兩成；快速檢查又發現，損失大多來自維修人力塞滿。這裡正式測：什麼時候叫人、叫幾個、多快要到？判定規則在正式種子執行前寫好，但寫的時候已看過試跑結果。所有輸入皆為假設。

W23 found that a bug which starts 12 hours after installation is hard to notice early and costs about a fifth of output, and a quick check that most of this comes from the swamped repair crew. Here: when to call for help, how many people, and how fast? The rules were written before the published seeds were run, but after trials. Every input is an assumption.

**看到機器人在排隊等維修，就叫人；不要等更新被判定有問題。** 40 台在等就叫 26 人、1 小時內到，損失由 20.8% 降到 2.0%。等到退版才叫，仍損失 18.1%。

**Call when robots queue for repair, not when the update is found to be bad.** Calling 26 people at 40 waiting robots, to start within an hour, cuts the loss from 20.8% to 2.0%. Calling when the update stops still leaves 18.1%.

| 結論 Claim | 結果 Result |
|---|---|
| A 退版時才叫 26 人，仍損失超過 10% Called at the stop, over 10% is lost | **成立** Holds，18.1 ±1.5% |
| B 40 台在等就叫，損失低於 5% Called at 40 waiting, under 5% | **成立** Holds，2.0 ±0.2% |
| C 沒有錯誤時，40 台的門檻很少誤叫（低於 5% 的班次）Without a bug it seldom calls | **不成立** Does not hold，300 班中 24 班（8%） |
| D 4 小時才到，比 1 小時多損失 Arriving in 4 hours costs more than in 1 | **成立** Holds，多 2.5 ±0.5 個百分點 points |
| E 失敗率加倍的版本，叫人也有幫助 It also helps with twice the failures | **成立** Holds，少 1.7 ±0.7 |

## 1. 何時叫？· When to call

![何時叫人 When to call](../../results/w25_calls.svg)

正常工廠、平常 13 人、U9 更新、保留 30 台舊版。叫 26 人、1 小時內到、待 8 小時，不夠可再叫。各 100 班。Normal site, 13 people, U9 with 30 robots held back. 26 people start within an hour and stay 8 hours; they may be called again. 100 runs each.

| 何時叫 When | 延遲錯誤，5 倍 Late, 5 times | 延遲錯誤，3 倍 Late, 3 times | 失敗率加倍 Twice | 沒有錯誤時叫人的班次 Calls without a bug |
|---|---|---|---|---|
| 不叫 No help | 20.8% | 13.5% | 2.0% | – |
| 退版時 When the update stops | 18.1% | 13.2% | 1.8% | 0% |
| 80 台在等 80 waiting | 2.5% | 1.7% | 0.5% | **0%** |
| 40 台在等 40 waiting | **2.0%** | 1.3% | 0.3% | 13% |
| 20 台在等 20 waiting | 2.0% | 0.9% | 0.2% | 63% |

- **退版太晚。** 更新被判定有問題時，隊伍早就排滿了，有 29% 的班次甚至沒判定出來。**The stop comes too late**: by then the queue is long, and in 29% of runs the test never stops the update.
- **門檻不用很低。** 80 台才叫，只比 40 台多損失 0.5%，而且這 100 班都沒有誤叫。40 台的門檻沒有達到我們事先寫的「很少誤叫」。**The threshold need not be low**: waiting for 80 costs 0.5% more and never called without a bug in these 100 runs. The threshold of 40 missed the limit we had set for false calls.
- 表中是前 100 班；40 台的門檻跑滿 300 班時是 8%。The table shows the first 100 runs; over all 300 it is 8% at 40.
- 誤叫的代價是人力，不是產量：40 台的門檻平均每班多用 24 人時。A false call costs working hours, not output: 24 person-hours a run on average at 40.

## 2. 叫幾個、多快？· How many, how fast?

40 台在等就叫，延遲錯誤 5 倍。Called at 40 waiting, late bug with 5 times the failures.

| 人數 People | 多快到 Start within | 少掉的產量 Output lost | 平均人時 Mean person-hours |
|---|---|---|---|
| 13 | 60 分 min | 6.0% | 228 |
| **26** | **60 分** | **2.0%** | 409 |
| 52 | 60 分 | 1.3% | 802 |
| 26 | 30 分 | 1.8% | 439 |
| 26 | 240 分 | 4.4% | 342 |
| 平常就多 13 人 13 more people all the time | – | 5.9% | 624 |

- **臨時叫 26 人，比平常多養 13 人更省也更有效：** 出事時用 409 人時、少 2.0%；常態多 13 人要 624 人時，仍少 5.9%。**Calling 26 people when needed beats 13 more all the time**: 409 person-hours and 2.0% lost against 624 and 5.9%.
- **人數先於速度。** 26 人 1 小時到，比 13 人好得多；再快 30 分鐘差別很小，但拖到 4 小時會多一倍以上。**Numbers first, then speed**: half an hour faster changes little, but 4 hours more than doubles the loss.

## 3. 給現場的建議 · For a real site

1. 把「等維修的機器人台數」放上看板。它不需要統計檢定，也不管原因是不是更新。Show how many robots wait for repair. It needs no test, and works whatever the cause.
2. 先量平常會到多少，再把門檻訂在平常幾乎不會碰到的地方。Measure the usual range first and set the threshold just above it.
3. 更新後的一兩天，事先安排好可以臨時支援的人。Arrange people on call for the first day or two after an update.
4. 叫人只能減少損失，不能取代退版：兩者都要。Help limits the loss; it does not replace rolling back.

「排隊太長就增援」是常見的現場做法，不是新方法。Calling help when a queue grows is common practice, not a new method.

## 限制 · Limits

- 支援的人能力相同，到場時間固定，而且一定叫得到。真實的 26 人不容易找。Helpers are as able as the crew, always available and start after a fixed time. Finding 26 people in an hour is hard.
- 沒有算錢，只列人時。No prices, only person-hours.
- 模型沒有地圖，等維修的機器人不會擋路，所以真實損失可能更大。No map: waiting robots block nobody, so real losses may be larger.
- 夜班減員沒有一起測。Fewer staff at night was not combined with this.

## 重現 · Reproduce

    python3 -m experiments.w25_extra_staff

四核心約 25–45 分鐘。About 25 to 45 minutes on four cores.

[w25_claims.csv](../../results/w25_claims.csv) · [w25_summary.csv](../../results/w25_summary.csv) · [w25_runs.csv](../../results/w25_runs.csv)
