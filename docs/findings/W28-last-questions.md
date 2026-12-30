# 最後兩個問號 · Two last questions

[W27](W27-loose-ends.md) 留下兩個不明原因。判定規則在正式種子執行前寫好，但寫的時候已看過試跑結果。所有輸入皆為假設。

W27 left two things unexplained. The rules were written before the published seeds were run, but after trials. Every input is an assumption.

| 問題 Question | 答案 Answer | 判定 Claim |
|---|---|---|
| A 為什麼只有 W14 的場地打平？ Why is there a tie on W14's floor only? | **因為那裡每一格都是路口，沒有貨架，很容易繞過故障車** Every cell there is a crossing, with no storage, so a failed robot is easy to pass | **成立** Holds |
| B PIBT 在 400 台時還差多少？ What is left of the PIBT gap? | **沒找到規則上的不同；照作者的規則跑，差距在誤差內** No difference in the rules was found; by the authors' rules the gap is within the margins | **成立** Holds，證據不強 weak evidence |

## A. 分界是「道路之間有沒有貨架」 · What matters is storage between the roads

機器人會避塞車，1 人先移開對 2 人原地修，100 班，密度都是每 5 格約 1 台。Robots avoid queues; one person moving first against two on site; 100 shifts; about one robot per 5 cells.

| 場地 Floor | 只有一個出口的格子 Cells with one way out | 2 人原地修，少掉 2 on site, lost | 1 人先移開，少掉 1 first, lost | 先移開多做 Gain |
|---|---|---|---|---|
| **每格都是路口（W14）** Every cell a crossing | 10% | 9.2% | 8.1% | **+1.2 ±1.1%** |
| 單行道，相隔 2 格 One-way roads 2 cells apart | 71% | 14.4% | 5.9% | +9.9 ±1.1% |
| 單行道，相隔 4 格 4 cells apart | 89% | 12.3% | 3.8% | +9.7 ±1.1% |
| 單行道，相隔 6 格 6 cells apart | 94% | 8.9% | 2.6% | +6.9 ±0.9% |
| 雙向道（W19）Two-way roads | 44% | 11.8% | 4.9% | +7.8 ±0.9% |

- **有貨架的場地，都是先移開明顯較好。** 真實場地大多有貨架或設備，所以 W14 的打平是特例。**With storage between the roads, moving first is clearly better every time.** Most real floors have storage or equipment, so W14's tie is the exception.
- W14 的場地沒有任何貨架，機器人在每一格都能換到另一條路，故障車幾乎不擋路。On W14's floor robots can change to another road at every cell.
- **試跑時排除了兩個猜測：** 一個人的工作量（把故障率調成一樣，差距不變），以及平行道路的數量（道路由 10 條減到 4 條，好處沒有變大）。W27 也排除了「只有一個出口」是主因。**Trials ruled out two guesses**: the load of the single person, and the number of parallel roads. W27 had ruled out cells with one way out as the main reason.
- 這裡用舊模型：移開只要 1 分鐘、一定成功。新模型的好處小很多，見 [W27](W27-loose-ends.md) E。This is the older model with quick, certain moves; gains in the second model are far smaller.

## B. PIBT 還差多少 · What is left of the PIBT gap

讀過作者公開的程式後，我們照它的規則另寫一份，和原本的一起跑 300 組新種子（random-32-32-10，1,000 步）。After reading the authors' published program we wrote a version by its rules and ran it next to ours with 300 new seeds.

| 台數 Robots | 我們 Ours | 照作者的規則 By their rules | 論文 Paper | 照規則時的差 Difference by their rules |
|---|---|---|---|---|
| 100 | 3.72 ±0.09 | 4.28 ±0.10 | 3.86 ±0.14 | **+0.42** |
| 200 | 4.76 ±0.20 | 4.82 ±0.23 | 4.80 ±0.36 | +0.02 |
| 300 | 4.38 ±0.19 | 4.59 ±0.21 | 4.93 ±0.40 | −0.34 |
| 400 | 4.73 ±0.19 | 4.81 ±0.18 | 5.07 ±0.31 | −0.26 |

- **移動規則找不到不同。** 200 到 400 台的差都在兩邊的誤差內。**We found no difference in how robots move.** From 200 to 400 robots the gaps lie within the margins of both.
- **計數有一處不同，但解釋不了差距。** 他們的程式在快結束時，會把來不及到新目標的機器人留在原地，並每一步都算一次到達。這讓 100 台時多 0.4，反而比論文高，所以論文的數字可能不是這樣算的。**The counting differs in one place, but that does not explain the gap.** Near the end their program keeps robots whose next goal is out of reach where they are and counts them again each tick. That adds 0.4 at 100 robots and overshoots the paper, whose figures were perhaps counted another way.
- **還不能說完全解決：** 把我們五批、共 960 次的結果合起來，400 台平均 4.60，仍比論文低約 9%，剛好超出誤差。要真正確認，得執行作者的程式。**Not fully settled**: our five sets of seeds together, 960 runs, give 4.60 at 400 robots, about 9% low and just outside the margins. Only running the authors' program would settle it.
- 這對我們的結論沒有影響：這個平均值主要在量多久才卡死（[W27](W27-loose-ends.md) B）。None of our findings depend on it: that mean mostly measures how long it takes to halt.

## 限制 · Limits

- 場地大小不同，格數由 136 到 400，台數跟著變。The floors differ in size, 136 to 400 cells, and so in robots.
- 「沒有貨架」是和其他場地最明顯的差別，但不是唯一的差別。The missing storage is the clearest difference of W14's floor, not the only one.

## 重現 · Reproduce

    python3 -m experiments.w28_last_questions

四核心約 15 分鐘。About 15 minutes on four cores.

[w28_claims.csv](../../results/w28_claims.csv) · [w28_floors.csv](../../results/w28_floors.csv) · [w28_benchmark.csv](../../results/w28_benchmark.csv)
