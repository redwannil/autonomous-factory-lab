# 1,000 台機器人，能不中斷生產地更新嗎？· Can 1,000 robots be updated without interrupting production?

> **更新 Update（2026-12-28）：** 用會成群的故障重測後，U7 常誤停好版本，不再建議用來自動退版；新的 U9 不會，但對只壞一點的版本較慢。見 [W23](W23-update-tests.md)。With failures that cluster, U7 often stops good versions and is no longer recommended for automatic rollback; the new U9 does not, but is slower with slightly bad versions.

**在正常工廠很有機會，但沒有一種策略能保證。** 趁充電時分批更新並檢查，產量幾乎不受影響，約 96–98% 的班次能在 24 小時內完成。在問題很多的工廠，測過的策略都做不到。所有輸入皆為假設。

**Very likely on a normal site, but no strategy guarantees it.** Updating at the charger in checked batches costs almost no output, and about 96–98% of runs finish within 24 hours. On a site with many problems none of the strategies tested manages it. Every input is an assumption.

> **這是更正後的版本（2026-12-25）。** 獨立審核發現：第一版把第 1 條標準從「每一班」改成「平均」卻沒有說明、只用 50 班就下 95% 的判定，還把一個沒有真正測到的猜測寫成「不成立」。這一版用新的種子重跑，並加入 U8。**Corrected version.** An independent review found that the first one had changed limit 1 from every run to an average without saying so, judged 95% from 50 runs, and called a guess wrong that it had not really tested. This one uses new seeds and adds U8.

## 什麼叫不中斷 · What counts

三條標準在跑實驗前就定好。Three limits, fixed before any run.

1. 好版本：任何一小時的產量，最多比同一班不更新少 2%。Good version: no hour more than 2% below the same run without an update.
2. 好版本：24 小時內，95% 的機器人更新完。Good version: 95% of robots done within 24 hours.
3. 失敗率加倍的版本：48 小時的總產量最多少 2%。Version failing twice as often: at most 2% of output lost over 48 hours.

第 1、2 條要在至少 95% 的班次成立。95% 信賴區間完全在標準的一側，才判「是」或「否」，否則為「不確定」。好版本跑 300 班，壞版本 50 班。Limits 1 and 2 must hold in at least 95% of runs. The verdict is yes or no only when the whole 95% interval is on one side, otherwise unclear. 300 runs of the good version, 50 of each bad one.

| 策略 Strategy | 做法 | What it does |
|---|---|---|
| U1 | 一次全部 | everyone at once |
| U2 | 30、100、全部，定時檢查，異常就退版 | 30, 100, then all, timed checks and rollback |
| U3 | 下次充電時更新，不檢查 | at the next charge, no checks |
| U4 | 同 U3，分批檢查；正在充電的依編號先更新 | as U3 in checked batches; robots already charging go first, by number |
| U5 | 同 U4，每批隨機決定 | as U4, batches chosen at random |
| U6 | 同 U5，但和同時間仍是舊版的機器人比較 | as U5, compared with robots still on the old version |
| U7 | 同 U6，更新完每 2 小時再和更新前比較 | as U6, then every 2 hours against the time before the update |
| U8 | 同 U6，但保留 30 台舊版，更新完每 2 小時和它們比較 | as U6, but 30 robots keep the old version and every later check compares with them |

## 1. 正常工廠 · Normal site (E63)

| 策略 Strategy | 平均最差的一小時 Worst hour, mean of runs | 每小時都沒少超過 2% 的班次 Runs with no hour over 2% | 95% 更新完（小時）Hours to 95% | 24 小時內完成的班次 Runs done in 24 h | 失敗率加倍：少掉產量 Twice the failures: lost | 不中斷 Without interruption | 機型錯誤 Hardware bug | 延遲錯誤 Late bug |
|---|---|---|---|---|---|---|---|---|
| U1 | 14.6% | 0.0% | 1.4 | 100.0% | 17.55% ±0.32 | **✗ 否 no** | 12.47% | 42.58% |
| U2 | 13.8% | 0.7% | 5.7 | 98.3% | 0.22% ±0.08 | **✗ 否 no** | 0.14% | 35.75% |
| U3 | 0.2% | 99.7% | 7.9 | 100.0% | 15.19% ±0.31 | **✗ 否 no** | 11.18% | 36.2% |
| U4 | 0.2% | 97.7% | 13.4 | 96.3% | 0.06% ±0.02 | **? 不確定 unclear** | 0.09% | 27.35% |
| U5 | 0.1% | 98.3% | 18.4 | 97.3% | 0.06% ±0.03 | **? 不確定 unclear** | 0.08% | 20.99% |
| U6 | 0.1% | 98.7% | 18.4 | 96.7% | 0.08% ±0.03 | **? 不確定 unclear** | 0.1% | 21.04% |
| U7 | 0.1% | 98.7% | 18.4 | 96.7% | 0.08% ±0.03 | **? 不確定 unclear** | 0.1% | 0.37% |
| U8 | 0.1% | 99.3% | 18.8 | 97.7% | 1.98% ±1.09 | **? 不確定 unclear** | 0.39% | 9.06% |

![壞版本的損失 Cost of a bad version](../../results/w17_strategies.svg)

- **趁充電更新幾乎不影響產量，** 平均最差的一小時只少約 0.2%；一次全部更新，最差的一小時少約 15%。**Updating while charging costs almost nothing**, about 0.2% in the worst hour on average, against about 15% when everyone updates at once.
- **U4 到 U7 只差在能不能「確定」。** 24 小時內完成的班次約 96–97%，高於 95%，但 300 班的誤差範圍仍碰到 95%，因為檢查偶爾會誤停好版本。**U4 to U7 fall short only on certainty**: 96–97% of runs finish in time, above 95%, but the interval from 300 runs still reaches 95%, because checks sometimes stop a good version.
- **不檢查就擋不住壞版本。** U1、U3 遇到失敗率加倍的版本少 15–18%。**Without checks a bad version gets through**: U1 and U3 lose 15–18%.
- **更新完還要繼續看。** 12 小時後才出現的錯誤，U1 到 U6 都少 21–43%，U8 少 9%，U7 只少 0.37%。**Keep watching after the rollout.** A bug that appears after 12 hours costs U1 to U6 21–43%, U8 9% and U7 only 0.37%.

## 2. 問題很多的工廠 · A site with every scenario

W16 的情境同時發生。「—」表示沒有意義：好版本也大多被退掉，壞版本看似受控，只是因為幾乎沒裝。W16's scenarios all at once. "—" means not meaningful: most good versions are rolled back too, so a bad one looks contained only because hardly anything is installed.

| 策略 Strategy | 平均最差的一小時 Worst hour, mean of runs | 每小時都沒少超過 2% 的班次 Runs with no hour over 2% | 95% 更新完（小時）Hours to 95% | 24 小時內完成的班次 Runs done in 24 h | 失敗率加倍：少掉產量 Twice the failures: lost | 不中斷 Without interruption | 機型錯誤 Hardware bug | 延遲錯誤 Late bug |
|---|---|---|---|---|---|---|---|---|
| U1 | 15.2% | 0.0% | 1.2 | 100.0% | 28.57% ±0.37 | **✗ 否 no** | 17.36% | 43.48% |
| U2 | 11.0% | 0.0% | 5.6 | 11.0% | 0.33% ±0.21 | **✗ 否 no** | — | — |
| U3 | 0.2% | 1.0% | 8.0 | 100.0% | 25.98% ±0.35 | **✗ 否 no** | 15.69% | 37.36% |
| U4 | 1.5% | 0.3% | 14.4 | 0.7% | 0.34% ±0.24 | **✗ 否 no** | — | — |
| U5 | 1.3% | 0.3% | 22.1 | 2.7% | 0.23% ±0.08 | **✗ 否 no** | — | — |
| U6 | 0.3% | 0.3% | 22.3 | 69.7% | 1.93% ±0.58 | **✗ 否 no** | 1.27% | 19.93% |
| U7 | 0.6% | 0.3% | 22.5 | 44.0% | 1.93% ±0.58 | **✗ 否 no** | — | — |
| U8 | 0.2% | 0.7% | 26.2 | 12.7% | 5.9% ±2.21 | **✗ 否 no** | — | — |

- **沒有策略符合三條標準。** None meets the three limits.
- **第 1 條在這裡分不出好壞。** 連不檢查的 U3，平均每小時只差約 0.2%，但幾乎每一班都有某個小時少超過 2%。兩次模擬一有不同，故障和斷線的時間就會錯開，這是雜訊，不是更新造成的。**Limit 1 cannot tell strategies apart here.** Even U3, whose hours differ by about 0.2% on average, has an hour over 2% down in almost every run: once two runs diverge, failures fall at different times. That is noise, not the update.
- **U7 和 U8 各有代價。** 好版本更新完後，U7 又在 92/300 班誤停；沒有環境異常時是 0 班，所以原因是異常區域讓故障率突然升高。U8 一次也沒有誤停，因為對照組同時受影響；但 30 台提供的證據太少，失敗率加倍的版本只擋下 70%，延遲錯誤也很晚才發現。**U7 and U8 each have a price.** After a good rollout U7 still stops in 92 of 300 runs, and in 0 without area hazards, so hazards cause it. U8 never does, since its control group is hit as well, but 30 robots give little evidence: it stops only 70% of versions that fail twice as often, and finds the late bug late.

## 3. 為什麼好版本會被退版？· Why are good versions rolled back? (E64)

最老的 20% 失敗率 3 倍、電池也最小，新版和舊版一樣好，各 300 班，括號為 95% 信賴區間。The oldest 20% fail 3 times as often and have the smallest batteries; the new version equals the old. 300 runs each, 95% intervals in brackets.

| 策略 Strategy | 檢查時拿什麼比 Compared with | 被誤停 Stopped by mistake |
|---|---|---|
| U2 | 0.10% | 91.3% (87.6–94.3) |
| U4 | 0.10% | 97.3% (94.8–98.8) |
| U5 | 0.10% | 97.3% (94.8–98.8) |
| U2 | 0.14% | 2.3% (0.9–4.7) |
| U4 | 0.14% | 4.3% (2.3–7.3) |
| U4，只收新來充電的 newcomers only | 0.14% | 7.3% (4.7–10.9) |
| U5 | 0.14% | 4.3% (2.3–7.3) |
| U6 | 同時間的舊版機器人 robots on the old version | 5.3% (3.1–8.5) |
| U8 | 同時間的舊版機器人 robots on the old version | 5.0% (2.8–8.1) |

- **主要原因是比較標準過時。** 帳面失敗率是 0.10%，但這群機器人實際是 0.14%。用帳面數字，超過九成的好版本被退掉；用實際數字，降到 2–7%。**The main cause is an outdated reference.** The nominal rate is 0.10% but this fleet really fails at 0.14%. With the nominal rate over 90% of good versions are rolled back, with the real one 2–7%.
- **「先充電的先更新會有偏差」還沒有定論。** U4 挑的是已經在充電的機器人，和年齡幾乎無關。只收之後才來充電的機器人時，誤停從 4.3% 變成 7.3%，方向符合猜測，但誤差範圍重疊。**Whether updating whoever charges first is a biased choice remains open.** U4 takes robots already on a charger, which has little to do with age. Counting only those that plug in afterwards, stops rise from 4.3% to 7.3%, as the guess predicts, but the intervals overlap.
- **和同時間的舊版機器人比也不完美。** 審核另外用 300 班發現：最後一批更新時，還在等的多半是充電間隔較長的年輕機器人，失敗率本來就低約 7%。U8 固定保留對照組可以避免這一點，但對照組小。**Comparing with robots still on the old version is not perfect either.** In 300 other runs the review found that those still waiting in the last batch are mostly younger robots with longer cycles, failing about 7% less anyway. U8's fixed group avoids this but is small.

## 自己試 · Try it

下載專案後，用瀏覽器開啟 [dashboard/index.html](../../dashboard/index.html)，可以換策略、情境和人力，數字和 Python 完全相同。Download the repository and open the dashboard in a browser to change strategy, scenarios and staff; its numbers equal Python's.

## 相關研究 · Related work

業界和學界的做法，以及和這裡的差別：[參考文獻 references](../references/W09-W17.md)。What others do and how this differs.

## 限制 · Limitations

- 檢查方法不是目前最好的：論文用累積證據的檢定，不清空計數，對照組也大得多。U6–U8 的排名可能因此改變，見[全文筆記](../references/fulltext-updates.md)。The checks are not state of the art: papers accumulate evidence instead of resetting it and keep far larger control groups. The order of U6 to U8 may change.
- 沒有地圖，更新失敗的機器人不會擋路，見 [W12](W12-production-readiness.md)。No map, so a robot that fails an update blocks nobody, see W12.
- 三個門檻、批次大小（30、100、全部）、觀察量和保留的 30 台都是自選的，沒有找最佳值。保留更多台會更快發現問題，但就達不到 95%。The limits, batch sizes, watching time and the 30 robots held back are chosen, not optimised. Holding back more would find problems sooner but miss the 95%.
- 壞版本只有 50 班。Only 50 runs of each bad version.
- 假設充電樁上可以更新，而且不影響充電。Robots are assumed able to update while charging.
- 雙系統的機器人，安裝與退版各 1% 失敗。Dual-system robots; 1% of installs and of rollbacks fail.
- 假設新舊版可以並存，也不更新中央管理系統。有些產品要求全車隊同一版。Old and new versions are assumed to work together, and the central fleet software is not updated. Some products require one version for the whole fleet.
- 每次檢查各允許 1% 誤判，U7、U8 的後續檢查只看最近兩小時，整個流程沒有設定總誤判率。Each check allows 1% error on its own, and the later checks of U7 and U8 use only the last two hours; no limit is set for the whole rollout.
- 只看失敗次數，不看功能是否正確。Checks count failures only, not whether the robot does the right thing.
- 八種策略都是業界已有的做法或簡單組合，不是新方法。All eight are known practice or simple combinations of it, not new methods.

## 重現 · Reproduce

    python3 -m experiments.w17_strategies

四核心約 25 分鐘。About 25 minutes on four cores.

[w17_shifts.csv](../../results/w17_shifts.csv) · [w17_summary.csv](../../results/w17_summary.csv) · [w17_verdicts.csv](../../results/w17_verdicts.csv) · [w17_false_stops.csv](../../results/w17_false_stops.csv) · [w17_watching.csv](../../results/w17_watching.csv) · [EXPERIMENTS.md](../EXPERIMENTS.md)
