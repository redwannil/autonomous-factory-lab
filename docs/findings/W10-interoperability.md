# 兩家廠牌能不能一起工作？· Can two vendors share a floor?

沿用 W9 的場地，甲、乙兩家廠牌各占一半機器人。每種情境 30 班（種子 0–29），數字為各班中位數。所有輸入皆為假設，不評估任何真實標準或廠牌。

W9's floor with half the robots from each of two vendors. 30 shifts per scenario (seeds 0–29); figures are medians. Every input is an assumption, and no real standard or vendor is judged.

- **I1** 各自派工 · each vendor does only its own jobs
- **I2** 忙不過來才支援 · idle robots take the other vendor's jobs when neither can serve its own
- **I3** 統一派工 · one dispatcher, as in W9

## 1. 共享任務 · Sharing jobs (E39)

![任務 Jobs](../../results/w10_jobs.svg)

20 台，交通資訊已共享，任務平均等待（秒）。20 robots, traffic data shared, mean job wait in seconds.

| 工作量 Load | 任務分配 Split | 挑配對 Pair：I1 | I2 | I3 | 派最近 Nearest：I1 | I2 | I3 |
|---|---|---|---|---|---|---|---|
| 50% | 50/50 | 16 | 16 | 11 | 16 | 16 | 11 |
| 50% | 60/40 | 17 | 16 | 11 | 17 | 17 | 11 |
| 50% | 70/30 | 19 | 17 | 11 | 20 | 18 | 11 |
| 80% | 50/50 | 26 | 24 | 17 | 32 | 26 | 19 |
| 80% | 60/40 | 29 | 24 | 17 | 113 | 26 | 19 |
| 80% | 70/30 | 46 | 24 | 17 | 840 | 26 | 19 |
| 95% | 50/50 | 36 | 32 | 24 | 173 | 107 | 78 |
| 95% | 60/40 | 47 | 32 | 24 | 807 | 115 | 78 |
| 95% | 70/30 | 146 | 32 | 24 | 1,581 | 105 | 78 |

**「派最近的」I1 欄中，807 秒以上的格子代表其中一家已經忙不過來，數字會隨模擬時間越來越大，** 只能看出「撐不住」，不能當成等待時間。例如 80%、70/30，跑 4、8、12 小時分別約 920、1,630、2,360 秒（另外 8 個種子）。**In the nearest-robot I1 column, 807 seconds and more mean that one vendor cannot keep up, and the figure grows with the length of the run**: it shows overload, not a typical wait. At 80% and 70/30 it is about 920, 1,630 and 2,360 seconds after 4, 8 and 12 hours (8 seeds).

- **各自派工怕的是任務不均。** 95% 工作量下，70/30 的等待是 50/50 的約 4 倍，因為一家塞滿，另一家卻有空。**Separate dispatch suffers from uneven work**: at 95% load a 70/30 split waits about four times as long as 50/50, with one vendor swamped and the other idle.
- **互相支援能抹平不均。** I2 不管怎麼分配，等待都差不多。但任務各半時，它只補回 I1 與 I3 差距的約四分之一到三分之一（80% 與 95% 工作量）。**Lending evens this out**: I2 waits about the same for every split. With an even split it recovers only about a quarter to a third of the gap to I3 at 80–95% load.
- **統一派工仍然最快，** 因為它總能挑到較近的機器人，不必等到忙不過來。**One dispatcher is still fastest**, since it can always pick the closer robot, not only under pressure.
- 派工規則較弱時，不共享的代價更大：80% 工作量、70/30 時，「派最近的」已經撐不住，等待無上限地增加，「挑配對」只要 46 秒。A weaker rule makes not sharing far worse: at 80% load and 70/30, nearest-robot cannot keep up and waits grow without limit, while closest-pair waits 46 seconds.

## 2. 共享交通 · Sharing traffic data (E40)

![交通 Traffic](../../results/w10_traffic.svg)

80% 工作量，任務 50/50，挑配對。不共享交通時，兩家機器人互卡要等人 10 分鐘才到場。80% load, 50/50, closest pair. Without traffic data, a ring across vendors waits 10 minutes for a person.

| 台數 Robots | 平均等待 Mean wait：都不共享 neither | 只共享任務 jobs only | 只共享交通 traffic only | 都共享 both | 完成比例 Completed：都不共享 neither | 只共享任務 jobs only | 只共享交通 traffic only | 都共享 both |
|---|---|---|---|---|---|---|---|---|
| 10 | 35 | 24 | 35 | 24 | 100% | 100% | 100% | 100% |
| 20 | 27 | 17 | 26 | 17 | 100% | 100% | 100% | 100% |
| 30 | 668 | 334 | 22 | 14 | 84% | 93% | 100% | 100% |
| 40 | 4,143 | 4,210 | 21 | 13 | 33% | 37% | 100% | 100% |
| 60 | 6,035 | 6,045 | 22 | 12 | 10% | 10% | 100% | 100% |

- **20 台以下，任務資訊比較有用；30 台以上，交通資訊才是關鍵。** 40 台時，只共享任務只能完成約 37%，只共享交通能完成全部。**Up to 20 robots job data is worth more; from 30 on traffic data decides.** With 40 robots, sharing only jobs completes about 37%, sharing only traffic completes everything.
- **交通沒打通，任務共享就沒有意義。** 40 台以上，共享任務與否的結果差不多。**Without traffic data, sharing jobs is pointless** from 40 robots up.
- 只共享交通時，完成比例和都共享相同，差別只在等待時間多約五成到七成。With traffic shared, sharing jobs changes only the wait, which is about 50–70% longer without it.

## 3. 人多快能到場 · How fast help arrives

![到場 Help](../../results/w10_help.svg)

統一派工、不共享交通時的完成比例，括號為 P5–P95。Share completed with shared jobs and no traffic data; P5–P95 in brackets.

| 台數 Robots | 2 分鐘 2 min | 10 分鐘 10 min | 30 分鐘 30 min | 10 分鐘時叫人次數 Calls at 10 min | 有互卡在等人的時間 Time with a ring waiting |
|---|---|---|---|---|---|
| 10 | 100% (99–100) | 100% (99–100) | 100% (99–100) | 0 | 0% |
| 20 | 100% (100–100) | 100% (100–100) | 100% (81–100) | 0 | 0% |
| 30 | 100% (100–100) | 93% (68–102) | 65% (20–100) | 8 | 31% |
| 40 | 100% (99–100) | 37% (16–56) | 14% (5–48) | 24 | 81% |
| 60 | 37% (32–47) | 10% (6–13) | 3% (2–5) | 36 | 92% |

- **2 分鐘內到場，40 台還能正常運作；** 但 60 台時一班要叫人約 120 次，仍只能完成約 37%。**Help within 2 minutes keeps 40 robots working**, but 60 robots call about 120 times a shift and still complete only 37%.
- **一圈互卡會越滾越大。** 等人時，其他機器人在後面排隊，又形成新的互卡。**One ring breeds others**: robots queue behind it while it waits and lock up in turn.
- 30 台時每班差異很大，中位數不能代表單一班次。At 30 robots shifts differ widely, so the median does not describe any single shift.

## 相關研究 · Related work

業界和學界的做法，以及和這裡的差別：[參考文獻 references](../references/W09-W17.md)。What others do and how this differs.

## 限制 · Limitations

- 台數門檻只適用於這個場地和假設，不能套用到其他場地。The fleet sizes where this flips belong to this floor and these assumptions.
- 真實機器人通常會自己繞路或後退，互卡會比這裡少。Real robots often detour or back up, so deadlocks would be rarer.
- 假設到場人力沒有上限，60 台時偏樂觀。People are unlimited, which flatters the 60-robot cases.
- 閒置機器人仍會讓路給另一家。若連讓路都做不到，結果會更差。Idle robots still make way for the other vendor; without that, results would be worse.
- 兩家性能相同、任何機器人都能做任何任務，共享沒有延遲、錯誤或費用。Vendors are identical, any robot can do any job, and sharing has no delay, error or cost.
- 沒有故障與充電。No failures or charging.

## 重現 · Reproduce

    python3 -m experiments.w10_interop

四核心約 3 分鐘。About 3 minutes on four cores.

[w10_jobs_shifts.csv](../../results/w10_jobs_shifts.csv) · [w10_jobs_summary.csv](../../results/w10_jobs_summary.csv) · [w10_traffic_shifts.csv](../../results/w10_traffic_shifts.csv) · [w10_traffic_summary.csv](../../results/w10_traffic_summary.csv) · [EXPERIMENTS.md](../EXPERIMENTS.md)
