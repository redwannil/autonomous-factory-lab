# 新版軟體該一次更新，還是分批？· Update everyone at once, or in batches?

1,000 台合成機器人、10 位維運人員、一班 1,200 分鐘，第 120 分鐘開始更新，舊版失敗率 0.1%。每種情境 100 班（種子 0–99）。所有輸入皆為假設。

1,000 synthetic robots, 10 maintenance staff, one 1,200-minute shift, update from minute 120, old failure rate 0.1%. 100 shifts per scenario (seeds 0–99). Every input is an assumption.

- **A** 一次更新全部 · everyone at once
- **B** 10 台、100 台、全部，每批觀察 60 分鐘，不看結果 · 10, 100, then all, 60 minutes each, no checks
- **C** 同 B，但異常就停止並退回舊版 · as B, but stops and rolls back when failures look abnormal

## 1. 策略比較 · Strategies (E19)

![成功次數變化 Change in successes](../../results/w5_loss.svg)

成功次數的平均變化，相對於同種子不更新。Mean change in successes against no update with the same seed.

| 新版 New version | A | B | C |
|---|---|---|---|
| 較好 Better, 0.05% | +7,132 | +5,510 | +5,510 |
| 稍差 Worse, 0.2% | −306,402 | −251,913 | −21,967 |
| 很差 Bad, 0.5% | −687,625 | −584,345 | −6,230 |

**分批但不看結果，幾乎沒有保護作用。** B 只是把同樣的問題延後。真正有用的是檢查與退版：遇到很差的版本，C 的損失不到 A 的 1%。代價是新版真的較好時，平均少賺約 1,600 次。

**Batches without checks protect almost nothing.** B only delays the same problem. Checking and rolling back is what helps: with the bad version, C loses under 1% of what A does. The price is about 1,600 fewer successes on average when the new version really is better.

## 2. 稍差比很差更難處理 · Slightly worse is harder than bad

C 遇到「稍差」的平均損失，反而比「很差」多。很差的版本在 100 台以內就被抓到；稍差的版本有 55 班一路更新到全部，才在最後一次檢查被發現。

C loses more to the worse version than to the bad one. The bad version is always caught within 100 robots; the worse one reached the whole fleet in 55 of 100 shifts and was caught only by the last check.

第一次檢查單獨跑 2,000 個種子。The first check alone, over 2,000 seeds:

| 首批 First batch | 和舊版相同，誤停 Same as old, false stop | 抓到稍差 Catches worse | 抓到很差 Catches bad |
|---|---|---|---|
| 10 | 0.25% | 2.35% | 31.3% |
| 100 | 0.5% | 38.2% | 99.95% |

只看 10 台、60 分鐘，連很差的版本也約有七成會漏掉。通過第一批，不代表新版沒問題。

Ten robots watched for 60 minutes miss even the bad version about seven times in ten. Passing the first batch does not mean the version is fine.

## 3. 首批多大、看多久 · Batch size and watching time (E20)

![抓到的比例 Share caught](../../results/w5_caught.svg)

![平均損失 Mean loss](../../results/w5_trial_loss.svg)

| 首批台數×分鐘 First batch × minutes | 稍差，全面更新前停止 Worse, stopped before full | 稍差，平均損失 Mean loss | 很差，平均損失 Bad, mean loss |
|---|---|---|---|
| 10×60 | 45% | 21,967 | 6,230 |
| 10×120 | 82% | 16,138 | 6,224 |
| 30×60 | 53% | 19,119 | 3,264 |
| 30×120 | 86% | 13,334 | 3,761 |
| 100×60 | 29% | 27,657 | 7,602 |
| 100×120 | 56% | 32,458 | 17,226 |

- 觀察時間加倍，全面更新前抓到「稍差」的比例明顯提高。Doubling the watching time clearly raises the share of worse versions caught before the full rollout.
- 這六種之中，首批 30 台、觀察 120 分鐘的平均損失最低。和 100 台相比，差距明確；和 10 台相比，只有遇到很差的版本才明確（2,463 ±1,649），遇到稍差的版本還分不出來（2,804 ±5,872，觀察時間相同）。Of these six, a first batch of 30 watched for 120 minutes loses least on average. Against 100 the difference is clear. Against 10 it is clear only for the bad version (2,463 ±1,649), not for the worse one (2,804 ±5,872, same watching time).
- 首批直接 100 台，在全面更新前就只剩一次檢查，因此稍差版本更容易過關。這是批次安排的影響，不只是台數。Starting with 100 leaves one check before the full rollout, so the worse version slips through more. That reflects the number of checks, not only batch size.
- 觀察越久，漏掉時也越晚發現：100×120 的損失反而最高。Watching longer also delays the final check: when the fault slips through, it runs longer, which is why 100×120 loses most.

## 相關研究 · Related work

業界和學界的做法，以及和這裡的差別：[參考文獻 references](../references/W01-W08.md)。What others do and how this differs.

## 限制 · Limitations

- 沒有真實更新紀錄，不可用於上線決策。No real rollout data; do not use for release decisions.
- 更新與退版一定成功，留待 W6。Updates and rollbacks always succeed; W6 will relax this.
- 失敗率固定且彼此獨立。真實問題可能只在特定機型、場地或運作一段時間後出現。Failure rates are constant and independent; real faults may hit only some models or sites, or appear after hours.
- 停止規則只看失敗次數，也假設準確知道舊版失敗率。The stop rule uses failure counts only and assumes the old rate is known exactly.
- 100 班的比例約有 ±10 個百分點誤差，相近的設定不宜硬排名次。Shares from 100 shifts are uncertain by about ±10 points; do not rank close settings.
- 只看一班。新版較好時，長期效益會大於表中數字。One shift only; a better version would keep paying back afterwards.

## 重現 · Reproduce

    python3 -m experiments.w05_ota

[w5_shifts.csv](../../results/w5_shifts.csv) · [w5_summary.csv](../../results/w5_summary.csv) · [w5_trials.csv](../../results/w5_trials.csv) · [w5_detection.csv](../../results/w5_detection.csv) · [EXPERIMENTS.md](../EXPERIMENTS.md)
