# 換成雙向道，結論還成立嗎？· Do the findings survive on two-way roads?

> **更新 Update（2026-12-30）：** 真正的分界是道路之間有沒有貨架，不是單行或雙向。見 [W28](W28-last-questions.md)。What matters is storage between the roads, not one-way or two-way.

> **更新 Update（2026-12-29）：** 「只有一個出口的格子造成差距」這個推論大致不對：幾乎到處都能迴轉後，1 人先移開仍多 2.5–6.3%。見 [W27](W27-loose-ends.md)。The guess that cells with a single way out cause the gap was mostly wrong: with turning at every cell, one person moving first still does 2.5 to 6.3% more.

> **更正 Correction（2026-12-27）：** 第二版模型的結果：先移開仍較好，但好處小很多，修 2 分鐘以內則差不多。本頁假設移開只要 1 分鐘且一定成功，也會照樣派車去故障點，所以高估了差距。見 [W21](W21-move-or-repair.md)。A second model finds that moving first is still better, but by much less, and about equal for repairs of up to 2 minutes. This page assumes quick, certain moves and still sends robots to failed cells, which overstates the gap.

W9 到 W14 的塞車結論都來自同一個場地：20 × 20 格，全部單行道。這裡換一個場地，重測四個結論。機器人、任務、故障、人員、充電和走法都不變。判定標準在正式種子執行前就寫好。所有輸入皆為假設。

Every traffic finding from W9 to W14 came from one floor: 20 × 20 cells, all roads one-way. Here four of them are tested on another floor. Robots, jobs, failures, staff, charging and routes are unchanged. The rules were written before the published seeds were run. Every input is an assumption.

| 結論 Claim | 結果 Result | 數字 Numbers |
|---|---|---|
| A 台數過多時產量下降 Output peaks, then falls | **成立 4/4** Holds | 高峰 40–50 台，120 台時少 48–61% Peak at 40–50 robots; 48–61% less at 120 |
| B 人數相同時，先移開較好 Same staff: moving first wins | **成立 18/18** Holds | 每小時多 49–307 個任務 49–307 more jobs an hour |
| C1 不繞路時，1 人先移開勝過 2 人原地 Fixed routes: one clearing beats two on site | **成立 3/3** Holds | 多 9–16% more |
| C2 避塞車時，兩者打平 Avoiding queues: a tie | **不成立 0/3** No | 1 人先移開仍多 3–7% One clearing is still 3–7% better |
| D 故障的代價遠大於停機時間 A failure costs far more than its down time | **成立 3/3** Holds | 15–35 倍 times |

**最重要的改變是 C2。** W14 的「打平」換了場地就不成立。**The change that matters is C2:** W14's tie did not carry over to this floor.

走法同 W14 · Routes as in W14: **N1** 不繞路 fixed，**N2** 繞開故障車 avoid failed robots，**N3** 也避開塞車 also avoid queues.

## 場地 · The floor

- 同樣是 20 × 20 格、兩個出入口在同樣位置。橫向四條路、縱向四條路，中間是 4 × 4 格的貨架區。Same 20 × 20 area and the same two doors. Four roads across and four down, with storage blocks of 4 × 4 cells between them.
- **每條路有兩個方向相反的車道，靠右走。** 路口的四格是一個小圓環。可走的格子從 400 格變成 256 格。**Each road has two lanes in opposite directions; robots keep right.** The four cells of a crossing are a small roundabout. There are 256 road cells instead of 400.
- 這裡的「雙向道」是兩條相反方向的單向車道，不是 AGV 文獻中的「雙向路網」（同一條車道可以對開）。"Two-way" here means two one-way lanes side by side, not the "bidirectional path" of the AGV literature, where one lane carries both directions.
- **不會迎面相撞。** 兩台機器人不能在同一車道互換位置，所以每條車道只有一個方向。路段中間可以迴轉到對面車道，但只在標示的格子，每處只能單向。**Robots never meet head on.** Two robots cannot swap places in one lane, so each lane has one direction. Between crossings a robot may turn round into the other lane, but only at marked cells, each used one way.
- 因此任何一圈互等的機器人至少四台，用 W9 的規則解開：每 20 秒檢查，整圈同時前進一格。So every ring of waiting robots has at least four, and W9's rule applies: at each 20-second check the whole ring moves on by one cell.
- 選這個設計，是因為它像真實倉庫的走道，又能繞過故障車，而且模擬規則不用改。This design was chosen because it resembles warehouse aisles, lets robots go round a failed one, and needs no new traffic rules.
- 26、38、51 台的密度（每格台數）等於 W14 的 40、60、80 台。26, 38 and 51 robots have the same number of robots per road cell as W14's 40, 60 and 80.

## 1. 台數仍有高峰 · Fleet size still has a peak (E67)

![台數 Fleet size](../../results/w19_fleet.svg)

每小時完成任務，30 班平均，粗體是最高。最後一欄 ± 是同種子差異的 95% 信賴區間。Mean jobs per hour over 30 shifts, highest in bold. ± is the 95% interval of same-seed differences.

| 設定 Setting | 走法 Route | 20 | 30 | 40 | 50 | 60 | 70 | 80 | 100 | 120 | 高峰減 120 台 Peak minus 120 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 只有塞車 traffic only | N1 | 1,096 | 1,516 | **1,784** | 1,724 | 1,420 | 1,115 | 931 | 784 | 693 | +1,090 ±17 |
| 加充電 + charging | N1 | 887 | 1,262 | 1,574 | **1,769** | 1,745 | 1,565 | 1,289 | 943 | 813 | +956 ±18 |
| 加故障，原地 + failures, on site | N1 | 796 | 1,083 | 1,279 | **1,393** | 1,393 | 1,254 | 1,113 | 848 | 729 | +665 ±48 |
| 加故障，先移開 + failures, move first | N1 | 868 | 1,230 | 1,513 | **1,689** | 1,686 | 1,532 | 1,254 | 946 | 797 | +892 ±25 |
| 加故障，原地 + failures, on site | N3 | 837 | 1,167 | 1,417 | 1,603 | 1,713 | 1,817 | **1,844** | 1,809 | 1,699 | +145 ±40 |
| 加故障，先移開 + failures, move first | N3 | 868 | 1,236 | 1,543 | 1,794 | 1,982 | 2,111 | 2,205 | **2,226** | 2,012 | +214 ±20 |

- **不繞路時，高峰在 40–50 台，再多就大減。** 換算成每 100 格約 16–20 台，和單行道的 15–20 台差不多。**With fixed routes output peaks at 40–50 robots and then collapses.** That is about 16–20 per 100 road cells, close to 15–20 on the one-way floor.
- **避開塞車時，高峰延後到 80–100 台。** 之後仍然下降，但慢得多。這兩列只報告，不列入判定。**When robots avoid queues the peak moves to 80–100** and the fall is much gentler. These two rows are reported, not judged.

## 2. 先清路在每種情況都較好 · Clearing first wins every time (E68)

![先清路 Clearing first](../../results/w19_clearing.svg)

1 人先移開，對 2 人原地修理。每小時完成任務，平均。One person moving first against two on site, mean jobs per hour.

| 台數 Robots | 走法 Route | 1 人先移開 1, move first | 2 人原地 2, on site | 差距 Difference | 差距 % | 單行道 One-way (W14) | 班數 Shifts |
|---|---|---|---|---|---|---|---|
| 26 | N1 不繞 fixed | 1,061 | 969 | +92 ±22 | +9.5% | +11.1% | 30 |
| 26 | N2 繞故障 around | 1,081 | 1,029 | +52 ±17 | +5.1% | +5.3% | 30 |
| 26 | N3 避塞車 queues | 1,084 | 1,049 | +34 ±6 | +3.3% | +0.3% | 100 |
| 38 | N1 不繞 fixed | 1,406 | 1,250 | +156 ±28 | +12.5% | +13.4% | 30 |
| 38 | N2 繞故障 around | 1,436 | 1,342 | +94 ±21 | +7.0% | +8.3% | 30 |
| 38 | N3 避塞車 queues | 1,440 | 1,372 | +68 ±12 | +4.9% | -0.1% | 100 |
| 51 | N1 不繞 fixed | 1,620 | 1,394 | +226 ±42 | +16.2% | +18.6% | 30 |
| 51 | N2 繞故障 around | 1,645 | 1,499 | +145 ±36 | +9.7% | +11.4% | 30 |
| 51 | N3 避塞車 queues | 1,728 | 1,613 | +115 ±19 | +7.1% | -0.1% | 100 |

- **不避塞車時，優勢和單行道差不多。** **With N1 and N2 the advantage is much like the one-way floor's.**
- **避塞車時，單行道打平，雙向道仍是先清路較好。** 台數越多，差距越大。26 台的差距是 3.3%，剛超過事先訂的 3%，信賴區間也跨過 3%；38 和 51 台則很明確。**With N3 the one-way floor gives a tie, but here clearing first still wins,** by more in larger fleets. At 26 robots the gain of 3.3% only just passes the 3% limit set in advance, and its interval reaches below it; at 38 and 51 it is clear.

人數相同時，先移開比原地修理每小時多幾個任務。Extra jobs per hour from moving first, same number of people:

| 台數 Robots | 走法 Route | 1 人 1 person | 2 人 2 people |
|---|---|---|---|
| 26 | N1 不繞 fixed | +104 ±21 | +121 ±24 |
| 26 | N2 繞故障 around | +72 ±18 | +70 ±17 |
| 26 | N3 避塞車 queues | +55 ±14 | +49 ±12 |
| 38 | N1 不繞 fixed | +185 ±29 | +216 ±33 |
| 38 | N2 繞故障 around | +143 ±23 | +148 ±23 |
| 38 | N3 避塞車 queues | +106 ±24 | +95 ±21 |
| 51 | N1 不繞 fixed | +259 ±39 | +307 ±45 |
| 51 | N2 繞故障 around | +195 ±36 | +238 ±38 |
| 51 | N3 避塞車 queues | +190 ±31 | +214 ±31 |

## 3. 為什麼避塞車也救不回來 · Why avoiding queues is not enough here (E68)

2 人原地修理，機器人被故障車堵住的時間占比。Two people on site: share of robot time spent stuck behind a failed robot.

| 台數 Robots | 走法 Route | 雙向道：繞不過去 Two-way: no way round | 目的地被擋 At destination | 單行道：繞不過去 One-way: no way round | 目的地被擋 At destination |
|---|---|---|---|---|---|
| 26 | N1 不繞 fixed | 8.3% | 0.7% | 9.8% | 1.7% |
| 26 | N2 繞故障 around | 2.1% | 2.8% | 0.5% | 5.9% |
| 26 | N3 避塞車 queues | 1.5% | 1.9% | 0.4% | 2.1% |
| 38 | N1 不繞 fixed | 9.8% | 1.9% | 13.0% | 2.5% |
| 38 | N2 繞故障 around | 3.8% | 3.3% | 0.9% | 8.7% |
| 38 | N3 避塞車 queues | 2.7% | 2.4% | 0.5% | 3.7% |
| 51 | N1 不繞 fixed | 11.9% | 2.3% | 13.9% | 3.4% |
| 51 | N2 繞故障 around | 5.5% | 4.3% | 1.1% | 10.2% |
| 51 | N3 避塞車 queues | 4.2% | 4.2% | 0.7% | 5.2% |

- **雙向道上，更多機器人被關在故障車後面。** 避塞車時，「繞不過去」占 1.5–4.2%，單行道只有 0.4–0.7%。**On two-way roads more robots are trapped behind a failed one.** With N3, "no way round" takes 1.5–4.2% of robot time against 0.4–0.7% on the one-way floor.
- 可能的原因：這裡 256 格中有 112 格（44%）只有一個出口，單行道場地 400 格中只有 40 格（10%）。前面那格故障，後面的機器人就出不去。兩個場地還有其他差別，所以這是推論，沒有單獨驗證。A likely reason: 112 of the 256 cells here (44%) have a single way out, against 40 of 400 (10%) on the one-way floor. When the cell ahead fails, the robot behind cannot leave. The floors differ in other ways too, so this is reasoning, not a separate test.
- 如果推論正確，除了機器人會不會避塞車，也要看場地有沒有第二條出路。If so, it matters not only whether robots avoid queues but whether the floor offers a second way out.

## 4. 故障的代價仍是擋路 · A failure still costs road space (E69)

2 人原地修理，和沒有故障相比。Two people on site, compared with no failures. 判定只看 N1。Only N1 is judged.

| 台數 Robots | 走法 Route | 沒有故障 No failures | 2 人原地 2, on site | 產量少掉 Output lost | 故障與維修時間 Down time | 倍數 Times | 被堵 Blocked |
|---|---|---|---|---|---|---|---|
| 26 | N1 不繞 fixed | 1,119 | 969 | 13.4% | 0.91% | 15 | 17% |
| 26 | N2 繞故障 around | 1,119 | 1,029 | 8.0% | 0.96% | 8 | 13% |
| 26 | N3 避塞車 queues | 1,108 | 1,044 | 5.7% | 0.98% | 6 | 12% |
| 38 | N1 不繞 fixed | 1,520 | 1,250 | 17.8% | 0.74% | 24 | 25% |
| 38 | N2 繞故障 around | 1,520 | 1,342 | 11.8% | 0.80% | 15 | 21% |
| 38 | N3 避塞車 queues | 1,512 | 1,389 | 8.1% | 0.82% | 10 | 18% |
| 51 | N1 不繞 fixed | 1,773 | 1,394 | 21.4% | 0.61% | 35 | 34% |
| 51 | N2 繞故障 around | 1,773 | 1,499 | 15.4% | 0.67% | 23 | 31% |
| 51 | N3 避塞車 queues | 1,845 | 1,604 | 13.1% | 0.70% | 19 | 26% |

- **機器人故障和維修的時間不到 1%，產量卻少 13–21%（不繞路）。** 會避塞車時少 6–13%，仍是停機時間的 6–19 倍。**Robots are down for under 1% of the time, yet output falls 13–21% with fixed routes.** Avoiding queues cuts that to 6–13%, still 6–19 times the down time.

## 相關研究 · Related work

業界和學界的做法，以及和這裡的差別：[參考文獻 references](../references/W09-W17.md) 的 W9 與 W12＋W14。What others do and how this differs: sections W9 and W12+W14.

## 限制 · Limitations

- 人員走進場地時，沒有封閉周圍道路；移開的故障車也不占用道路。兩者都還沒測，可能改變「先移開」的結果。Roads around people on the floor stay open, and a failed robot being moved takes no road space. Neither was tested, and both may change the result for moving first.
- 台數高峰只適用於「前一格空了才能進」的移動規則。論文中的規劃方法多半允許緊跟前車，高峰會延後很多。The peak in fleet size holds for robots that enter a cell only once it is empty. Planning papers mostly allow following, which moves the peak far out.
- 只多測了一個場地。兩個場地都成立，不代表所有場地都成立。This adds one floor. Holding on two floors is not holding on all.
- 兩個場地同時差在車道方向、格數、貨架和路程，無法說是哪一項造成差異。The floors differ in lanes, number of cells, storage and distances at once, so a difference cannot be put down to one of them.
- 迴轉只在標示的格子、每處單向，是為了避免迎面互卡的假設。如果到處都能迴轉或能借對向車道超車，被關住的機器人會變少，C2 可能又變成打平。Turning only at marked cells, one way each, is an assumption that avoids head-on pairs. If robots could turn anywhere or overtake through the other lane, fewer would be trapped and C2 might be a tie again.
- 取貨和卸貨都在車道上，會擋路，同 W9。Pickup and drop-off happen in the lane and block it, as in W9.
- 「塞車算 5 步」沿用 W14，沒有為這個場地重選。The queue weight of 5 is W14's and was not chosen again for this floor.
- 3% 的打平標準是自訂的。The 3% limit for a tie is our own choice.
- 沒有重測 W13 的 10 種假設改變，也沒有測派工規則和鎖死班數（W9 第 1、3 節）。W13's ten changed assumptions and W9's dispatch and deadlock results (its sections 1 and 3) were not repeated here.
- 單行道的「避塞車」沒有測 80 台以上，所以高峰延後是否也發生在那裡，不清楚。The one-way floor was never run with N3 above 80 robots, so whether its peak also moves is unknown.

## 重現 · Reproduce

    python3 -m experiments.w19_two_way

四核心約 8 分鐘（29 分鐘 CPU 時間），電腦忙時更久。About 8 minutes on four free cores (29 minutes of CPU time), longer on a busy machine.

[w19_shifts.csv](../../results/w19_shifts.csv) · [w19_claims.csv](../../results/w19_claims.csv) · [w19_sizes.csv](../../results/w19_sizes.csv) · [w19_clearing.csv](../../results/w19_clearing.csv) · [w19_costs.csv](../../results/w19_costs.csv) · [EXPERIMENTS.md](../EXPERIMENTS.md)
