# 整個車隊必須用同一版時，怎麼更新才少停線？· When a whole fleet must run one version

[W17](W17-update-strategies.md)、[W23](W23-update-tests.md) 假設新舊版可以同時運作。但有些產品要求機器人和管理系統用同一版（例如 [OTTO](https://help.ottomotors.com/sw220/commissioning/system-deployment/installing-vehicle-software)，只看過搜尋摘要）。這時整個車隊得一起停。怎麼停最少？判定規則在正式種子執行前寫好，但寫的時候已看過試跑結果。所有輸入皆為假設。

W17 and W23 assume that old and new versions work side by side. Some products want robots and fleet manager on the same version (OTTO, for one; seen only as a search summary), so the whole fleet must stop. How to stop least? The rules were written before the published seeds were run, but after trials. Every input is an assumption.

**在離峰停、先把新版載好、讓車隊能互相支援。做到這三點，1,000 台也能更新而沒有任務遲到。** 只改成「一個車隊一個車隊來」，但彼此不能支援，幾乎沒有幫助。

**Stop off-peak, load the new version beforehand, and let fleets take each other's jobs. With all three, 1,000 robots change version without a late job.** Going fleet by fleet hardly helps if fleets cannot cover for each other.

| 結論 Claim | 結果 Result |
|---|---|
| A 兩天內都補得回來，未完成的任務不到 0.1% Nothing is lost within two days | **不成立** Does not hold，維修只有 7 人時 0.18% with 7 people；其他設定 0% in the other settings |
| B 車隊不能互相支援時，逐隊停沒有明顯較好 One by one is not clearly better if fleets cannot share jobs | **成立** Holds，只少 3% only 3% fewer |
| C 能互相支援時，逐隊停的遲到少九成以上 If they can, one by one cuts late jobs by over nine tenths | **成立** Holds，夜班 0 件 none at night |
| D 事先載好，遲到少一半以上 Loading beforehand cuts them by over half | **成立** Holds，少 83% |
| E 白天停的遲到是夜班的 3 倍以上 By day over 3 times as many as at night | **成立** Holds，約 5 倍 about 5 times |

## 1. 遲到幾件？· How many jobs are late?

![遲到的任務 Late jobs](../../results/w29_late.svg)

1,000 台、10 個車隊，100 班。停 25 分鐘：管理系統 15 分鐘，安裝 10 分鐘。任務超過 15 分鐘才完成算遲到；兩天約 187 萬件。1,000 robots in 10 fleets, 100 runs. The stop takes 25 minutes, 15 for the server and 10 to install. Late means done more than 15 minutes after it came; about 1.87 million jobs in two days.

| 怎麼停 How | 車隊各做各的 Fleets on their own | 能互相支援 Sharing jobs |
|---|---|---|
| 白天全停 All together, by day | 74,700 | 73,900 |
| 夜班全停 All together, at night | 15,100 | 15,100 |
| **夜班全停，先載好** Same, loaded before | **2,500** | 2,500 |
| 白天逐隊 One by one, by day | 62,400 | 1,700 |
| 夜班逐隊 One by one, at night | 14,600 | **0** |
| 夜班逐隊，先載好 Same, loaded before | 2,500 | **0** |

- **全停不會少做，但會晚做。** 只要人力夠，累積的任務兩天內都補完；代價是遲到。**A stop delays work rather than losing it**, as long as there are enough people.
- **逐隊停只是把同樣的痛分開來。** 每個車隊還是停 25 分鐘，它的任務一樣要等。除非別隊能接手。**One by one only spreads the same pain**: each fleet still stops for 25 minutes and its jobs still wait, unless another fleet can take them.
- **先載好最容易做到。** 趁平常充電時下載並裝到備用系統，切換只要 2 分鐘。這需要雙系統。Loading during normal charging needs dual systems; the change then takes 2 minutes.
- 白天幾乎沒有餘裕，所以停一次要拖很久才追得上。By day there is hardly any slack, so catching up takes long.

## 2. 真正的門檻：停多久，對上能等多久 · What counts is the stop against the time you have

遲到的千件數，車隊不能互相支援。Thousands of late jobs; fleets cannot share.

| 管理系統更新要 Server takes | 夜班全停 All, at night | 夜班逐隊 One by one, at night | 夜班逐隊，能支援 Same, sharing |
|---|---|---|---|
| 5 分（共停 15 分）5 min | **0** | **0** | 0 |
| 15 分（共停 25 分）| 15.1 | 14.6 | 0 |
| 60 分（共停 70 分）60 min | 85.8 | **197.3** | 3.6 |

- **停線時間比任務能等的時間短，夜班就沒有遲到。** If the stop is shorter than jobs can wait, nothing is late at night.
- **逐隊停太久會撞進白天。** 每隊停 70 分鐘，10 隊要將近 12 小時，後面幾隊在尖峰時停，結果比夜班一次全停差一倍以上。**Going one by one can run into the day**: at 70 minutes each, ten fleets take almost 12 hours, and the last ones stop at the peak, over twice as bad as stopping all at night.

## 3. 重新開機後，誰去扶？· Who gets them going again?

假設重開後有 3% 的機器人要人幫忙，1% 安裝失敗。Assumed: 3% need a person after the restart, 1% of installs fail.

| 需要人的比例 Need a person | 夜班全停：等人幾分鐘 All: wait for a person | 夜班逐隊 One by one | 白天全停：遲到 All by day: late |
|---|---|---|---|
| 3% | 9.7 | 0.4 | 74,700 |
| 10% | 30.3 | 2.2 | 129,900 |
| 20% | 56.4 | 7.1 | 247,700 |

- **一次全停，等於讓所有要人幫忙的機器人同時排隊。** 夜班影響不大，白天則會讓遲到加倍以上。**Stopping all at once puts every robot that needs help in one queue.** At night this matters little; by day it more than doubles the late jobs.
- **維修人力本來就不夠時（7 人），怎麼停都會遲到很多，** 結果跳動也大。With too few people from the start (7), many jobs are late whatever the way, and results vary widely.

## 4. 給現場的建議 · For a real site

1. 先問廠商：可以新舊版並存嗎？管理系統更新要停多久？能不能先載好再切換？Ask the vendor: can versions run side by side, how long is the server down, can robots load first and switch later?
2. 算一下：停線時間，有沒有比任務能等的時間短？Compare the stop with the time that jobs can wait.
3. 車隊之間能互相支援時才逐隊停，而且整個過程要在離峰內結束。Go one by one only if fleets can cover for each other, and finish before the peak.
4. 重開機前後，先安排好現場的人。Have people on the floor for the restart.
5. **退版等於再停一次。** 如果白天才發現新版有問題，付的是白天的代價。**Rolling back is another stop.** If the problem shows by day, you pay the price by day.

## 限制 · Limits

- 停線時間、需要人的比例和工作量都是假設，沒有廠商或現場資料。Stop times, the share that needs a person and the workload are assumed.
- 沒有地圖，也不算充電樁不夠。能互相支援時，假設別隊立刻就能到。No map, enough chargers, and other fleets are on the spot at once.
- 任務每分鐘平均到來，沒有突發的尖峰。Jobs come evenly within a shift.
- **沒有處理「怎麼判斷新版好不好」。** 同一車隊沒有舊版可比，這是另一個問題。How to tell whether the new version is good is not covered: within a fleet there is no old version left to compare with.
- 「離峰維護、先載好再切換」都是既有做法，不是新發現。Off-peak maintenance and loading before switching are common practice, not findings.

## 重現 · Reproduce

    python3 -m experiments.w29_one_version

四核心約 8 分鐘。About 8 minutes on four cores.

[w29_claims.csv](../../results/w29_claims.csv) · [w29_ways.csv](../../results/w29_ways.csv)
