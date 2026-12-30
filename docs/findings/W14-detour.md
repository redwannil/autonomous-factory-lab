# 機器人會繞路，還要先清路嗎？· If robots can detour, does clearing the road still matter?

> **更新 Update（2026-12-30）：** 「打平」是這個場地的特例：每格都是路口、沒有貨架。道路之間有貨架時，1 人先移開多 6.9–9.9%。見 [W28](W28-last-questions.md)。The tie is special to this floor, where every cell is a crossing. With storage between the roads, one person moving first does 6.9 to 9.9% more.

> **更新 Update（2026-12-29）：** 單行道、避塞車時，產量升到約 120 台，之後持平或微升。見 [W27](W27-loose-ends.md)。With robots that avoid queues, output on the one-way floor rises to about 120 robots and then stays level or rises slightly.

> **更正 Correction（2026-12-27）：** 第二版模型的結果：先移開仍較好，但好處小很多，修 2 分鐘以內則差不多。本頁假設移開只要 1 分鐘且一定成功，也會照樣派車去故障點，所以高估了差距。見 [W21](W21-move-or-repair.md)。A second model finds that moving first is still better, but by much less, and about equal for repairs of up to 2 minutes. This page assumes quick, certain moves and still sends robots to failed cells, which overstates the gap.

W12 說「1 人先移開故障車，勝過 2 人原地修理」，但那裡的機器人從不繞路。這裡讓它們繞，重測這個結論。場地、人員、充電都和 W12 相同。所有輸入皆為假設。

W12 found that one person moving failed robots first beats two repairing on site, but its robots never went round anything. Here they can. Floor, staff and charging are W12's. Every input is an assumption.

- **N1 不繞路 Fixed**：同 W12 · as W12
- **N2 繞開故障車 Around**：不走已知有故障車的格子 · avoids cells where a robot is known to have failed
- **N3 也避開塞車 Queues**：再把每台停住的機器人算成多走 5 步 · also counts each standing robot as 5 extra moves

## 1. 結論變成有條件 · The conclusion becomes conditional (E55)

![先清路 Clearing first](../../results/w14_clearing.svg)

每小時完成任務，平均。± 是同種子差異的 95% 信賴區間；30 班分不出高下時，加到 100 班。Mean jobs per hour. ± is the 95% interval of same-seed differences; pairs unclear with 30 shifts were run with 100.

| 台數 Robots | 走法 Route | 1 人先移開 1, move first | 2 人原地 2, on site | 差距 Difference | 班數 Shifts | 結果 Result |
|---|---|---|---|---|---|---|
| 40 | N1 不繞 fixed | 1,736 | 1,562 | +174 ±45 | 30 | **先清路較好 Clearing** |
| 40 | N2 繞故障 around | 1,785 | 1,695 | +90 ±31 | 30 | **先清路較好 Clearing** |
| 40 | N3 避塞車 queues | 1,755 | 1,751 | +5 ±11 | 100 | 分不出 No clear difference |
| 60 | N1 不繞 fixed | 2,256 | 1,990 | +266 ±58 | 30 | **先清路較好 Clearing** |
| 60 | N2 繞故障 around | 2,372 | 2,190 | +181 ±52 | 30 | **先清路較好 Clearing** |
| 60 | N3 避塞車 queues | 2,342 | 2,345 | -2 ±25 | 100 | 分不出 No clear difference |
| 80 | N1 不繞 fixed | 2,494 | 2,102 | +392 ±86 | 30 | **先清路較好 Clearing** |
| 80 | N2 繞故障 around | 2,638 | 2,367 | +271 ±76 | 30 | **先清路較好 Clearing** |
| 80 | N3 避塞車 queues | 2,714 | 2,718 | -3 ±36 | 100 | 分不出 No clear difference |

- **機器人不避塞車時，結論成立；會避開時，兩者打平。** N3 的差距都在誤差內，所以不能再說「先清路勝過多一個人」，只能說「大約抵得上多一個人」。**It holds while robots ignore traffic and becomes a tie when they avoid it.** With N3 every difference is within its margin: clearing first is worth about one extra person, not more.
- **人數相同時，先清路每次都較好。** 9 種情況、1 人或 2 人，共 18 次比較全部明確。**With the same number of people, clearing first won all 18 comparisons.**

人數相同時，先移開比原地修理每小時多幾個任務。Extra jobs per hour from moving first, same number of people:

| 台數 Robots | 走法 Route | 1 人 1 person | 2 人 2 people |
|---|---|---|---|
| 40 | N1 不繞 fixed | +228 ±39 | +274 ±39 |
| 40 | N2 繞故障 around | +152 ±29 | +161 ±27 |
| 40 | N3 避塞車 queues | +64 ±18 | +56 ±12 |
| 60 | N1 不繞 fixed | +395 ±48 | +530 ±56 |
| 60 | N2 繞故障 around | +339 ±49 | +389 ±43 |
| 60 | N3 避塞車 queues | +168 ±31 | +147 ±26 |
| 80 | N1 不繞 fixed | +548 ±63 | +704 ±59 |
| 80 | N2 繞故障 around | +466 ±67 | +622 ±98 |
| 80 | N3 避塞車 queues | +240 ±44 | +252 ±38 |

## 2. 為什麼繞路救不回全部 · Why detours do not recover everything (E56)

2 人原地修理。右邊四欄是機器人被堵住的時間，依最前面那台為什麼不動來分。Two people on site. The last four columns split blocked robot time by why the robot at the front stands still.

| 台數 Robots | 走法 Route | 每小時完成 Jobs/h | 因故障少掉 Lost to failures | 繞不過去 No way round | 目的地被擋 At destination | 還沒發現 Not noticed | 一般塞車 Other |
|---|---|---|---|---|---|---|---|
| 40 | N1 不繞 fixed | 1,562 | 327 | 9.8% | 1.7% | 0.0% | 8.2% |
| 40 | N2 繞故障 around | 1,695 | 194 | 0.5% | 5.9% | 0.0% | 8.2% |
| 40 | N3 避塞車 queues | 1,760 | 76 | 0.4% | 2.1% | 0.0% | 8.4% |
| 60 | N1 不繞 fixed | 1,990 | 665 | 13.0% | 2.5% | 0.0% | 13.2% |
| 60 | N2 繞故障 around | 2,190 | 465 | 0.9% | 8.7% | 0.0% | 14.0% |
| 60 | N3 避塞車 queues | 2,350 | 175 | 0.5% | 3.7% | 0.0% | 13.5% |
| 80 | N1 不繞 fixed | 2,102 | 1,072 | 13.9% | 3.4% | 0.0% | 22.1% |
| 80 | N2 繞故障 around | 2,367 | 807 | 1.1% | 10.2% | 0.0% | 22.9% |
| 80 | N3 避塞車 queues | 2,723 | 299 | 0.7% | 5.2% | 0.0% | 18.9% |

- **繞路解決了「繞不過去」，卻露出「目的地被擋」。** 60 台時，前者從 13.0% 降到 0.9%，後者從 2.5% 升到 8.7%。要去的地方正好停著故障車，怎麼繞都沒用，只能等人清開。**Detours fix the road but not the destination.** At 60 robots, time with no way round falls from 13.0% to 0.9% while time stuck behind a failed robot at the destination rises from 2.5% to 8.7%. No route helps when the failed robot stands where you need to go.
- **台數越多，單純繞路越不夠。** N2 救回的損失，40 台約 41%，80 台只有約 25%。**Simple detours help less in larger fleets**: N2 recovers about 41% of the loss at 40 robots but only 25% at 80.
- **30 秒才發現故障，幾乎沒有影響。** 這和原本的猜測不同，因為 30 秒遠短於等人和修理的 12 分鐘。**The 30 seconds before a failure is noticed hardly matter**, against an earlier guess: walking and repair take 12 minutes.

## 3. 避開塞車不是免費的 · Avoiding queues has a price

沒有故障時每小時完成任務。Jobs per hour with no failures.

| 台數 Robots | N1 | N2 | N3 |
|---|---|---|---|
| 40 | 1,889 | 1,889 | 1,836 |
| 60 | 2,655 | 2,655 | 2,525 |
| 80 | 3,174 | 3,174 | 3,023 |

沒有故障時，N3 反而少約 3–5%。它選定一條路就照著走，而 N1 在兩條一樣短的路中，隨時走空的那條。這也表示 N3 還不是最好的路線規劃。Without failures N3 delivers about 3–5% less: it commits to one path, while N1 takes whichever of two equally short ways is free. N3 is therefore not the best possible planner.

## 相關研究 · Related work

業界和學界的做法，以及和這裡的差別：[參考文獻 references](../references/W09-W17.md)。What others do and how this differs.

## 限制 · Limitations

- 人員走進場地時，沒有封閉周圍道路；移開的故障車也不占用道路。兩者都還沒測，可能改變「先移開」的結果。Roads around people on the floor stay open, and a failed robot being moved takes no road space. Neither was tested, and both may change the result for moving first.
- 移開的機器人不再影響交通；道路研究發現，停在路肩的車仍會降低容量。Moved robots no longer affect traffic, yet road studies find that vehicles on the shoulder still reduce capacity.
- 「排隊算 5 步」是用另一組種子（1000–1009）選出來的，挑對「2 人原地修理」最有利的值，也就是對原結論最嚴格。The weight of 5 was chosen on separate seeds for the largest output of two people on site, the strictest choice for the claim.
- N2 和 N3 是簡單的規劃，不是現有的多機路徑規劃方法。更好的規劃可能讓原地修理反過來勝出。Both are simple planners, not established multi-robot path planning. A better one might put on-site repair ahead.
- 派工不會避開目的地被擋的任務。Dispatch still hands out jobs whose cells are blocked.
- 仍是同一個單行道場地。[W19](W19-two-way.md) 換成雙向道後，1 人先移開仍勝過 2 人原地，沒有打平。Same one-way floor. On two-way roads in W19 one person clearing first still beats two on site; there is no tie.
- 各台前方原因只看第一條可走的路，是近似。Causes follow each robot's first choice of cell and are approximate.
- 沒有重測 W13 的 10 種假設改變。W13's ten changed assumptions were not repeated with detours.

## 重現 · Reproduce

    python3 -m experiments.w14_detour

四核心約 13 分鐘。About 13 minutes on four cores.

[w14_shifts.csv](../../results/w14_shifts.csv) · [w14_verdicts.csv](../../results/w14_verdicts.csv) · [w14_summary.csv](../../results/w14_summary.csv) · [w14_tuning.csv](../../results/w14_tuning.csv) · [EXPERIMENTS.md](../EXPERIMENTS.md)
