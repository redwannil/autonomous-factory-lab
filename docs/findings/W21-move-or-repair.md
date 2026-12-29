# 故障車：先移開，還是原地修？第二版 · Move a failed robot or repair it there? Second model

> **更新 Update（2026-12-29）：** 「1 人拖走抵得上 2 人原地修」已在這個模型重測，成立。見 [W27](W27-loose-ends.md)。One person towing against two on site has now been retested in this model, and holds.

W12、W14、W19 說先移開比較好，但假設移開只要 1 分鐘、一定成功、人不擋路。讀過文獻後，這裡用新模型重測。判定規則在正式種子執行前寫好，但寫的時候已看過試跑結果。所有輸入皆為假設。

W12, W14 and W19 found that moving first is better, but assumed that a move takes 1 minute, always works and that people block nobody. After reading the literature this is a new model. The rules were written before the published seeds were run, but after seeing trial runs. Every input is an assumption.

| 結論 Claim | 結果 Result |
|---|---|
| A 修 10 分鐘以上，拖走較好；修 1 分鐘，沒有較好 Towing is better from 10 min of repair, not at 1 min | **成立** Holds |
| B 人員禁區越大，拖走的好處越大 Towing gains more with a larger closed zone | **成立** Holds |
| C 原地修時，不派車去封閉點的好處，大於改成拖走 Avoiding closed stops gains more than towing does | **成立** Holds |
| D 換掉任何一個設定，原地修都不會明顯較好（修 10 分鐘）No single change makes on-site repair clearly better at 10 min | **成立** Holds，19 較好 better、2 分不出 unclear |

**最重要的是 C：先管好派工，再談移車。Most important is C: fix dispatch first, then think about towing.**

## 1. 派工的影響最大 · Dispatch matters most

![派工 Dispatch](../../results/w21_dispatch.svg)

少掉的產量，平均修 10 分鐘。Output lost; repairs take 10 minutes on average.

| 封閉點的任務 Jobs at closed stops | 原地修 On site | 拖走 Tow | 推到路邊 Push aside |
|---|---|---|---|
| **避開**，先做別處 Avoid: work elsewhere | 3.0% | **1.6%** | 2.5% |
| **延後**，解封後一起做 Later: all at once when it opens | 8.7% | 3.1% | 7.7% |
| **照派** Send robots all the same | 16.1% | 5.7% | 14.8% |

- 原地修時，由照派改成避開多 13.0% ±2.5% 的產量；派工做好後再改成拖走，只多 1.5% ±0.5%。With on-site repair, avoiding closed stops gains 13.0% ±2.5%; once that is done, towing adds 1.5% ±0.5%.
- **派工沒做好時，拖走看起來很值得（+10.3%）。** 大部分其實是在補派工的洞。**With poor dispatch, towing looks very good, +10.3%.** Most of that makes up for the dispatch.
- 只改派工，仍比只改拖車好 2.7% ±1.3%。Changing only the dispatch still beats changing only to towing, by 2.7% ±1.3%.
- **「延後」也會塞車：** 解封的瞬間，幾十台車一起開往同一格。**Waiting is not enough:** when the stop opens, dozens of robots head for one cell.
- 「避開」假設別處永遠有工作，也沒有算延後交貨的代價。[W24](W24-deadlines.md) 拿掉這個假設後，派工的好處更大。Avoiding assumes that there is always work elsewhere, and ignores the cost of late jobs. W24 drops that assumption and finds a larger gain.
- 封閉故障區、不讓車進去，不是新做法，已有專利（例如 [US 11529975](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/11529975)）。Closing the area round a failed robot is not new and is patented.

## 2. 修多久才值得拖走？· How long must a repair be?

![維修時間 Repair time](../../results/w21_repair.svg)

拖走比原地修多的產量（占無故障產量），± 是 95% 區間，30 班。粗體：明確不同。Output gained by towing over on-site repair, in % of output without failures, 30 shifts. Bold: clearly different.

| 平均維修 Mean repair | 沒有禁區 No zone | 四周 1 格 1 cell | 四周 3 格 3 cells | 全場停 Whole floor stops |
|---|---|---|---|---|
| 1 分 min | −0.1 ±0.1 | **−0.2 ±0.2** | −0.2 ±0.2 | **+1.3 ±0.7** |
| 2 分 min | 0.0 ±0.2 | +0.1 ±0.2 | −0.1 ±0.2 | **+2.5 ±0.8** |
| 5 分 min | **+0.4 ±0.2** | **+0.7 ±0.2** | **+1.0 ±0.5** | **+6.6 ±1.5** |
| 10 分 min | **+0.9 ±0.3** | **+1.5 ±0.5** | **+2.6 ±0.7** | **+10.7 ±3.8** |
| 20 分 min | **+1.4 ±0.4** | **+3.4 ±1.1** | **+6.8 ±1.4** | **+16.5 ±4.6** |
| 40 分 min | **+2.7 ±1.0** | **+5.8 ±1.6** | **+10.7 ±2.3** | **+23.0 ±5.1** |

- **2 分鐘以內差不多，5 分鐘以上拖走較好。** 地鐵研究的搜尋摘要也說修得快時原地處理較好，門檻約 10 分鐘（原文還沒讀到）。**About equal up to 2 minutes; towing is better from 5.** Search extracts of a metro study also say that quick repairs are better done in place, with a limit near 10 minutes (original not read).
- **「人在場就全場停」是最貴的規則：** 修 10 分鐘就少 19–30%。**Stopping the whole floor while people are on it costs most**: 19–30% at 10 minutes.
- **推到路邊沒有想像中好。** 人在路邊修，禁區仍蓋住道路；禁區 3 格時沒有比原地修好。**Pushing aside disappoints**: the zone round the person beside the road still covers the road. With 3 cells it is no better than on-site repair.

## 3. 改變設定 · Other settings (10 min, 1 cell)

- **抓住故障車要 8 分鐘時，拖走就沒有好處**（−0.1% ±0.5%）。3 分鐘時仍有 1.1%。**If getting hold of the robot takes 8 minutes, towing gains nothing**; at 3 minutes still 1.1%.
- 30% 的車移不動、慢速拖行、1 或 4 位人員、60 或 140 台、兩種規劃方法、三種場地：拖走都較好，多 0.5–2.3%。30% that cannot be moved, slow towing, 1 or 4 staff, 60 or 140 robots, both planners and all three floors: towing is better by 0.5–2.3%.
- 小停頓加硬體故障（平均 2 分與 60 分）：多 3.7% ±1.9%。Small stops mixed with hardware failures: +3.7% ±1.9%.
- 不可緊跟時分不出來（+1.9% ±3.2%），因為全場本來就卡住。Without following no difference can be seen; that floor is jammed anyway.

## 4. 對舊結論的影響 · What this changes

- **「先移開較好」方向不變，好處小很多，而且修很快時不成立。** **Moving first is still better, but by much less, and not for quick repairs.**
- **「1 人先移開抵得上第二個人」沒有在這裡重測。** 只知道這裡人數影響很小：原地修由 1 人加到 4 人，損失只由 3.7% 降到 3.0%。**"One person moving first is worth a second person" was not retested.** Staff matter little here: from 1 to 4 people the loss on site goes only from 3.7% to 3.0%.
- **「故障的代價遠大於停機」較弱：** 原地修損失 3.0%，停機 0.4%，約 7 倍；W19 固定路線是 15–35 倍。**A failure still costs more than its down time, but less so**: about 7 times, against 15–35 in W19 with fixed routes.
- 我們在舊模型上加了「避開故障點」，用 8 組試跑種子檢查：固定路線幾乎不變；會避塞車的單行道，2 人原地修的損失由 8.9% 降到 4.4%。這是快速檢查，沒有列入正式結果。A quick check of the old model with 8 trial seeds: avoiding failed cells hardly changes fixed routes, but halves the loss on the one-way floor with robots that avoid queues, 8.9% to 4.4%. It is not a published result.

## 5. 模型 · The model

- 雙向道場地，108 個停靠點在路邊，100 台、2 人、PIBT。人走進場 2 分鐘。Two-way floor, 108 stops beside the road, 100 robots, 2 staff, PIBT; 2 minutes' walk.
- 每台平均每運轉 50 小時故障一次，行走中也會；維修時間是對數常態分布。每班約 7 次故障。One failure per 50 operating hours, also while moving; lognormal repairs; about 7 failures a shift.
- 拖走：抓車 1 分鐘，再以半速沿路拖到最近的出入口，其他車要讓。Towing: 1 minute to get hold, then half speed along the road to the nearest gate, others give way.
- **試跑時修掉四個會誇大損失的問題**，都是讀文獻或查異常時發現：派車去封閉點、任務在封閉點累積、等待的車變成路障、人已離場仍全場停。修之前，原地修看起來少 20%。**Four faults that inflated losses were fixed during trials**: robots sent to closed stops, jobs piling up there, waiting robots standing as obstacles, and the floor stopped after people had left. Before that, on-site repair seemed to cost 20%.

## 限制 · Limits

- 移開時間、禁區大小都不是實測。全部是合成假設。Moving times and zones are not measured; everything is synthetic.
- 沒有充電、沒有轉彎時間、沒有算人力成本和安全風險。No charging, turning time, labour cost or safety risk.
- 每次只改一個設定，組合沒有測。Settings were changed one at a time.

## 重現 · Reproduce

    python3 -m experiments.w21_move_or_repair

四核心約 40 分鐘。About 40 minutes on four cores.

[w21_claims.csv](../../results/w21_claims.csv) · [w21_summary.csv](../../results/w21_summary.csv) · [w21_shifts.csv](../../results/w21_shifts.csv) · [文獻 References](../references/fulltext-failures.md)
