# 換成現有的規劃方法，台數還有上限嗎？· Does fleet size still peak with established planners?

> **更新 Update（2026-12-29）：** 400 台的差距：地圖上的死路會讓整場卡死，這些平均值主要在量多久才卡死。約 11% 的差距仍不明。見 [W27](W27-loose-ends.md)。The gap at 400 robots: dead ends on the map bring everyone to a halt, and these means mostly measure when. About 11% is still unexplained.

W9 到 W19 的機器人用自訂的走法。這裡換成兩種已發表的方法，並先檢查我們的程式對不對。所有場地和輸入都是假設。

W9 to W19 used our own ways of moving. Here two published planners take over, after a check that our code is right. All floors and inputs are assumptions.

- **PIBT**：每一步都重新決定，擋路的要讓（Okumura 等人 2019）· decides anew each step; whoever is in the way must yield
- **視窗規劃 Windowed A\***：往後預約 16 步，每 8 步重排（Silver 2005）· reserves 16 steps ahead and plans again every 8
- **不可緊跟 No following**：W9 的規則，前一格空了才能進 · W9's rule: a cell must be empty before a robot enters

## 1. 先檢查程式 · First, is the code right?

同一張公開地圖（random-32-32-10，922 格）、每種台數 100 次、每次 1,000 步。論文數字是從圖上讀的（[Okumura 與 Nagai 2025](https://arxiv.org/abs/2505.12623) 圖 4，「Vacancy」）。Same public map, 100 runs of 1,000 steps each. The paper's values are read off its Fig. 4 by eye.

| 台數 Robots | 我們，每步到達數 Ours, goals per step | 論文 Paper | 差 Difference |
|---|---|---|---|
| 100 | 3.78 ±0.14 | 約 about 3.8 | 0% |
| 200 | 4.79 ±0.37 | 約 about 4.8 | 0% |
| 300 | 4.81 ±0.39 | 約 about 4.9 | −2% |
| 400 | 4.36 ±0.22 | 約 about 5.1 | **−14%** |

- **100 到 300 台吻合；400 台（每 100 格 43 台）少 14%，原因還沒找到。** **100 to 300 robots match; 400, or 43 per 100 cells, is 14% lower and we do not know why.** 論文圖上的誤差帶也很寬。The paper's own bands are wide too.
- **之後又查過（2026-12-29）：** 換 160 組新種子，400 台是 4.69 ±0.25，低 8%，所以原本的 14% 有一部分是抽樣運氣。到達目標時重抽同分順位沒有影響（4.66 ±0.24）。這些是快速檢查。Checked again: 160 new seeds give 4.69 ±0.25 at 400 robots, 8% low, so part of the 14% was chance. Drawing the tie-breaker anew at each goal changes nothing (4.66 ±0.24). These are quick checks.
- 這次檢查找到一個錯誤：程式沒有禁止兩台互換位置。我們的場地都是單向車道，不可能發生，所以舊結果不變；已修正。The check found a mistake: nothing kept two robots from changing places. Our lanes all run one way, so it could not happen there and no earlier result changes. It is fixed.

## 2. 高峰來自移動規則 · The peak comes from the movement rule (E70)

![台數 Fleet size](../../results/w20_sizes.svg)

沒有故障，10 班平均。No failures, mean of 10 shifts.

| 場地 Floor | 可緊跟：PIBT 與視窗規劃 Following: both planners | 不可緊跟 No following |
|---|---|---|
| 單行，停在路上 One-way, stops on the road | 到每 100 格 48 台仍在升 still rising at 48 per 100 cells | 高峰 peak 15，之後少 then −80% |
| 雙向，停在路上 Two-way, stops on the road | 到 50 台仍在升 still rising at 50 | 高峰 peak 15，−62% |
| 雙向，停在路邊 Two-way, stops beside the road | 到 49 台仍在升 still rising at 49 | 高峰 peak 8，−69% |

- **「台數有上限」只在不可緊跟的規則下成立。** 那是「一次只准一台進入一格」的預約式控制，業界也在用；[Varambally 等人 2022](https://vsumanth99.github.io/publication/mapf-model) 有相同的曲線。**Fleet size has a low limit only under the rule without following.** That is how reservation-based control works, which industry also uses; Varambally et al. show the same shape.
- 可緊跟時，增加的好處也越來越小：停在路邊的場地從 120 台加到 180 台（+50%），PIBT 只多 11%。With following, gains still shrink: on the floor with side bays, 50% more robots, from 120 to 180, add 11% with PIBT.
- 沒有測每 100 格 50 台以上。More than 50 per 100 cells was not tried.

## 限制 · Limits

- 轉彎不花時間；「可緊跟」需要很可靠的定位和通訊。Turning takes no time, and following needs very reliable positions and links.
- 不可緊跟時走固定的最短路，沒有配上更好的規劃。The rule without following was run with fixed shortest routes only.
- 場地最多 400 格。Floors have 400 cells at most.

## 重現 · Reproduce

    python3 -m experiments.w20_planners

四核心約 15 分鐘。About 15 minutes on four cores.

[w20_benchmark.csv](../../results/w20_benchmark.csv) · [w20_shapes.csv](../../results/w20_shapes.csv) · [w20_sizes.csv](../../results/w20_sizes.csv) · [文獻 References](../references/fulltext-planning.md)
