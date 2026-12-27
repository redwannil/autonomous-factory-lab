# 十個人夠嗎？· Are ten people enough?

> **更新 Update（2026-12-27）：** 用較接近實測的故障重測後，12 人不再夠，約要 15–16 人才能維持短等候。見 [W22](W22-measured-faults.md)。With failures closer to measured ones, 12 people are no longer enough; about 15 to 16 keep waits short.

1,000 台合成機器人、每分鐘一次嘗試、失敗率 0.1%、人工維修 10 分鐘、一班 20 小時，每種情境 30 班（種子 0–29）。所有輸入皆為假設。

1,000 synthetic robots, one attempt per minute, 0.1% failure rate, 10-minute human repair, one 20-hour shift, 30 shifts per scenario (seeds 0–29). Every input is an assumption.

## 1. 人力與等候 · Staffing and waits (E02)

![每班平均等候 Mean wait per shift](../../results/e02_mean_wait.svg)

| 人數 Staff | 成功次數中位數 Median successes | 成功次數 P95 | 平均等候中位數 Median of mean wait (min) | 平均等候 P95 |
|---|---|---|---|---|
| 8 | 1,096,684.5 | 1,126,902 | 95.62 | 118.11 |
| 10 | 1,178,605 | 1,184,181 | 7.60 | 21.79 |
| 12 | 1,186,066 | 1,187,148 | 0.87 | 1.69 |

十人時各班差異很大：平均等候從 2.89 到 34.83 分鐘。E01 的種子 42（5.04 分鐘）比中位數樂觀，30 班中只有 7 班更短。人力剛好等於平均需求時，單一班次不足以代表表現，30 班的中位數也只是粗估：真正的中位數大約落在 5.8 到 11.1 分鐘之間（95%，由第 10 與第 21 個值推得）。

Ten staff gives very uneven shifts: mean waits range from 2.89 to 34.83 minutes. The E01 reference, seed 42 (5.04 minutes), was better than typical; only 7 of 30 shifts were shorter. When capacity just equals average demand, one shift says little, and the median of 30 is rough too: the true one lies between about 5.8 and 11.1 minutes (95%, from the 10th and 21st values).

## 2. 收班積壓與個別事件 · Closing backlog and incidents (E03)

![收班時等候台數 Robots waiting at closing](../../results/e03_backlog.svg)

| 人數 Staff | 收班等候台數中位數 Median waiting at closing | P95 | 個別事件等候 P95，各班中位數 Per-incident P95 wait, median shift (min) | 各班 P95 P95 shift |
|---|---|---|---|---|
| 8 | 127 | 178 | 155.5 | 215 |
| 10 | 11 | 33 | 19 | 46 |
| 12 | 0 | 6 | 4 | 8 |

八人每班結束時約有八分之一的機隊在排隊，另有 8 台維修中。模型每班從零積壓開始，沒有把這些帶到下一班。

With eight staff, about one eighth of the fleet is still queued at closing, plus 8 in repair. The model starts every shift empty and does not carry this backlog forward.

## 3. 自動復原 · Autonomous recovery (E04)

![自動復原 Autonomous recovery](../../results/e04_recovery.svg)

| 人數 Staff | 0% 成功次數中位數 Median successes | 90%，2 分鐘 min |
|---|---|---|
| 1 | 751,937 | 1,191,527 |
| 2 | 800,522.5 | 1,195,141.5 |
| 3 | 849,353 | 1,195,260 |
| 8 | 1,096,684.5 | 1,195,288 |
| 10 | 1,178,605 | 1,195,288 |
| 12 | 1,186,066 | 1,195,288 |

在這些假設下，90% 自動復原加 2 人，產出高於 12 人純人工；超過 2 人幾乎沒有增益。人工介入中位數從 12 人純人工的 1,180 件降到 119 件。

Under these assumptions, 90% recovery with 2 staff beats 12 staff without it, and staff beyond 2 add almost nothing. Median human interventions fall from 1,180 (12 staff, human only) to 119.

**時間成本 · Time cost.** 每次失敗都要先付出復原時間，包括最後仍需人工的 10%。2 人時的成功次數中位數：

Every failure pays the recovery time first, including the 10% that still need a human. Median successes with 2 staff:

| 每次復原分鐘 Recovery minutes | 1 | 2 | 5 | 10 |
|---|---|---|---|---|
| 成功次數 Successes | 1,196,321.5 | 1,195,141.5 | 1,191,634 | 1,185,818.5 |

不計排隊，每次失敗的平均停機為「復原時間 + 0.1 × 10 分鐘」，純人工為 10 分鐘，因此損益平衡點約 9 分鐘。復原要 10 分鐘時，產出略低於 12 人純人工，好處只剩省人力。

Ignoring queues, mean downtime per failure is recovery time + 0.1 × 10 minutes, against 10 minutes for humans, so break-even is about 9 minutes. At 10 minutes, output is slightly below 12 human-only staff and the only gain is fewer people.

## 相關研究 · Related work

業界和學界的做法，以及和這裡的差別：[參考文獻 references](../references/W01-W08.md)。What others do and how this differs.

## 限制 · Limitations

- 沒有真實工廠資料，不可用於人力定額。No real plant data; do not use for staffing decisions.
- 固定維修時間，未計走動、休息、技能差異。Repair time is constant; no travel, breaks or skill differences.
- 失敗彼此獨立，沒有共因故障。實際的同時故障會使排隊更長。Failures are independent. Common-cause failures would lengthen queues.
- 自動復原的成功率與時間固定且獨立，不受故障種類影響。Recovery odds and time are fixed and independent of failure type.
- 每班從全機隊正常開始，不延續積壓。Every shift starts with a healthy fleet and no inherited backlog.
- 只有 30 班，P95 是第 29 個值，尾端估計粗略。Only 30 shifts; P95 is the 29th value, so tails are rough.

## 重現 · Reproduce

    python3 -m experiments.w01_staffing

逐班資料 · Per-shift data: [shifts.csv](../../results/shifts.csv)。彙整 · Summary: [summary.csv](../../results/summary.csv)。定義與手算 · Definitions and hand check: [EXPERIMENTS.md](../EXPERIMENTS.md)。
