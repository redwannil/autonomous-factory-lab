# 故障會成群時，怎麼檢查更新才可靠？· Which way of checking an update still works when failures cluster?

> **更新 Update（2026-12-29）：** 接上地圖後損失更大（延遲錯誤 27.9%），因為故障車會擋路。見 [W26](W26-joined.md)。With the map joined in the losses are larger (27.9% for the late bug), since failed robots block the road.

W17 用「各自獨立、每次修 10 分鐘」的故障。這裡換成 [W22](W22-measured-faults.md) 較接近實測的故障，並加入論文建議的檢定，重測同一個問題：1,000 台能不能不中斷生產地更新？判定規則在正式種子執行前寫好，但寫的時候已看過試跑結果。所有輸入皆為假設。

W17 used independent failures with 10-minute repairs. Here W22's failures, closer to measured ones, and the test that papers recommend are applied to the same question: can 1,000 robots be updated without interrupting production? The rules were written before the published seeds were run, but after trials. Every input is an assumption.

**沒有一種檢查適合所有情況。** 知道現在真正的故障率時，簡單檢查最好；不知道時，用新檢定。兩者都擋不住安裝很久才出現的錯誤，除非留下夠多舊版機器人。

**No single check suits every case.** With an up-to-date failure rate the simple check is best; without one, use the new test. Neither stops a bug that appears long after installation, unless enough robots stay on the old version.

| 結論 Claim | 結果 Result |
|---|---|
| A 故障成群時，U5、U7 更常誤停好版本，U9 不會 With clusters U5 and U7 stop more good versions, U9 does not | **成立** Holds |
| B 帳面故障率過時，U5 會誤停一半以上的好版本 With an outdated rate U5 stops over half of all good versions | **成立** Holds，79% |
| C 帳面故障率正確時，U5 比 U9 更會擋失敗率加倍的版本 With a correct rate U5 beats U9 at stopping twice the failures | **成立** Holds |
| D 12 小時後才出現的錯誤，U9 的損失比 U6 小 U9 loses less than U6 to a bug that starts after 12 hours | **不成立** Does not hold |
| E 正常工廠沒有策略確定符合三條標準 No strategy clearly meets all three limits | **成立** Holds |

**策略 Strategies**：全部趁充電時更新。U3 不檢查；U5 和帳面故障率比；U6 和同時間的舊版機器人比；U7 更新後再和更新前比；U8 永遠留 30 台舊版比。**U9 是新的**：100、300、500、其餘四批，留 30 台舊版，整個過程只用一個[隨時有效的檢定](https://arxiv.org/abs/2011.06931)，證據不清零，只比同一區、同年齡的機器人。All update at the charger. U3 has no checks; U5 compares with the nominal rate; U6 with robots still on the old version; U7 also with the time before the update; U8 with 30 robots held back. **U9 is new**: stages of 100, 300, 500 and the rest, 30 held back, one anytime-valid test whose evidence is never reset, comparing robots of the same area and age.

## 1. 好版本會不會被誤停？· Are good versions stopped by mistake?

![誤停 False stops](../../results/w23_false_stops.svg)

各 300 班，括號是 95% 區間。300 runs each, 95% intervals in brackets.

| 策略 Strategy | 各自獨立 Independent | 每群 2 台 Clusters of 2 | 每群 5 台 Clusters of 5 |
|---|---|---|---|
| U5 | 2.7% (1.2–5.2) | 7.0% (4.4–10.5) | **20.0%** (15.6–25.0) |
| U6 | 1.7% (0.5–3.8) | 4.7% (2.6–7.7) | 6.3% (3.9–9.7) |
| U7 | 2.3% (0.9–4.7) | 26.3% (21.4–31.7) | **57.0%** (51.2–62.7) |
| U8 | 2.7% (1.2–5.2) | 2.7% (1.2–5.2) | 2.7% (1.2–5.2) |
| **U9** | 0.7% (0.1–2.4) | **0.0%** (0.0–1.2) | **1.0%** (0.2–2.9) |

- **W17 表現最好的 U7，在這裡最不可靠。** 幾台一起壞時，它以為是新版的錯。**U7, the best at late bugs in W17, is the least reliable here**: it blames the new version when several robots fail together.
- **帳面故障率過時就不能用 U5。** 實際是帳面的 1.4 倍時，它誤停 79% 的好版本。**Do not use U5 with an outdated rate**: if the real one is 1.4 times as high, it stops 79% of good versions.
- 我們原本擔心成群故障也會騙過 U9，所以準備了「同區同分鐘只算一次」的版本。結果每次都算也沒有問題（0.0–1.3%）。這裡一起壞的機器人是隨機的，新舊版都有；如果故障集中在新版，就不能這樣推論。We feared that clusters would mislead U9 too, and prepared a version that counts them once. Counting every failure worked as well (0.0–1.3%). Here clusters hit old and new robots alike; the result does not carry over if they do not.

## 2. 壞版本擋得住嗎？· Are bad versions stopped?

正常工廠，48 小時。失敗率加倍跑 300 班，其他 50 班。Normal site, 48 hours; 300 runs for twice the failures, 50 for the others.

| 策略 Strategy | 好版本 24 小時內完成 Good version within 24 h | 失敗率加倍：少掉 Twice: lost | 損失 ≤2% 的班次 Runs with 2% or less lost | 10% 機型錯誤 Hardware bug: lost | 延遲錯誤 Late bug: lost |
|---|---|---|---|---|---|
| U3 | **100%** | 15.7% | 0% | 17.2% | 36.2% |
| U5 | 93.0% | **0.3%** | **100%** | 0.3% | 19.5% |
| U5，帳面過時 old rate | 21.0% | 0.1% | 100% | 0.2% | 4.4% |
| U6 | 95.3% | 1.2% | 91.7% | 0.5% | 19.5% |
| U7 | 73.7% | 0.3% | 99.7% | 0.4% | **0.5%** |
| U8 | 97.3% | 7.1% | 31.0% | 5.0% | 20.9% |
| U9 | **100%** | 2.2% | 77.0% | **0.1%** | 20.8% |

- **U9 從不誤停，代價是對「只壞一點」的版本較慢。** 失敗率加倍時，8% 的班次沒擋下。3 倍以上全部擋下，損失不到 0.1%。**U9 never stopped a good version here, and pays by being slow with slightly bad ones**: it misses 8% of versions that fail twice as often. From 3 times on it stops all, with under 0.1% lost.
- 失敗率只有 1.2 倍的版本，沒有策略擋得好（最多 34%），但損失也只有約 0.3%。No strategy is good at versions only 1.2 times as bad (34% stopped at most), but they cost only about 0.3%.
- 同時有很多問題的工廠，沒有策略能把加倍的版本穩定控制在 2% 以內。On a site with many problems, none reliably keeps twice the failures within 2%.
- **不能同時要全部。** 沒有一種策略既確定能 24 小時內完成，又確定擋得住加倍的版本。**You cannot have it all**: none clearly does both, finish within 24 hours and contain a version twice as bad.

### 第 1 條標準在這裡分不出好壞 · Limit 1 says nothing here

「每小時都不少超過 2%」連不檢查、也沒害處的 U3 都只有 80% 的班次通過。維修長短不一時，兩次模擬一有不同就會錯開，差異是雜訊。**好版本的平均損失全部不到 0.1%。** 只看第 2、3 條，也沒有策略兩條都確定符合。Even U3, which does no harm, keeps every hour within 2% in only 80% of runs. With varied repairs, two runs drift apart once they differ, and the rest is noise. **The mean loss with a good version is below 0.1% for every strategy.** Judged on limits 2 and 3 alone, no strategy clearly meets both either.

## 3. 延遲錯誤：要靠留下的機器人 · Late bugs: what helps is holding robots back

安裝 12 小時後，失敗率變 5 倍。U9，各 50 班。Five times the failures from 12 hours after installation. U9, 50 runs each.

| 保留舊版 Held back | 延遲錯誤：少掉 Late bug: lost | 擋下 Stopped | 失敗率加倍：少掉 Twice: lost |
|---|---|---|---|
| 30 台 | 20.8% ±1.6 | 72% | 1.8% |
| 100 台 | 8.3% ±1.3 | 100% | 1.0% |
| 200 台 | 3.5% ±0.6 | 100% | 0.5% |
| **400 台** | **0.9% ±0.2** | 100% | 0.3% |

- **換檢定沒有用，要有足夠的舊版可以比。** 留 30 台時，U9 沒有比更新完就停止檢查的 U6 好（20.8% 對 19.5%）。**A better test does not help without enough old robots to compare with.** With 30 held back U9 is no better than U6, which stops checking after the rollout.
- **「24 小時內更新 95%」和「擋住延遲錯誤」互相衝突。** 如果怕錯誤半天後才出現，就讓幾百台多等一兩天。**"95% within 24 hours" and "stop late bugs" conflict.** If a bug may take half a day to show, let a few hundred robots wait a day or two longer.
- **損失大多來自維修人力塞滿。** 我們用 40 個試跑種子檢查：人力由 13 加到 26、100 人，發現的時間沒有變早（約 34–36 小時），損失卻由 20.5% 降到 6.8%、1.0%。這是快速檢查；何時叫人支援，見 [W25](W25-extra-staff.md)。**Most of the loss comes from the swamped repair crew.** In a quick check with 40 trial seeds, going from 13 to 26 or 100 people did not find the bug sooner (34 to 36 hours), but cut the loss from 20.5% to 6.8% and 1.0%. W25 tests when to call for help.

## 4. 所以該怎麼做？· So what to do

1. **先用最近的資料重算故障率。** 準的話，用簡單的分批檢查（U5）。Re-estimate the failure rate from recent data first. If it is right, use simple batch checks.
2. **沒把握，或故障常常一起發生，用同時間比較加累積檢定（U9）。** Without a reliable rate, or when failures come together, compare side by side with one cumulative test.
3. **怕延遲錯誤，就留幾百台晚一點更新，** 並事先安排退版時的維修人力。Against late bugs, update a few hundred robots later, and plan extra repair staff for a rollback.
4. 不要拿更新前的資料自動退版；最多用來提醒人。Do not roll back automatically on a comparison with the time before the update; use it to alert people.

## 對文獻筆記的更正 · Corrections to our notes

- 我們曾建議保留 50 台，說仍符合「95% 更新完」。加上 1% 安裝失敗就達不到，所以這裡只留 30 台。We had suggested holding back 50 robots within the 95% limit. With 1% failed installs that is impossible, so 30 are held.
- 簡化計算說新檢定能擋下 99.7% 的 5 倍延遲錯誤。放進完整模型，留 30 台時只擋下 72%。Our simple calculation had the new test stopping 99.7% of late bugs with 5 times the failures. In the full model with 30 held back it is 72%.

## 限制 · Limits

- 檢定本身是已發表的方法，不是我們的發明。U9 的批次是用試跑種子選的，沒有找最佳值。The test is published work, not ours. U9's stages were chosen on trial seeds, not optimised.
- 只有雙系統機器人，新舊版可以並存。模型沒有地圖，故障率不受塞車影響。Dual-system robots; old and new versions can work together. No map, and congestion does not cause failures.
- 群的大小沒有工廠資料。No factory data gives the cluster size.
- [Dashboard](../../dashboard/index.html) 可以試 U9 和這裡的故障。The dashboard offers U9 and these failures.

## 重現 · Reproduce

    python3 -m experiments.w23_update_tests

四核心約 30–45 分鐘。About 30 to 45 minutes on four cores.

[w23_claims.csv](../../results/w23_claims.csv) · [w23_verdicts.csv](../../results/w23_verdicts.csv) · [w23_summary.csv](../../results/w23_summary.csv) · [w23_clusters.csv](../../results/w23_clusters.csv) · [w23_curves.csv](../../results/w23_curves.csv) · [w23_held.csv](../../results/w23_held.csv) · [w23_shifts.csv](../../results/w23_shifts.csv) · [文獻 References](../references/fulltext-updates.md)
