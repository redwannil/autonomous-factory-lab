# 無人工廠要先解決什麼？· What must an unmanned factory solve first?

十二週模擬實驗的總結，加上後續的繞路實驗（W14）。所有輸入都是自訂的合成假設，**沒有任何真實工廠資料，也還沒有外部的人重現或回饋**。數字用來比較做法，不能當成預測。

A summary of twelve weeks of simulation and a follow-up on detours (W14). Every input is a chosen, synthetic assumption. **No real plant data was used, and nobody outside has reproduced or commented on it yet.** Use the figures to compare choices, not as forecasts.

> **一句話 In one line**：機器人變多之後，難的不是單台多可靠，而是一個小問題會不會拖住其他機器人。Once a fleet grows, the hard part is not how reliable each robot is but whether one small problem holds up the rest.

## 五個結論 · Five conclusions

### 1. 平均夠用，不代表現場夠用 · Enough on average is not enough
- 1,000 台機器人、10 位維運人員剛好抵銷平均需求，但 30 班中，平均等候的中位數是 7.6 分鐘，最差的一班 34.8 分鐘；12 人時中位數降到 0.9 分鐘。With 10 staff exactly matching mean demand, the median shift waits 7.6 minutes and the worst 34.8; 12 staff cut the median to 0.9. ([W1](docs/findings/W01-staffing.md))
- 全部滿電開班時，210 座充電樁平均要等 95.5 分鐘，因為大家同時沒電。只錯開第一次充電，就降到 1.4 分鐘；但開班電量本來就分散時，錯開反而更差。From a full start, 210 chargers mean a 95.5-minute wait because all run low together. Staggering the first visit cuts it to 1.4, but makes things worse when charge is already mixed. ([W2](docs/findings/W02-charging.md))
- 同樣遺失 5% 的回報、10 秒回報一次、連續 5 次沒收到就示警：零星遺失幾乎沒有誤報，60 秒的斷線則每小時約 1,417 次。At the same 5% loss, 10-second reports and five misses give almost no false alarms with single losses and about 1,417 an hour with 60-second outages. ([W11](docs/findings/W11-observability.md))

### 2. 先找瓶頸，再加資源 · Find the limit before adding
- 產線從 24 台加到 48 台機器人，每小時都是約 45 件；在瓶頸站加一台機器，24 台機器人就有約 58 件。Going from 24 to 48 robots leaves a line at about 45 jobs an hour; one machine at the slow station raises it to about 58. ([W3](docs/findings/W03-bottleneck.md))
- 充電樁剛好夠用時，只加機器人幾乎沒有效果，要和充電樁一起加。When chargers are just enough, robots help only together with chargers. ([W12](docs/findings/W12-production-readiness.md))

### 3. 故障的代價是拖累別人 · A failure costs what it holds up
- 60 台機器人原地修理時，機器人只有約 0.7% 的時間故障或維修，產量卻少了約 25%，因為故障車擋住道路。機器人會避開故障車和塞車時，仍少約 7%。With on-site repair, 60 robots are out of work about 0.7% of the time, yet output falls about 25%, because failed robots block the road; about 7% if robots avoid failures and queues. ([W12](docs/findings/W12-production-readiness.md), [W14](docs/findings/W14-detour.md))
- **先清路大約抵得上多一個人。** 機器人不會繞路時，1 人先移開故障車每小時完成 2,256 個任務，勝過 2 人原地修理的 1,990；機器人會避開故障車和塞車時，兩者打平。**Clearing the road first is worth about one extra person.** If robots never detour, one person moving failed robots first delivers 2,256 jobs an hour against 1,990 for two repairing on site; if they avoid failures and queues, the two tie. ([W12](docs/findings/W12-production-readiness.md), [W14](docs/findings/W14-detour.md))
- 人數相同時，先清路在測過的 18 種比較中都較好。With equal staff, clearing first won all 18 comparisons. ([W14](docs/findings/W14-detour.md))

### 4. 測試通過不等於安全 · Passing tests is not safety
- 「有問題才擋」的測試只跑 1,000 次，失敗率加倍的版本有 95% 會過關。A 1,000-test check that blocks only on evidence of harm passes 95% of versions that fail twice as often. ([W7](docs/findings/W07-release-testing.md))
- 測試環境的失敗率只有現場一半時，即使測 20,000 次，這種版本仍有 98% 過關。If the test site shows half the field's failure rate, 98% still pass after 20,000 tests. ([W8](docs/findings/W08-simulation-gap.md))
- 分批更新要「看結果、能停、能退」才有用。遇到失敗率 5 倍的版本，一次全部更新損失 687,625 次成功，分批但不檢查損失 584,345 次，會檢查並退版的只損失 6,230 次。A staged rollout helps only if it checks, stops and rolls back: for a version failing five times as often, updating everyone loses 687,625 successes, stages without checks 584,345, stages with checks 6,230. ([W5](docs/findings/W05-ota.md))
- 退版失敗和斷線會削弱這層保護，目前沒有找到有效的防線。Failed rollbacks and lost links weaken this, and no strong defence was found. ([W6](docs/findings/W06-recovery.md), [W8](docs/findings/W08-simulation-gap.md))

### 5. 台數一多，交通比派工重要 · In large fleets traffic beats dispatch
- 任務不斷時，沒有解開互卡的方法，30 台以上每一班都會鎖死。On a busy floor with no way to undo deadlocks, every shift with 30 or more robots locks up. ([W9](docs/findings/W09-multi-robot.md))
- 兩家廠牌共 40 台：只共享任務，完成約 37%；只共享交通資訊，全部完成。但 20 台以下，共享任務比較有用。Two vendors with 40 robots complete about 37% when sharing only jobs and everything when sharing only traffic. Up to 20 robots, sharing jobs helps more. ([W10](docs/findings/W10-interoperability.md))
- 台數有上限：這個場地加到 80 台左右最多，之後越加越少。There is a largest useful fleet: about 80 robots on this floor, after which output falls. ([W12](docs/findings/W12-production-readiness.md))

## 換個假設還成立嗎？· Do they survive other assumptions?

**W13：** W12 的三個結論，各用 10 種改變檢查，機器人都不繞路：故障率、維修時間、到場時間、電量、裝卸時間，各往上和往下調一次，每次只改一項，各 30 班。判定標準在看到結果前就寫好。

**W13:** three W12 conclusions, checked against ten changes with robots that never detour: failure rate, repair time, walking time, battery and handling time, each moved up and down, one at a time, 30 shifts each. The rules were fixed before the results were seen.

![先清路 Clearing first](results/w13_clearing.svg)

| 結論 Conclusion | 結果 Result | 範圍 Range |
|---|---|---|
| 60 台時，1 人先移開勝過 2 人原地修理 One person clearing first beats two on site | **10 種改變都成立** Holds in all 10 | 每小時多 161 到 373 個任務 161 to 373 more jobs an hour |
| 故障少掉的產量，遠大於故障與維修的時間 Output lost far exceeds time out of work | **10 種改變都成立** Holds in all 10 | 產量少 15% 到 43%，時間只占 0.4% 到 1.2% Output −15% to −43% for 0.4% to 1.2% of time |
| 台數過多時產量下降 Too many robots lower output | **10 種改變都成立** Holds in all 10 | 高峰多在 80 台，電量減半時在 100 台 Peak at 80 robots, or 100 with half the battery |

**W14：** 讓機器人繞路後，第一個結論不再全部成立。只避開故障車時仍成立；也避開塞車時，40、60、80 台都分不出高下。故障造成的產量損失仍遠大於維修時間，但 60 台時從 25% 降到約 7%。第三個結論沒有用繞路重測。

**「都成立」只限這些改變。** 沒有同時改變多個假設，也沒有換另一種場地。W1–W11 的結論沒有做這項檢查。

**W14:** with detours the first conclusion no longer always holds. It survives when robots avoid only failed robots; when they also avoid queues, 40, 60 and 80 robots all show no clear difference. Failures still cost far more output than repair time, but at 60 robots the loss falls from 25% to about 7%. The third was not repeated with detours.

**"Holds" covers only these changes.** Several changes at once and other floors were not tested. W1–W11 were not checked this way.

## 量產評估沒算進去的事 · Left out of W12

以下是推論，沒有合在一起模擬。Reasoning only; these were not simulated together.

- **軟體更新 OTA**：壞版本不只會讓機器人故障，還會堵住道路。上面的檢查中，失敗率加倍使 60 台原地修理的產量從 1,990 降到 1,603，約少 19%。W5–W8 沒有塞車，可能低估更新出錯的代價。A bad version also blocks roads. In the check above, doubling the failure rate cuts output at 60 robots from 1,990 to 1,603 with on-site repair, about 19%. W5–W8 had no traffic, so they may understate the cost.
- **兩家廠牌 Two vendors**：沒有共享交通資訊時，互卡要等人來，和故障搶同一批人力。台數上限可能比 80 台低。Without shared traffic data, jams would compete with failures for the same people, and the largest useful fleet may be below 80.

## 依問題找答案 · Find an answer

| 問題 Question | 報告 Report |
|---|---|
| 要幾位維運人員？自動復原值得嗎？ How many staff? Is recovery worth it? | [W1](docs/findings/W01-staffing.md) |
| 要幾座充電樁，怎麼排？ How many chargers, in what order? | [W2](docs/findings/W02-charging.md) |
| 產線卡在哪？ Where is the bottleneck? | [W3](docs/findings/W03-bottleneck.md) |
| 用自己的數字試算 Try my own numbers | [試算器 Calculator](docs/CALCULATOR.md) (W4) |
| 新版軟體怎麼上線？ How to roll out software? | [W5](docs/findings/W05-ota.md) |
| 更新出錯怎麼救？ How to recover from a bad update? | [W6](docs/findings/W06-recovery.md) |
| 要測幾次？ How many tests? | [W7](docs/findings/W07-release-testing.md) |
| 測試環境和現場不同怎麼辦？ What if tests differ from the field? | [W8](docs/findings/W08-simulation-gap.md) |
| 任務怎麼派、放幾台？ How to dispatch, how many robots? | [W9](docs/findings/W09-multi-robot.md) |
| 兩家廠牌要共享什麼？ What should two vendors share? | [W10](docs/findings/W10-interoperability.md) |
| 多久回報一次？ How often to report? | [W11](docs/findings/W11-observability.md) |
| 接下來該加什麼？ What to add next? | [W12](docs/findings/W12-production-readiness.md) |
| 機器人會繞路時呢？ What if robots can detour? | [W14](docs/findings/W14-detour.md) |

## 限制與外部回饋 · Limitations and feedback

- 限制依「可能太樂觀、太悲觀、方向不明」整理在 [LIMITATIONS.md](docs/LIMITATIONS.md)。Limitations are sorted by likely direction there.
- **外部回饋：尚無。** 截至 2026-12-24，沒有 issue、留言或已知的獨立重現。**External feedback: none.** No issues, comments or known independent reproductions as of 2026-12-24.
- 最想知道的事：換成雙向道或更好的路線規劃，結論 3 和 5 還剩多少？你的現場有哪個假設明顯不對？Most wanted: how much of conclusions 3 and 5 survives on two-way roads or with better path planning, and which assumption is clearly wrong where you work?

## 自己重跑 · Reproduce

需要 Python 3.11 以上，不用安裝套件。Python 3.11 or later, no packages.

    python3 reproduce.py w3     # 只跑一週 one week
    python3 reproduce.py        # 全部，四核心約 80 分鐘 everything, about 80 minutes on four cores

程式在暫存資料夾重跑，再逐檔和 `results/` 比對，不會改動專案。It reruns in a temporary folder and compares every file with `results/`; the project is not changed.
