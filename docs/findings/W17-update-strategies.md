# 1,000 台機器人，能不中斷生產地更新嗎？· Can 1,000 robots be updated without interrupting production?

**可以，但要趁充電時更新、分批檢查，而且更新完還要繼續看。** 在問題很多的工廠裡，測過的策略沒有一種能同時做到又快又可靠。所有輸入皆為假設。

**Yes, if robots update while charging, in checked batches, and someone keeps watching afterwards.** On a site with many problems no strategy tested was both fast and reliable. Every input is an assumption.

## 什麼叫不中斷 · What counts

三條同時符合，在跑實驗前就定好。All three must hold; fixed before the runs.

1. 好版本：任何一小時的產量，平均最多比不更新少 2%。Good version: no clock hour is on average more than 2% below no update.
2. 好版本：至少 95% 的班次，在 24 小時內更新完 95% 的機器人。Good version: 95% of robots done within 24 hours in at least 95% of runs.
3. 失敗率加倍的版本：48 小時的總產量最多少 2%。Version failing twice as often: at most 2% of output lost over 48 hours.

| 策略 Strategy | 做法 | What it does |
|---|---|---|
| U1 | 一次全部 | everyone at once |
| U2 | 30、100、全部，定時檢查，異常就退版 | 30, 100, then all, timed checks and rollback |
| U3 | 下次充電時更新，不檢查 | at the next charge, no checks |
| U4 | 同 U3，加上分批檢查，先充電的先更新 | as U3 in checked batches, whoever charges first |
| U5 | 同 U4，每批隨機決定 | as U4, batches chosen at random |
| U6 | 同 U5，但和同時間仍是舊版的機器人比較 | as U5, compared with robots still on the old version |
| U7 | 同 U6，更新完每 2 小時再檢查一次 | as U6, and checks every 2 hours after the rollout |

## 1. 正常工廠 · Normal site (E63)

50 班平均。Means of 50 runs.

| 策略 Strategy | 好版本：最差一小時少 Good: worst hour | 95% 更新完（小時）Hours to 95% | 24 小時內完成的班次 Runs done in 24 h | 失敗率加倍：少掉產量 Twice the failures: output lost | 不中斷 Without interruption | 機型錯誤 Hardware bug | 延遲錯誤 Late bug |
|---|---|---|---|---|---|---|---|
| U1 | 14.6% | 1.4 | 100% | 17.7% | **✗ 否 no** | 12.42% | 42.6% |
| U2 | 13.7% | 5.7 | 94% | 0.17% | **✗ 否 no** | 0.17% | 34.3% |
| U3 | 0.2% | 7.9 | 100% | 15.27% | **✗ 否 no** | 11.05% | 36.17% |
| U4 | 0.2% | 13.4 | 98% | 0.05% | **✓ 是 yes** | 0.06% | 28.49% |
| U5 | 0.1% | 18.3 | 96% | 0.07% | **✓ 是 yes** | 0.04% | 19.6% |
| U6 | 0.2% | 18.3 | 98% | 0.07% | **✓ 是 yes** | 0.04% | 20.89% |
| U7 | 0.2% | 18.3 | 98% | 0.07% | **✓ 是 yes** | 0.04% | 0.35% |

![壞版本的損失 Cost of a bad version](../../results/w17_strategies.svg)

- **趁充電更新幾乎不影響產量，** 每小時最多少約 0.2%；一次全部更新，最差的一小時少約 15%。**Updating while charging costs almost nothing**, about 0.2% in the worst hour, against about 15% when everyone updates at once.
- **U4 到 U7 都符合三個條件。** 不檢查的 U1、U3 遇到壞版本會少 15–18%。U2 差一點沒過第 2 條（94% 對 95%，50 班中 3 班被誤停），主要是第 1 條沒過。**U4 to U7 meet all three.** Without checks, U1 and U3 lose 15–18% to a bad version. U2 fails mainly on the first limit; on the second it misses narrowly, 94% against 95%.
- **只有 U7 擋得住延遲錯誤。** 更新後 12 小時才出現的錯誤，其他策略都少 20–43%，U7 只少 0.35%。更新完就停止檢查，是最大的漏洞。**Only U7 stops a late bug.** One that appears 12 hours after installation costs the others 20–43% and U7 0.35%. Ending the checks with the rollout is the biggest gap.

## 2. 問題很多的工廠 · A site with every scenario

W16 的情境同時發生。W16's scenarios all at once.

| 策略 Strategy | 好版本：最差一小時少 Good: worst hour | 95% 更新完（小時）Hours to 95% | 24 小時內完成的班次 Runs done in 24 h | 失敗率加倍：少掉產量 Twice the failures: output lost | 不中斷 Without interruption | 機型錯誤 Hardware bug | 延遲錯誤 Late bug |
|---|---|---|---|---|---|---|---|
| U1 | 16.5% | 1.2 | 100% | 28.33% | **✗ 否 no** | 17.15% | 43.29% |
| U2 | 10.9% | 5.6 | 14% | −0.01% | **✗ 否 no** | 0.22% | 5.51% |
| U3 | 0.6% | 8.0 | 100% | 25.91% | **✗ 否 no** | 15.47% | 37.36% |
| U4 | 2.1% | 14.6 | 4% | 0.06% | **✗ 否 no** | 0.05% | 1.67% |
| U5 | 1.7% | 20.9 | 6% | 0.21% | **✗ 否 no** | 0.2% | 0.98% |
| U6 | 0.5% | 21.9 | 66% | 1.6% | **✗ 否 no** | 0.95% | 18.73% |
| U7 | 1.0% | 21.9 | 40% | 1.6% | **✗ 否 no** | 0.92% | 3.07% |

- **沒有策略完全符合。** 趁充電更新的產量仍然穩定，但好版本常被誤停，或超過 24 小時才完成。**None qualifies.** Output stays steady when updating at the charger, but good versions are often stopped by mistake or take more than 24 hours.
- **U7 也會誤判。** 好版本有 46% 的班次被退版，主要是因為它和更新前 2 小時比較，而局部環境異常會讓故障率突然升高。拿掉環境異常後，更新完才發生的誤停從 50 班中的 18 班降到 0 班。**U7 raises false alarms too**, in 46% of runs, mainly because it compares with the two hours before the update, while hazards in one area raise the failure rate for a while. Without hazards, stops after the rollout fall from 18 of 50 runs to none.

## 3. 為什麼好版本會被退版？· Why are good versions rolled back? (E64)

原本的猜測：老機器人電池小、較常充電，會先更新；它們又較常故障，所以第一批不具代表性。這裡讓最老的 20% 失敗率變 3 倍，新版和舊版一樣好，各跑 300 次。

The guess was that old robots, with small batteries, charge and update first and fail more, so the first batch is not representative. Here the oldest 20% fail 3 times as often and the new version is as good as the old, 300 runs each.

| 策略 Strategy | 檢查時拿什麼比 Compared with | 被誤停 Stopped by mistake |
|---|---|---|
| U2 | 0.10% | 91.7% |
| U4 | 0.10% | 93.3% |
| U5 | 0.10% | 99.3% |
| U2 | 0.14% | 3.7% |
| U4 | 0.14% | 3.7% |
| U5 | 0.14% | 5.3% |
| U6 | 同時間的舊版機器人 robots on the old version | 8.0% |

- **猜測不成立。** 檢查標準正確時，先充電先更新的 U4，誤停率和 U2 相同（3.7%），沒有比隨機選的 U5 差。**The guess was wrong.** With the right reference, U4, which updates whoever charges first, is stopped no more often than U2 (3.7%) or random U5.
- **真正的原因是比較標準過時。** 帳面失敗率是 0.10%，但這群機器人實際是 0.14%，超過 90% 的好版本因此被退掉。**The real cause is an outdated reference.** The nominal rate is 0.10% but this fleet really fails at 0.14%, and over 90% of good versions are rolled back for it.
- 不知道實際失敗率時，和同時間的舊版機器人比（U6）最省事，但誤停率較高，8%。可能是最後一批更新時，剩下的舊版機器人多半電池較大、較年輕；這一點沒有另外驗證。When the real rate is unknown, comparing with robots still on the old version (U6) works, though it stops 8%. Possibly because those left in the last batch are the younger ones with larger batteries; this was not tested.

## 自己試 · Try it

下載專案後，用瀏覽器開啟 [dashboard/index.html](../../dashboard/index.html)，可以換策略、情境和人力，數字和 Python 完全相同。Download the repository and open the dashboard in a browser to change strategy, scenarios and staff; its numbers equal Python's.

## 相關研究 · Related work

業界和學界的做法，以及和這裡的差別：[參考文獻 references](../references/W09-W17.md)。What others do and how this differs.

## 限制 · Limitations

- 沒有地圖，更新失敗的機器人不會擋路，見 [W12](W12-production-readiness.md)。No map, so a robot that fails an update blocks nobody, see W12.
- 50 班的比例有誤差：95% 附近，差 1–3 班就會改變判定。Shares from 50 runs are uncertain; near 95%, one to three runs decide the verdict.
- 三個門檻、批次大小（30、100、全部）和觀察量都是自選的，沒有找最佳值。The three limits, batch sizes and watching time are chosen, not optimised.
- 假設充電樁上可以更新，而且不影響充電。Robots are assumed able to update while charging.
- 雙系統的機器人，安裝與退版各 1% 失敗。Dual-system robots; 1% of installs and of rollbacks fail.
- 只看失敗次數，不看功能是否正確。Checks count failures only, not whether the robot does the right thing.
- 這七種都是業界已有的做法或簡單組合，不是新方法。All seven are known practice or simple combinations of it, not new methods.

## 重現 · Reproduce

    python3 -m experiments.w17_strategies

四核心約 12 分鐘。About 12 minutes on four cores.

[w17_shifts.csv](../../results/w17_shifts.csv) · [w17_summary.csv](../../results/w17_summary.csv) · [w17_verdicts.csv](../../results/w17_verdicts.csv) · [w17_false_stops.csv](../../results/w17_false_stops.csv) · [EXPERIMENTS.md](../EXPERIMENTS.md)
