# 故障車會擋路時，更新出錯要付多少代價？· What does a bad update cost when stopped robots block the road?

到目前為止有兩個分開的模型：有地圖的只能跑約 100 台（[W21](W21-move-or-repair.md)），1,000 台的沒有地圖，故障車不擋路（[W23](W23-update-tests.md)、[W25](W25-extra-staff.md)）。這裡把它們接起來。判定規則在正式種子執行前寫好，但寫的時候已看過試跑結果。所有輸入皆為假設。

So far there were two separate models: one with a map for about 100 robots, and one of 1,000 robots without a map, where a failed robot blocks nobody. Here they are joined. The rules were written before the published seeds were run, but after trials. Every input is an assumption.

**舊的 1,000 台模型低估了損失，但它的建議仍然成立。** 12 小時後才出現的錯誤，損失由 19.8% 變成 27.9%。「看排隊就叫人」加上「保留 200 台舊版」仍能壓到 2.1%。

**The old 1,000-robot model understated the losses, but its advice stands.** A bug that starts after 12 hours costs 27.9% instead of 19.8%. Calling help when robots queue, together with 200 robots held back, still brings it to 2.1%.

| 結論 Claim | 結果 Result |
|---|---|
| A 接法可信：沒用來量曲線的 9 種設定，平均差 4 個百分點內、最多 10 The link can be trusted | **成立** Holds，平均差 average 1.3、最多 at most 5.2 |
| B 平常不更新時，原地修的擋路代價超過 2%，先拖走低於 2% Without updates: over 2% on site, under 2% when towed | **成立** Holds，4.7% 對 against 1.0% |
| C 有地圖時，延遲錯誤的損失更大 The late bug costs more with the floor | **成立** Holds，多 8.1 ±1.4 個百分點 points |
| D 40 台在等就叫 26 人，仍能減少一半以上 Calling 26 people at 40 waiting removes over half | **成立** Holds，27.9% → 6.5% |
| E 叫人加上保留 200 台，損失低於 5% Help and 200 held back keep it under 5% | **成立** Holds，2.1 ±0.1% |

## 1. 怎麼接起來 · How they are joined

![一區的產量 Output of one area](../../results/w26_curves.svg)

有地圖的模型太慢，跑不動 1,000 台和 48 小時。所以先用它量：一區停了幾台時，其他機器人還做多少工作？再把曲線放進 1,000 台的模型，每一區每分鐘各自計算。The model with a map is too slow for 1,000 robots and 48 hours. So it is measured first: with so many robots standing in an area, how much do the others still do? The 1,000-robot model then uses the curve for each area and minute.

- **一區停 5 台，產量少約 28%；停 20 台，少約 75%。** 一區約 80 台在場，原地修。**Five robots standing in an area of about 80 cost some 28% of its output, twenty about 75%** (repair on site).
- **第一次的做法是錯的。** 我們先讓幾台永遠停著來量，結果低估了損失（預測 1.0%，實際 2.6%），因為固定的障礙很容易繞開。改成不斷故障又修好才準。**Our first attempt was wrong**: with robots that stood still for good the losses came out too low (1.0% predicted, 2.6% real), since fixed obstacles are easy to avoid. Failures that keep coming and going gave usable curves.

### 接得準嗎？· How good is the link?

這九種設定沒有用來量曲線。These nine settings were not used to make the curves.

| 每台幾小時故障一次 Hours between failures | 平均維修 Mean repair | 人員 Staff | 做法 Way | 實際損失 Lost | 曲線預測 Predicted |
|---|---|---|---|---|---|
| 50 | 10 分 min | 2 | 原地 on site | 2.7% | 2.4% |
| 20 | 10 分 | 3 | 原地 | 5.9% | 5.5% |
| 10 | 40 分 | 2 | 原地 | 46.5% | 44.2% |
| 20 | 60 分 | 2 | 原地 | 27.3% | 25.3% |
| 30 | 5 分 | 1 | 原地 | 2.8% | 3.0% |
| 5 | 20 分 | 4 | 原地 | 50.8% | 45.6% |
| 20 | 40 分 | 2 | 拖走 tow | 13.1% | 13.7% |
| 5 | 20 分 | 4 | 拖走 | 38.2% | 38.1% |
| 10 | 10 分 | 3 | 拖走 | 6.7% | 6.4% |

原地修的預測偏低，尤其故障很多時，所以下面的損失可能仍略為低估。On-site losses are predicted somewhat too low when failures are many, so the figures below may still be slightly understated.

## 2. 平常就值得先拖走 · Towing pays every day

不更新，1,000 台、48 小時、100 班，和沒有地圖、13 人相比少掉的產量。No update; output lost against 13 people without a map, 100 runs.

| 人員 Staff | 沒有地圖 No map | 原地修 On site | 先拖走 Tow |
|---|---|---|---|
| 10 | 0.8% | 6.4% | 3.0% |
| **13** | 0 | **4.7%** | **1.0%** |
| 16 | −0.1% | 4.4% | 0.7% |
| 20 | −0.1% | 4.3% | 0.6% |

- **加人救不回擋路的損失，先拖走才行。** 原地修時，由 13 人加到 20 人只救回 0.4%；改成先拖走救回 3.6%。**More people do not solve blocked roads; towing does**: from 13 to 20 people wins 0.4% on site, towing 3.6%.
- 這裡假設派工已經避開封閉的點。如果照樣派車去，損失會大得多，見 [W21](W21-move-or-repair.md) 和 [W24](W24-deadlines.md)。Dispatch is assumed to avoid closed stops; otherwise losses are far larger, see W21 and W24.

## 3. 更新出錯 · When an update is bad

安裝 12 小時後失敗率變 5 倍；13 人，U9。每欄和同樣地圖、不更新的工廠相比。Five times the failures from 12 hours after installation; 13 people, U9. Each column against the same floor without an update.

| 做法 What is done | 沒有地圖 No map | 原地修 On site | 先拖走 Tow |
|---|---|---|---|
| U9，保留 30 台 30 held back | 19.8% | **27.9%** | 28.2% |
| ＋40 台在等就叫 26 人 and help | 2.2% | 6.5% | 4.1% |
| U9，保留 200 台 200 held back | 3.6% | 6.7% | 6.8% |
| **保留 200 台＋叫人 both** | 0.5% | **2.1%** | **1.2%** |

- **兩種做法要一起用。** 有地圖時，單獨用任何一種都還會損失 4% 到 7%。**Use both**: with a floor, either one alone still loses 4 to 7%.
- **塞車也會讓錯誤更晚被發現。** 機器人被擋住就做得少、失敗也少，證據因此累積得慢：U9 擋下的班次由 72% 降到 38%。**Traffic also hides the bug**: robots that are held up do less and so fail less, and the evidence grows more slowly. U9 stops it in 38% of runs instead of 72%.
- **維修人力塞滿時，先拖走沒有用，** 因為沒有人去拖。**Towing does not help once the crew is swamped**, since nobody is free to tow.
- 失敗率加倍的版本：U9 由 2.8% 變 4.3%，帳面故障率正確的 U5 由 0.2% 變 0.6%。好版本仍然沒有代價。A version failing twice as often costs 4.3% instead of 2.8% with U9, and 0.6% instead of 0.2% with U5 and a correct rate. Good versions still cost nothing.

## 限制 · Limits

- 每區是同一種場地，區和區之間不通車。Every area has the same layout, and robots do not cross between areas.
- 曲線用平均值；同樣停幾台，停在哪裡差別很大。The curves are averages; where robots stand makes a large difference.
- 一區以 80 台在場來量。充電造成的進出沒有算進交通。Curves are for 80 robots at work; trips to the chargers are not part of the traffic.
- 斷線、等零件、在路上安裝的機器人也算擋路，但這些情境在這裡沒有測。Robots that are offline, wait for a part or install on the road also count as in the way, but those cases were not tested here.
- [Dashboard](../../dashboard/index.html) 可在「停下的機器人」選擇擋路，用的是同樣的曲線。單次結果跳動較大，好版本常顯示「不確定」。The dashboard has these curves under "robots that stop"; single runs are noisier with them, so a good version often shows as unclear.

## 重現 · Reproduce

    python3 -m experiments.w26_joined

四核心約 1 小時。About an hour on four cores.

[w26_claims.csv](../../results/w26_claims.csv) · [w26_checks.csv](../../results/w26_checks.csv) · [w26_curves.csv](../../results/w26_curves.csv) · [w26_staff.csv](../../results/w26_staff.csv) · [w26_updates.csv](../../results/w26_updates.csv)
