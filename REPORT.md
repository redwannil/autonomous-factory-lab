# 無人工廠要先解決什麼？· What must an unmanned factory solve first?

用模擬回答機器人工廠的維運問題，彙整 W1 到 W19。所有輸入都是自訂的合成假設，**沒有任何真實工廠資料，也還沒有外部的人重現或回饋**。數字用來比較做法，不能當成預測。

Simulation answers to questions about running a robot factory, W1 to W19. Every input is a chosen, synthetic assumption. **No real plant data was used, and nobody outside has reproduced or commented on it yet.** Use the figures to compare choices, not as forecasts.

> **一句話 In one line**：機器人變多之後，難的不是單台多可靠，而是一個小問題會不會拖住其他機器人。Once a fleet grows, the hard part is not how reliable each robot is but whether one small problem holds up the rest.

## 1,000 台機器人，能不中斷生產地更新嗎？· Can 1,000 robots be updated without interrupting production?

**在正常工廠很有機會，但沒有策略能保證；在問題很多的工廠，測過的都做不到。** 可以在 [Dashboard](dashboard/index.html) 自己試（下載後用瀏覽器開啟）。

**Very likely on a normal site, though no strategy guarantees it; on a site with many problems none tested manages it.** Try it in the dashboard (download it and open it in a browser).

| 做法 What to do | 正常工廠的結果 On a normal site |
|---|---|
| 趁充電時更新 Update at the charger | 平均最差的一小時只少約 0.2%；一次全部更新少約 15% About 0.2% lost in the worst hour on average, against 15% for everyone at once |
| 分批檢查、能退版 Check in batches, able to roll back | 失敗率加倍的版本只少約 0.1%；不檢查少 15–18% A version failing twice as often costs about 0.1%, against 15–18% without checks |
| 更新完繼續檢查 Keep checking afterwards | 12 小時後才出現的錯誤只少 0.37%；更新完就停止檢查，少 21–43% A bug that appears after 12 hours costs 0.37%, against 21–43% if checks end with the rollout |

這樣做時，約 96–97% 的班次能在 24 小時內完成，但 300 班還不足以確定高於 95%。([W17](docs/findings/W17-update-strategies.md)) About 96–97% of runs then finish within 24 hours; 300 runs are not enough to be sure that this is above 95%.

## 六個結論 · Six conclusions

### 1. 平均夠用，不代表現場夠用 · Enough on average is not enough
- 1,000 台機器人、10 位維運人員剛好抵銷平均需求，但 30 班中，平均等候的中位數是 7.6 分鐘，最差的一班 34.8 分鐘；12 人時中位數降到 0.9 分鐘。With 10 staff exactly matching mean demand, the median shift waits 7.6 minutes and the worst 34.8; 12 staff cut the median to 0.9. ([W1](docs/findings/W01-staffing.md))
- 全部滿電開班時，210 座充電樁平均要等 95.5 分鐘，因為大家同時沒電。只錯開第一次充電，就降到 1.4 分鐘；但開班電量本來就分散時，錯開反而更差。From a full start, 210 chargers mean a 95.5-minute wait because all run low together. Staggering the first visit cuts it to 1.4, but makes things worse when charge is already mixed. ([W2](docs/findings/W02-charging.md))
- 同樣遺失 5% 的回報、10 秒回報一次、連續 5 次沒收到就示警：零星遺失幾乎沒有誤報，60 秒的斷線則每小時約 1,417 次。At the same 5% loss, 10-second reports and five misses give almost no false alarms with single losses and about 1,417 an hour with 60-second outages. ([W11](docs/findings/W11-observability.md))

### 2. 先找瓶頸，再加資源 · Find the limit before adding
- 產線從 24 台加到 48 台機器人，每小時都是約 45 件；在瓶頸站加一台機器，24 台機器人就有約 58 件。Going from 24 to 48 robots leaves a line at about 45 jobs an hour; one machine at the slow station raises it to about 58. ([W3](docs/findings/W03-bottleneck.md))
- 充電樁剛好夠用時，只加機器人幾乎沒有效果，要和充電樁一起加。When chargers are just enough, robots help only together with chargers. ([W12](docs/findings/W12-production-readiness.md))

### 3. 故障的代價是拖累別人 · A failure costs what it holds up
- 60 台機器人原地修理時，機器人只有約 0.7% 的時間故障或維修，產量卻少了約 25%，因為故障車擋住道路。機器人會避開故障車和塞車時，仍少約 7%。With on-site repair, 60 robots are out of work about 0.7% of the time, yet output falls about 25%, because failed robots block the road; about 7% if robots avoid failures and queues. ([W12](docs/findings/W12-production-readiness.md), [W14](docs/findings/W14-detour.md))
- **人數相同時，先把故障車移開都比原地修理好：** 兩種場地、三種走法、三種台數，在測過的 36 種比較中全部成立。**With equal staff, moving a failed robot off the road first always beat repairing it on site**: all 36 comparisons over two floors, three routes and three fleet sizes. ([W14](docs/findings/W14-detour.md), [W19](docs/findings/W19-two-way.md))
- **先清路至少抵得上多一個人。** 1 人先移開，和 2 人原地修理相比：多數情況較好，只有單行道且機器人會避塞車時打平。**Clearing the road first is worth at least one extra person.** One person moving first does better than two on site in most cases, and ties only on the one-way floor when robots avoid queues. ([W14](docs/findings/W14-detour.md), [W19](docs/findings/W19-two-way.md))

### 4. 測試通過不等於安全 · Passing tests is not safety
- 「有問題才擋」的測試只跑 1,000 次，失敗率加倍的版本有 95% 會過關。A 1,000-test check that blocks only on evidence of harm passes 95% of versions that fail twice as often. ([W7](docs/findings/W07-release-testing.md))
- 測試環境的失敗率只有現場一半時，即使測 20,000 次，這種版本仍有 98% 過關。If the test site shows half the field's failure rate, 98% still pass after 20,000 tests. ([W8](docs/findings/W08-simulation-gap.md))
- 分批更新要「看結果、能停、能退」才有用。遇到失敗率 5 倍的版本，一次全部更新損失 687,625 次成功，分批但不檢查損失 584,345 次，會檢查並退版的只損失 6,230 次。A staged rollout helps only if it checks, stops and rolls back: for a version failing five times as often, updating everyone loses 687,625 successes, stages without checks 584,345, stages with checks 6,230. ([W5](docs/findings/W05-ota.md))
- **檢查時拿過時的失敗率比較，會把好版本退掉。** 帳面 0.10%、實際 0.14% 時，超過九成的好版本被誤停。**Checking against an outdated failure rate rolls back good versions**: over 90% of them when the nominal rate is 0.10% and the real one 0.14%. ([W17](docs/findings/W17-update-strategies.md))

### 5. 台數一多，交通比派工重要 · In large fleets traffic beats dispatch
- 任務不斷時，沒有解開互卡的方法，30 台以上每一班都會鎖死。On a busy floor with no way to undo deadlocks, every shift with 30 or more robots locks up. ([W9](docs/findings/W09-multi-robot.md))
- 兩家廠牌共 40 台：只共享任務，完成約 37%；只共享交通資訊，全部完成。但 20 台以下，共享任務比較有用。Two vendors with 40 robots complete about 37% when sharing only jobs and everything when sharing only traffic. Up to 20 robots, sharing jobs helps more. ([W10](docs/findings/W10-interoperability.md))
- 兩種場地都有台數上限，之後越加越少。Both floors have a largest useful fleet, after which output falls. ([W12](docs/findings/W12-production-readiness.md), [W19](docs/findings/W19-two-way.md))

### 6. 看餘裕，不要只看單一問題 · Look at spare capacity, not single problems
- 12 人的 1,000 台工廠，13 種問題單獨發生都只少不到 4% 的產量，一起發生卻少約 19%。On a 1,000-robot site with 12 people, 13 problems cost under 4% each alone and about 19% together. ([W16](docs/findings/W16-scenarios.md))
- 老機器人單獨只少 0.7%，和其他問題一起時少 6.3%，因為大家搶同一組維修人員。這只發生在人力從夠用變成不夠時。Old robots cost 0.7% alone and 6.3% among the others, because all need the same repair crew. This happens only when that crew goes from enough to too few. ([W16](docs/findings/W16-scenarios.md))

## 哪些經得起考驗？· What held up?

| 結論 Conclusion | 換 10 種假設 Ten changed assumptions (W13) | 會繞路 Detours (W14) | 換場地 Another floor (W19) |
|---|---|---|---|
| 人數相同時，先移開較好 Moving first wins with equal staff | 未測 not tested | ✓ 18/18 | ✓ 18/18 |
| 1 人先移開勝過 2 人原地 One clearing beats two on site | ✓ 10/10 | 有條件 only if queues are not avoided | ✓，避塞車時也較好 also when avoiding queues |
| 故障的代價遠大於停機時間 A failure costs far more than its down time | ✓ 10/10 | ✓，但 25% 降到約 7% but 25% becomes about 7% | ✓ 3/3 |
| 台數過多時產量下降 Too many robots lower output | ✓ 10/10 | 未測 not tested | ✓ 4/4 |

W13 每次只改一個假設，機器人都不繞路；W19 只多測了一個場地。其他結論沒有做這些檢查。W13 changes one assumption at a time with robots that never detour; W19 adds one floor. The other conclusions were not checked this way.

![先清路 Clearing first](results/w19_clearing.svg)

## 哪些被推翻或收斂？· What was overturned or narrowed?

- **「先清路勝過多一個人」**：機器人在單行道上會避塞車時，只是打平（W14）；換成雙向道又較好（W19）。**"Clearing first beats an extra person"** is only a tie on the one-way floor when robots avoid queues, and holds again on two-way roads.
- **獨立審核**找到 1 個重大、7 個主要、16 個次要問題，並已更正主要的部分：W16「問題會互相放大」要加上條件；W17 的判定從「是」改為「不確定」，並重跑實驗。**An independent review** found 1 critical, 7 major and 16 minor problems. W16's "problems grow together" got its condition, and W17 was rerun and its verdicts went from "yes" to "unclear". 細節見 [PROGRESS.md](PROGRESS.md)。

審核和實驗都由 AI 協助完成，不等於外部同儕審查。Both the experiments and the review were done with AI help; this is not outside peer review.

## 哪些是新的？· What is new?

- **大多不是新發現。** 塞車限制台數、故障車拖累車隊、趁充電更新、用對照組檢查，都有既有研究、產品或專利。**Mostly nothing.** Traffic limiting fleets, failed vehicles holding up others, updating at the charger and checking against a control group all exist in research, products or patents.
- **沒查到相同研究的是取捨的大小：** 先清路相當於多少維修人力。這只代表約 14 次搜尋沒找到，不代表首創。**Not found elsewhere: the size of one trade-off**, how much repair staff clearing the road is worth. That means about 14 searches without a match, not a first.
- 參考文獻都只看過搜尋摘要：[W1–W8](docs/references/W01-W08.md)、[W9–W17](docs/references/W09-W17.md)。All references were seen only as search summaries.

## 依問題找答案 · Find an answer

| 問題 Question | 報告 Report |
|---|---|
| 要幾位維運人員？自動復原值得嗎？ How many staff? Is recovery worth it? | [W1](docs/findings/W01-staffing.md) |
| 要幾座充電樁，怎麼排？ How many chargers, in what order? | [W2](docs/findings/W02-charging.md) |
| 產線卡在哪？ Where is the bottleneck? | [W3](docs/findings/W03-bottleneck.md) |
| 用自己的數字試算 Try my own numbers | [試算器 Calculator](docs/CALCULATOR.md) (W4) |
| 新版軟體怎麼上線？ How to roll out software? | [W5](docs/findings/W05-ota.md)、[W17](docs/findings/W17-update-strategies.md) |
| 更新出錯怎麼救？ How to recover from a bad update? | [W6](docs/findings/W06-recovery.md) |
| 要測幾次？ How many tests? | [W7](docs/findings/W07-release-testing.md) |
| 測試環境和現場不同怎麼辦？ What if tests differ from the field? | [W8](docs/findings/W08-simulation-gap.md) |
| 任務怎麼派、放幾台？ How to dispatch, how many robots? | [W9](docs/findings/W09-multi-robot.md) |
| 兩家廠牌要共享什麼？ What should two vendors share? | [W10](docs/findings/W10-interoperability.md) |
| 多久回報一次？ How often to report? | [W11](docs/findings/W11-observability.md) |
| 接下來該加什麼？ What to add next? | [W12](docs/findings/W12-production-readiness.md) |
| 故障車先修還是先移？ Repair a failed robot or move it first? | [W14](docs/findings/W14-detour.md)、[W19](docs/findings/W19-two-way.md) |
| 哪些問題合在一起會更糟？ Which problems get worse together? | [W16](docs/findings/W16-scenarios.md) |

## 限制與外部回饋 · Limitations and feedback

- **1,000 台的模型沒有地圖，** 故障車不會擋路；有地圖的模型最多約 80 到 120 台。兩者還沒有接在一起，所以更新出錯的代價可能被低估。**The 1,000-robot model has no map**, so failed robots block nobody; the models with a map hold about 80 to 120. They are not joined yet, so the cost of a bad update may be understated.
- **路線規劃很簡單，** 還沒有和現有的多機路徑規劃方法比較。**Path planning is simple** and was not compared with established multi-robot planners.
- 全部限制依「可能太樂觀、太悲觀、方向不明」整理在 [LIMITATIONS.md](docs/LIMITATIONS.md)。All limitations are sorted there by likely direction.
- **外部回饋：尚無。** 截至 2026-12-25，沒有 issue、留言或已知的獨立重現。**External feedback: none.** No issues, comments or known independent reproductions as of 2026-12-25.
- 最想知道的事：在你的場地，移開一台故障車要多久？哪個假設明顯不對？Most wanted: how long does it take to move a failed robot at your site, and which assumption is clearly wrong?

## 自己重跑 · Reproduce

需要 Python 3.11 以上，不用安裝套件。Python 3.11 or later, no packages.

    python3 reproduce.py w3     # 只跑一週 one week
    python3 reproduce.py        # 全部，四核心約 80 分鐘 everything, about 80 minutes on four cores

程式在暫存資料夾重跑，再逐檔和 `results/` 比對，不會改動專案。It reruns in a temporary folder and compares every file with `results/`; the project is not changed.
