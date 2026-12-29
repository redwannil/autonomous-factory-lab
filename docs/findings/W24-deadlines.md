# 任務有交期時，先管好派工還有用嗎？· Does better dispatch still pay when every job is due?

[W21](W21-move-or-repair.md) 發現「不派車去封閉的點」最有效，但假設別處永遠有工作可以替代。這裡拿掉這個假設：任務隨機到來，每一件都要做，超過 15 分鐘就算遲到。判定規則在正式種子執行前寫好，但寫的時候已看過試跑結果。所有輸入皆為假設。

W21 found that not sending robots to closed stops helps most, but it assumed that other work can always take its place. Here that assumption goes: jobs arrive at random, each must be done, and one that takes over 15 minutes is late. The rules were written before the published seeds were run, but after trials. Every input is an assumption.

**有用，而且差別更大。** 只看產量會低估問題：需求不高時，產量幾乎一樣，遲到的任務卻差很多。

**Yes, and the difference is larger.** Output hides it: with spare capacity the output is nearly the same, but the share of late jobs is not.

| 結論 Claim（每小時 3,200 件、平均修 10 分鐘） | 結果 Result |
|---|---|
| A 等封閉的點開放再派，遲到比照派少 Waiting beats sending | **成立** Holds，少 15.3 ±9.5 個百分點 points |
| B 再限制同時最多 4 台去同一點，遲到更少 At most 4 robots per stop beats waiting alone | **不確定** Unclear，1.5 ±1.7 |
| C 派工改好後，拖走仍有幫助，但比改派工小 Towing still helps, by less than dispatch did | **成立** Holds，0.5 ±0.2 對 against 16.8 |
| D 需求不高時，產量看不出派工的差別，遲到看得出 At 2,500 an hour, output hides what late jobs show | **成立** Holds，產量差 0.4%，遲到差 3.9 ±3.7 個百分點 |

三種派工 Three kinds of dispatch：**照派 send**，照樣派車去封閉的點；**等開放 wait**，等開放後再派；**再限 4 台 max 4**，等開放後再派，而且同時最多 4 台開往同一點。

## 1. 遲到的任務 · Late jobs

![遲到的任務 Late jobs](../../results/w24_late.svg)

30 班平均，原地修；最後一欄是派工改好後再改成拖走。沒有故障時，三種需求量都沒有任務遲到。Mean of 30 shifts, repaired on site; the last column adds towing to the best dispatch. Without failures no job is late at any load.

| 每小時任務 Jobs per hour | 平均維修 Mean repair | 照派 Send | 等開放 Wait | 再限 4 台 Max 4 | 再加拖走 And tow |
|---|---|---|---|---|---|
| 2,500 | 10 分 min | 4.5% | 0.8% | 0.6% | 0.1% |
| 3,200 | 10 分 | 17.5% | 2.2% | 0.7% | 0.2% |
| 3,800 | 10 分 | 51.8% | 18.7% | 4.9% | 0.1% |
| 2,500 | 40 分 | 64.4% | 16.4% | 7.2% | 2.3% |
| 3,200 | 40 分 | 79.7% | 31.1% | 10.5% | 2.7% |
| 3,800 | 40 分 | 87.5% | 59.6% | 30.3% | **6.5%** |

- **改派工不用買設備，卻少掉大部分的遲到。** **Changing the dispatch needs no equipment and removes most late jobs.**
- **很忙、又修得久時，拖走仍然很重要。** 每小時 3,800 件、修 40 分鐘時，派工改好後再拖走，遲到又少 23.8 ±6.6 個百分點。W21「派工改好後，拖走只多 1.5%」只適用於修 10 分鐘左右。**When it is busy and repairs are long, towing still matters**: it removes another 23.8 ±6.6 points after the dispatch is fixed. W21's small gain from towing holds only for repairs of about 10 minutes.
- **只拖走、不改派工，也有幫助，但不穩定。** 3,200 件、修 10 分鐘時少 13.3 ±8.6 個百分點，但最差的一班仍有 49% 遲到；改派工加上限制後，最差是 3%。**Towing without better dispatch helps too, but unreliably**: 13.3 ±8.6 points, yet the worst shift still has 49% late, against 3% with the better dispatch.
- **限制 4 台在最忙或修得久時才看得出好處**（少 9 到 29 個百分點）。這些比較沒有事先寫成判定。**The limit of 4 shows its worth only when it is busiest or repairs are long** (9 to 29 points); these comparisons were not among the claims.

## 2. 為什麼不能只看產量？· Why output is not enough

每小時 2,500 件、修 10 分鐘時，三種派工完成的數量差不到 0.4%。機器人有餘裕，晚一點還是做得完。但照派時，最差的一班有 41% 的任務遲到，限制 4 台時是 2%。At 2,500 jobs an hour the three rules differ by under 0.4% in jobs done, since there is time to catch up. But with "send" the worst shift has 41% late jobs, against 2% with the limit.

## 3. 模型 · The model

- W21 的場地、100 台、2 位人員、PIBT、人員四周 1 格封閉，每台每運轉 50 小時故障一次。W21's floor with 100 robots, 2 staff, PIBT, 1 cell closed round people and a failure per 50 operating hours.
- 任務隨機到來，先到的先派給最近的空車。封閉點的任務會等，不會消失。Jobs arrive at random; the oldest goes to the closest free robot. Jobs at closed stops wait and do not vanish.
- 沒工作的機器人會讓路。第一次試跑沒有這條規則，空車佔住停靠格，場地幾乎停擺。Robots without a job give way; without that rule, idle robots filled the stops in an early trial and the floor nearly stopped.
- 沒做完的任務也算遲到；最後 15 分鐘才到的不計。Jobs left undone count as late; those that arrive in the last 15 minutes are not counted.

## 限制 · Limits

- 15 分鐘和上限 4 台是自選的，沒有找最佳值；試跑時上限 1 太嚴、2 和 4 差不多。Both 15 minutes and 4 robots are our choices; in trials 1 was too strict, while 2 and 4 were close.
- 所有任務一樣急，沒有優先順序。All jobs are equally urgent.
- 只測一種場地和一種規劃方法。One floor and one planner only.

## 重現 · Reproduce

    python3 -m experiments.w24_deadlines

四核心約 15–40 分鐘。About 15 to 40 minutes on four cores.

[w24_claims.csv](../../results/w24_claims.csv) · [w24_summary.csv](../../results/w24_summary.csv) · [w24_shifts.csv](../../results/w24_shifts.csv)
