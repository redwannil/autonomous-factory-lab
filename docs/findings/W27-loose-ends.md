# 五個留下的小問題 · Five loose ends

> **更新 Update（2026-12-30）：** C 的原因和 B 剩下的差距已再查過。見 [W28](W28-last-questions.md)。The reason behind C and the rest of the gap in B were looked into again.

前面幾週各留下一個沒回答的問題，這裡一次處理。判定規則在正式種子執行前寫好，但寫的時候已看過試跑結果。所有輸入皆為假設。

Earlier weeks each left a question open; here are five answers. The rules were written before the published seeds were run, but after trials. Every input is an assumption.

| 問題 Question | 答案 Answer | 判定 Claim |
|---|---|---|
| A 1,000 台充到 80% 就走，也能少裝充電樁嗎？ Fewer chargers at 80% for 1,000 robots too? | **可以。** 180 座比充滿時的 240 座多做 2.7% Yes, 180 do 2.7% more than 240 at 100% | **成立** Holds |
| B 我們的 PIBT 在 400 台時為什麼比論文低？ Why is our PIBT below the paper? | **兩邊的平均值應該都被「卡死」拉低；剩下約 11% 的差距仍不明** A halt drags the mean down; about 11% is still unexplained | **成立** Holds（卡死來自死路 the halt comes from dead ends） |
| C 到處都能迴轉時，還是先移開較好嗎？ Is moving first still better with turning everywhere? | **是**，多 2.5–6.3% Yes | **成立** Holds |
| D 單行道會避塞車時，80 台以上呢？ Above 80 robots on the one-way floor? | 升到約 120 台，之後持平或微升 Rises to about 120, then level or slightly up | **成立** Holds |
| E 新模型裡，1 人拖走抵得上 2 人原地修嗎？ One towing worth two on site in the second model? | **抵得上，修得久時更好** Yes, and better for long repairs | **成立** Holds |

## A. 充到 80% 就走 · Leave the charger at 80%

![充電 Charging](../../results/w27_charging.svg)

1,000 台、48 小時、30 班，W23 的正常工廠，沒有更新。和「充滿、240 座」相比的產量。Output against leaving at 100% with 240 chargers.

| 充電樁 Chargers | 充滿 To 100% | 到 80% | 到 60% |
|---|---|---|---|
| 150 | −26.8% | −13.2% | −16.6% |
| **180** | −13.9% | **+2.7%** | −0.8% |
| 210 | −1.1% | **+3.8%** | +3.1% |
| 240 | 0 | +3.8% | +3.1% |

- **80% 最好，210 座就夠。** 60% 要更常靠站，停靠時間吃掉好處。**80% is best and 210 chargers are enough**; 60% means more docking.
- 充電曲線：20 到 80% 要 60 分鐘，80 到 100% 再 40 分鐘（[W22](W22-measured-faults.md)）。如果充電速度全程不變，就沒有這個好處。The curve is W22's; with a steady charging speed the gain would vanish.
- **更新也變快：** U9 由 19.8 小時變 16.3 小時更新 95%，因為機器人較常靠站。**Updates finish sooner**, after 16.3 hours instead of 19.8, since robots plug in more often.
- **代價：壞版本也擴散得較快。** 延遲錯誤少掉的產量由 20.6% 變 22.5%，失敗率加倍的版本由 2.3% 變 3.2%。兩者的誤差範圍接近，差距不大。**The price: a bad version spreads faster too**, 22.5% lost instead of 20.6% with a late bug, 3.2% instead of 2.3% when failures double. The margins (1 to 1.5) are of similar size.
- 沒有算進充電樁價格和電池壽命。Charger prices and battery ageing are not included.

[Dashboard](../../dashboard/index.html) 的「怎麼充電」可以自己試。Try it in the dashboard under "how robots charge".

## B. PIBT 的差距：整場卡死 · The PIBT gap: everyone comes to a halt

![卡死 Halt](../../results/w27_halt.svg)

[W20](W20-planners.md) 用公開地圖 random-32-32-10 核對程式。那是 1,000 步的平均值，這次看它隨時間的變化。每步到達的目標，100 組新種子。W20 checked our code by means over 1,000 ticks on a public map. Here is what happens over time, with 100 new seeds.

| 台數 Robots | 前 100 步 First 100 ticks | 最後 100 步 Last 100 | 最後完全停擺的班次 Runs at a standstill | 不把死路當目標，最後 100 步 Last 100, no dead ends as goals |
|---|---|---|---|---|
| 100 | 3.9 | 3.0 | 9% | 4.3 |
| 200 | 7.0 | 1.3 | 61% | 7.7 |
| 300 | 9.0 | 0.2 | 92% | 9.9 |
| 400 | 9.8 | 0.2 | **95%** | 10.8 |

- **地圖上有 7 格死路。** 一台在裡面、另一台要進去時，誰都過不了；進去的那台等越久優先權越高，把周圍全部卡住。不把死路當目標，就沒有任何一班停擺。**The map has 7 dead-end cells.** If one robot is inside and another must get in, neither can pass, and the one waiting gains priority until everyone near is stuck. With no goals in dead ends, no run halts.
- **這不是新發現。** PIBT 的保證本來就要求沒有這種死路（[Okumura 等人](https://arxiv.org/abs/1901.11282)），也有人提出解法（[Matsui 2025](https://www.scitepress.org/Papers/2025/132438/132438.pdf)）。這裡多的是它對平均值的影響。**This is not new**: PIBT's guarantee excludes such dead ends, and remedies exist. What we add is the effect on a mean over 1,000 ticks.
- **所以那個平均值主要在量「多久才卡死」，** 不是正常的產量：400 台時平均 4.5，沒卡死時是 10.7。我們的平均值和論文接近，推測論文的數字也包含卡死；我們沒有執行作者的程式，所以沒有證實。**That mean mostly measures how long it takes to halt**, 4.5 at 400 robots against 10.7 without a halt. Ours is close to the paper's, so theirs probably contains halts too; we did not run the authors' program, so this is not confirmed.
- **400 台仍比論文低約 11%：** 四個數值由論文的向量圖重新量過（3.86、4.80、4.93、5.07），和先前目測一致。三批種子是 4.36、4.69 和 4.46。為什麼我們稍早卡死，仍不知道。**At 400 robots we are still about 11% low.** The paper's values were measured again from its vector figure and agree with our reading. Our three sets of seeds give 4.36, 4.69 and 4.46. Why ours halts a little earlier is unknown.
- **我們的場地沒有看到這個問題。** W21 的場地抽查 80 和 180 台，整班產量平穩。**We did not see this on our own floor**: output on W21's floor was steady all shift in checks with 80 and 180 robots.
- 實務上：會讓車的規劃方法，要避免把任務點放在只有一條路進出的地方，或一次只放一台進去。In practice: with this kind of planner, keep stops out of dead-end aisles or let one robot in at a time.

## C. 到處都能迴轉 · Turning at every cell

[W19](W19-two-way.md) 的雙向道有 44% 的格子只有一個出口，我們猜這是「避塞車時仍是先移開較好」的原因。這裡讓機器人在路口之間每一格都能換到對面車道，只剩 6% 的格子只有一個出口。44% of the cells on W19's floor have a single way out, and we suspected that as the reason. Here robots may change lanes at every cell between crossings, which leaves 6%.

1 人先移開，比 2 人原地修多的產量（會避塞車，100 班）。One person moving first against two on site, robots avoid queues, 100 shifts.

| 台數 Robots | 只在標示處迴轉 Marked cells | 每格都能迴轉 Every cell |
|---|---|---|
| 26 | +2.8 ±0.5% | +2.5 ±0.4% |
| 38 | +5.5 ±0.7% | +3.9 ±0.6% |
| 51 | +7.1 ±0.9% | +6.3 ±0.9% |

- **猜測大致不對。** 出口變多後差距只小一點，不會變成單行道上的打平。**The suspicion was mostly wrong**: the gap shrinks a little and does not become the tie of the one-way floor. 真正的原因還不知道。The real reason is still open.
- 26 台的差距這次低於 W19 訂的 3% 打平標準。At 26 robots the gain is now below W19's 3% limit for a tie.

## D. 單行道 80 台以上 · More than 80 robots on the one-way floor

每小時任務，2 人、會避塞車，30 班。Jobs per hour, 2 staff, robots avoid queues, 30 shifts.

| 台數 Robots | 60 | 80 | 100 | 120 | 150 |
|---|---|---|---|---|---|
| 原地修 On site | 2,335 | 2,721 | 2,901 | 3,018 | 3,015 |
| 先移開 Move first | 2,461 | 2,968 | 3,291 | 3,493 | 3,620 |

- **沒看到下降，但好處越來越小：** 由 120 加到 150 台（+25%），只多 0–4%。**No fall, but little gain**: 25% more robots, from 120 to 150, add 0 to 4%.
- W9 的固定走法在這個場地早就過了高峰，所以走法會改變台數上限。With W9's fixed routes this floor is long past its peak, so the way of routing moves the limit.

## E. 1 人拖走，對 2 人原地修 · One towing against two on site

[W21](W21-move-or-repair.md) 的新模型：拖車占用道路，人的四周 1 格封閉，每台平均 50 小時故障一次，60 班。W21's second model: towing uses the road, 1 cell round people is closed, a failure per 50 hours, 60 shifts.

| 台數 Robots | 修 2 分 min | 修 10 分 | 修 40 分 |
|---|---|---|---|
| 60 | 0.0 ±0.1% | +0.5 ±0.2% | +1.7 ±0.8% |
| 100 | 0.0 ±0.1% | +0.9 ±0.3% | +2.7 ±1.0% |
| 140 | −0.1 ±0.2% | +0.9 ±0.8% | +2.9 ±1.6% |

- **舊結論「先清路抵得上第二個人」在新模型也成立，** 但好處比舊模型小很多（舊的約 9–16%）。**The old finding holds in the second model**, with a far smaller gain than the 9 to 16% of the old one.
- 故障很少時，第二個人本來就常閒著。故障更密集時沒有測。Failures are rare here, so a second person is often idle. Denser failures were not tried.

## 限制 · Limits

- A 沒有地圖，充電來回不影響交通。A has no map, so trips to the chargers cause no traffic.
- C 的斜向換車道假設不花額外時間。Changing lanes diagonally in C takes no extra time.
- 每題只換一個設定，沒有測組合。Each question changes one thing; combinations were not tried.

## 重現 · Reproduce

    python3 -m experiments.w27_loose_ends

四核心約 30 分鐘。About 30 minutes on four cores.

[w27_claims.csv](../../results/w27_claims.csv) · [w27_charging.csv](../../results/w27_charging.csv) · [w27_updates.csv](../../results/w27_updates.csv) · [w27_halt.csv](../../results/w27_halt.csv) · [w27_turning.csv](../../results/w27_turning.csv) · [w27_large.csv](../../results/w27_large.csv) · [w27_crew.csv](../../results/w27_crew.csv)
