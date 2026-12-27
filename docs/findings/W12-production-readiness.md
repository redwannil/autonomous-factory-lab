# 加機器人還划算嗎？· Is another robot still worth it?

> **更正 Correction（2026-12-27）：** 第二版模型的結果：先移開仍較好，但好處小很多，修 2 分鐘以內則差不多。本頁假設移開只要 1 分鐘且一定成功，也會照樣派車去故障點，所以高估了差距。見 [W21](W21-move-or-repair.md)。A second model finds that moving first is still better, but by much less, and about equal for repairs of up to 2 minutes. This page assumes quick, certain moves and still sends robots to failed cells, which overstates the gap.

把前面各週的限制放進同一個場地：W9 的塞車與派工、W1 的故障與維運、W2 的充電、W11 的發現時間。每種情境 30 班（種子 0–29），數字為平均。所有輸入皆為假設，不含價格。

Earlier limits on one floor: W9's traffic and dispatch, W1's failures and staff, W2's charging, W11's time to notice. 30 shifts per scenario (seeds 0–29); figures are means. Every input is an assumption, and there are no prices.

- **原地修理 On site**：故障的機器人停在路上，人到場後修 10 分鐘 · repaired where it stands, blocking the road
- **先移開 Move first**：人到場後花 1 分鐘移出場地，再修 10 分鐘 · taken off the floor within a minute, then repaired

## 1. 加到幾台為止？· How many robots?

![機器人台數 Fleet size](../../results/w12_fleet.svg)

每小時完成任務，每 4 台配 1 座充電樁。Jobs per hour, one charger per 4 robots.

| 台數 Robots | 沒有故障 No failures | 原地，1 人 On site, 1 person | 原地，2 人 2 staff | 先移開，1 人 Move first, 1 person | 先移開，2 人 2 staff |
|---|---|---|---|---|---|
| 20 | 989 | 895 | 908 | 956 | 971 |
| 30 | 1,453 | 1,238 | 1,265 | 1,371 | 1,420 |
| 40 | 1,889 | 1,508 | 1,562 | 1,736 | 1,836 |
| 50 | 2,291 | 1,714 | 1,787 | 2,025 | 2,200 |
| 60 | 2,655 | 1,861 | 1,990 | 2,256 | 2,521 |
| 70 | 2,959 | 1,931 | 2,073 | 2,429 | 2,756 |
| 80 | 3,174 | 1,946 | 2,102 | 2,494 | 2,807 |
| 90 | 2,923 | 1,827 | 1,933 | 2,323 | 2,575 |
| 100 | 2,174 | 1,586 | 1,633 | 1,768 | 2,026 |

- **80 台左右到頂，之後越加越少；** 原地修理時，70 和 80 台分不出高下。 原地修理時更早走平：60 台加到 80 台，兩名人員下每小時只多 112 個任務，約 6%。**Output peaks near 80 robots, then falls.** With on-site repair it flattens earlier: going from 60 to 80 robots adds only 112 jobs an hour with two staff.
- **先移開比多一個人有用（只在機器人不避塞車時；[W14](W14-detour.md) 重測後變成打平）。** 60 台時，1 人先移開（2,256）勝過 2 人原地修理（1,990）。**Clearing the road beats a second person** (only while robots ignore traffic; a tie otherwise, see W14): at 60 robots, one person moving robots first does more than two repairing on site.

![時間去向 Where time goes](../../results/w12_time.svg)

- **維修本身幾乎不花時間，塞車才花。** 60 台原地修理時，機器人故障與維修的時間不到 1%，被堵的時間約 29%。只看「可用率」會完全錯過這件事。**Repair takes almost no time; traffic does.** At 60 robots with on-site repair, under 1% of robot time is failure and repair but about 29% is spent blocked. An availability figure would miss this.

## 2. 限制能不能分開算？· Can the limits be studied separately? (E47)

2 名人員。「相乘」是把兩種限制各自的影響相乘。Two staff. "Multiplied" combines the two separate effects by multiplication.

| 台數 Robots | 清路 Clearing | 只有塞車 W9 traffic only | 加充電 + charging | 加故障 + failures | 相乘 Multiplied | 真正合併 Together | 差距 Difference |
|---|---|---|---|---|---|---|---|
| 20 | 原地 On site | 1,241 | 989 | 1,111 | 886 | 908 | +3% |
| 20 | 先移開 Move first | 1,241 | 989 | 1,213 | 966 | 971 | +0% |
| 40 | 原地 On site | 2,305 | 1,889 | 1,807 | 1,481 | 1,562 | +6% |
| 40 | 先移開 Move first | 2,305 | 1,889 | 2,213 | 1,814 | 1,836 | +1% |
| 60 | 原地 On site | 3,124 | 2,655 | 2,125 | 1,806 | 1,990 | +10% |
| 60 | 先移開 Move first | 3,124 | 2,655 | 2,848 | 2,420 | 2,521 | +4% |
| 80 | 原地 On site | 1,958 | 3,174 | 1,597 | 2,589 | 2,102 | -19% |
| 80 | 先移開 Move first | 1,958 | 3,174 | 1,918 | 3,109 | 2,807 | -10% |

- **場地不擠時可以，擠的時候不行。** 40 台以下相差不到 6%。60 台時相乘低估產量，因為充電的機器人不在場上，道路較空。80 台時反而高估，原地修理差約 19%。**Fine on a quiet floor, not on a crowded one.** Up to 40 robots the two agree within 6%. At 60 multiplying is too low, since charging robots leave room on the road; at 80 it is too high, by about 19% of its own value with on-site repair.
- 80 台時，加入充電反而提高產量（1,958 → 3,174），因為 W9 在這個台數已經塞死。這不代表充電有好處，而是場上機器人太多。At 80 robots charging raises output because W9 is already gridlocked there: a sign of too many robots on the floor, not a benefit of charging.

## 3. 下一份資源該加什麼？· What to add next? (E48)

從 20 台、1 人、4 座樁開始，每次從明確有增加的選項中選最多的一項，都不明確時停止。±是 95% 信賴區間。Start with 20 robots, 1 person and 4 chargers and add the largest clear gain; stop when none is clear. ± is a 95% interval.

原地修理 On site:

| 機器人 / 人 / 樁 Robots / staff / chargers | 每小時完成 Jobs/h | ＋10 台 robots | ＋1 人 person | ＋2 樁 chargers | ＋10 台與 2 樁 both | 下一步 Next |
|---|---|---|---|---|---|---|
| 20 / 1 / 4 | 869 | +16 ±32 | +7 ±6 | +28 ±13 | +329 ±35 | 10 台＋2 樁 robots + chargers |
| 30 / 1 / 6 | 1,199 | +40 ±32 | +21 ±16 | +40 ±20 | +279 ±35 | 10 台＋2 樁 robots + chargers |
| 40 / 1 / 8 | 1,478 | +9 ±25 | +53 ±26 | +30 ±25 | +206 ±27 | 10 台＋2 樁 robots + chargers |
| 50 / 1 / 10 | 1,683 | +29 ±26 | +71 ±28 | +32 ±22 | +160 ±39 | 10 台＋2 樁 robots + chargers |
| 60 / 1 / 12 | 1,843 | -17 ±24 | +96 ±38 | +13 ±25 | +71 ±28 | 1 人 person |
| 60 / 2 / 12 | 1,938 | -12 ±27 | +20 ±19 | +36 ±32 | +98 ±35 | 10 台＋2 樁 robots + chargers |
| 70 / 2 / 14 | 2,036 | +19 ±42 | +38 ±27 | +46 ±38 | +49 ±52 | 2 樁 chargers |
| 70 / 2 / 16 | 2,082 | +3 ±49 | +19 ±24 | -9 ±39 | +52 ±49 | 10 台＋2 樁 robots + chargers |
| 80 / 2 / 18 | 2,134 | -116 ±74 | +9 ±26 | -32 ±35 | -207 ±86 | 停 stop |

先移開 Move first:

| 機器人 / 人 / 樁 Robots / staff / chargers | 每小時完成 Jobs/h | ＋10 台 robots | ＋1 人 person | ＋2 樁 chargers | ＋10 台與 2 樁 both | 下一步 Next |
|---|---|---|---|---|---|---|
| 20 / 1 / 4 | 923 | +22 ±33 | +13 ±7 | +41 ±12 | +406 ±28 | 10 台＋2 樁 robots + chargers |
| 30 / 1 / 6 | 1,329 | +52 ±35 | +41 ±21 | +42 ±12 | +361 ±34 | 10 台＋2 樁 robots + chargers |
| 40 / 1 / 8 | 1,690 | +32 ±30 | +97 ±38 | +46 ±16 | +302 ±25 | 10 台＋2 樁 robots + chargers |
| 50 / 1 / 10 | 1,992 | +36 ±25 | +149 ±46 | +31 ±23 | +246 ±28 | 10 台＋2 樁 robots + chargers |
| 60 / 1 / 12 | 2,238 | +2 ±31 | +220 ±54 | +25 ±26 | +166 ±28 | 1 人 person |
| 60 / 2 / 12 | 2,458 | +20 ±29 | +28 ±18 | +55 ±18 | +241 ±26 | 10 台＋2 樁 robots + chargers |
| 70 / 2 / 14 | 2,700 | +8 ±26 | +36 ±20 | +55 ±28 | +131 ±43 | 10 台＋2 樁 robots + chargers |
| 80 / 2 / 16 | 2,831 | +8 ±43 | +51 ±25 | -3 ±55 | -92 ±66 | 1 人 person |
| 80 / 3 / 16 | 2,882 | +1 ±33 | +12 ±14 | +17 ±48 | -89 ±76 | 停 stop |

- **機器人和充電樁要一起加。** 樁剛好夠用時，只加機器人幾乎沒有增加，只是多排隊。**Add robots and chargers together.** When chargers are just enough, robots alone gain almost nothing but a longer queue.
- **到 60 台時，第二個人最有用。** 之前加機器人較划算，之後又輪到機器人。**At 60 robots a second person gains most**; before that, and again after it, robots do.
- **最後的瓶頸是場地。** 兩種方式都停在 80 台，再加任何資源都沒有明確增加。但先移開每小時約 2,880（3 人），比原地修理的約 2,130（2 人）高約 35%；人員和充電樁相同時（2 人、20 座）高約 34%。**The floor is the last limit.** Both ways stop at 80 robots, where nothing more clearly helps. Moving robots first gives about 2,880 jobs an hour there with 3 people, some 35% more than about 2,130 with on-site repair and 2 people; with equal means (2 people, 20 chargers) it is about 34% more.
- 「增加最多」不等於「最划算」：10 台機器人和 1 個人的成本差很多。請用實際成本除以表中的增加量再決定。Largest gain is not best value: ten robots and one person cost very different amounts. Divide real costs by the gains above.

## 4. W9–W12 重點 · What W9–W12 showed

| 週 Week | 結論 Finding |
|---|---|
| [W9](W09-multi-robot.md) | 派工規則和塞車決定台數上限 · Dispatch and traffic set the largest useful fleet |
| [W10](W10-interoperability.md) | 兩家廠牌在台數多時，最需要共享交通資訊 · Large mixed fleets need shared traffic data most |
| [W11](W11-observability.md) | 門檻比回報頻率重要，遺失的方式比平均遺失率重要 · Thresholds matter more than reporting rate, loss pattern more than its average |
| W12 | 故障的代價是擋路，不是維修時間 · A failure costs road space, not repair time |

## 相關研究 · Related work

業界和學界的做法，以及和這裡的差別：[參考文獻 references](../references/W09-W17.md)。What others do and how this differs.

## 限制 · Limitations

- 人員走進場地時，沒有封閉周圍道路；移開的故障車也不占用道路。兩者都還沒測，可能改變「先移開」的結果。Roads around people on the floor stay open, and a failed robot being moved takes no road space. Neither was tested, and both may change the result for moving first.
- 台數高峰只適用於「前一格空了才能進」的移動規則。論文中的規劃方法多半允許緊跟前車，高峰會延後很多。The peak in fleet size holds for robots that enter a cell only once it is empty. Planning papers mostly allow following, which moves the peak far out.
- 移開的機器人不再影響交通；道路研究發現，停在路肩的車仍會降低容量。Moved robots no longer affect traffic, yet road studies find that vehicles on the shoulder still reduce capacity.
- 所有數字只適用於這個 20×20 單行道場地、兩個出入口與這些假設。The figures hold only for this 20 × 20 one-way floor, its two doors and these assumptions.
- 其他機器人不會事先繞開故障車。能繞路時，原地修理的損失會變小，見 [W14](W14-detour.md)。Robots do not plan around a failed one; W14 shows that on-site repair loses less when they do.
- 維運人員不擋路、不休息，走到任何地方都是 2 分鐘。Staff never block roads or rest and always walk 2 minutes.
- 人員在場內把機器人移開一定成功，且只需 1 分鐘。Moving a robot always works and takes 1 minute.
- 不含 OTA、兩家廠牌、回報遺失與誤報。No updates, second vendor, lost reports or false alarms.
- 成長路徑每次只看下一步，不保證是最佳組合。The growth path looks one step ahead and need not find the best mix.

## 重現 · Reproduce

    python3 -m experiments.w12_plant

四核心約 4 分鐘。About 4 minutes on four cores.

[w12_shifts.csv](../../results/w12_shifts.csv) · [w12_summary.csv](../../results/w12_summary.csv) · [w12_steps.csv](../../results/w12_steps.csv) · [w12_growth.csv](../../results/w12_growth.csv) · [EXPERIMENTS.md](../EXPERIMENTS.md)
