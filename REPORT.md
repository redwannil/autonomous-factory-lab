# 無人工廠要先解決什麼？· What must an unmanned factory solve first?

用模擬回答機器人工廠的維運問題，彙整 W1 到 W29。所有輸入都是自訂的合成假設，**沒有任何真實工廠資料，也還沒有外部的人重現或回饋**。數字用來比較做法，不能當成預測。

Simulation answers to questions about running a robot factory, W1 to W29. Every input is a chosen, synthetic assumption. **No real plant data was used, and nobody outside has reproduced or commented on it yet.** Use the figures to compare choices, not as forecasts.

> **一句話 In one line**：機器人變多之後，難的不是單台多可靠，而是一個小問題會不會拖住其他機器人。Once a fleet grows, the hard part is not how reliable each robot is but whether one small problem holds up the rest.

## 1,000 台機器人，能不中斷生產地更新嗎？· Can 1,000 robots be updated without interrupting production?

**在這個模型的正常工廠，如果新舊版能同時運作，很有機會，但沒有策略能保證；在問題很多的工廠，測過的都做不到。** 可以在 [Dashboard](dashboard/index.html) 自己試（下載後用瀏覽器開啟）。

**Very likely on a normal site in this model, if old and new versions can work side by side, though no strategy guarantees it; on a site with many problems none tested manages it.** Try it in the dashboard (download it and open it in a browser).

| 做法 What to do | 故障各自獨立時的結果（W17，舊故障模型） With independent failures (W17, older failure model) |
|---|---|
| 趁充電時更新 Update at the charger | 平均最差的一小時只少約 0.2%；一次全部更新少約 15% About 0.2% lost in the worst hour on average, against 15% for everyone at once |
| 分批檢查、能退版 Check in batches, able to roll back | 失敗率加倍的版本只少約 0.1%；不檢查少 15–18% A version failing twice as often costs about 0.1%, against 15–18% without checks |
| 更新完繼續檢查 Keep checking afterwards | 12 小時後才出現的錯誤只少 0.37%，更新完就停止檢查則少 21–43%。**故障會成群時，這個做法常誤停好版本，見下方。** A bug that appears after 12 hours costs 0.37%, against 21–43% if checks end with the rollout. **When failures cluster this often stops good versions; see below.** |

這樣做時，約 96–97% 的班次能在 24 小時內完成，但 300 班還不足以確定高於 95%。([W17](docs/findings/W17-update-strategies.md)) About 96–97% of runs then finish within 24 hours; 300 runs are not enough to be sure that this is above 95%.

**換成較接近實測的故障後，要改兩件事（[W23](docs/findings/W23-update-tests.md)）。** 上表是故障各自獨立時的結果。**With failures closer to measured ones, two things change.** The table above assumes independent failures.

- **「更新完繼續檢查」不能只拿更新前的資料比。** 機器人平均兩台一起壞時，這種檢查會誤停 26% 的好版本，每群 5 台時 57%。改用同時間的舊版機器人和累積檢定，誤停不到 1%。**Later checks must not rely on the time before the update**: with clusters of 2 that stops 26% of good versions, with clusters of 5 57%. Robots kept on the old version and one cumulative test bring it to 1% or less.
- **要擋住半天後才出現的錯誤，就得讓幾百台晚一點更新。** 只留 30 台舊版少 20.8%，留 400 台少 0.9%；但這樣就無法在 24 小時內更新 95%。**To stop a bug that shows after half a day, a few hundred robots must wait.** Holding back 30 costs 20.8%, 400 costs 0.9%, but then 95% within 24 hours is out of reach.
- **另一條路是盯著維修隊伍：** 40 台在等就叫 26 人支援，這種錯誤的損失由 20.8% 降到 2.0%；等更新被判定有問題才叫，仍少 18.1%。**The other way is to watch the repair queue**: calling 26 people when 40 robots wait cuts the loss from such a bug from 20.8% to 2.0%; calling when the update is found to be bad still leaves 18.1%. ([W25](docs/findings/W25-extra-staff.md))
- **故障車會擋路時，損失更大，建議不變：** 把地圖接進 1,000 台模型後，同樣的錯誤少 27.9%，不是 19.8%；叫人支援再加上保留 200 台舊版，可壓到 2.1%。**When stopped robots block the road the losses grow, but the advice stands**: with the map joined to the 1,000 robots the same bug costs 27.9% instead of 19.8%; help and 200 robots held back bring it to 2.1%. ([W26](docs/findings/W26-joined.md))
- **如果整個車隊必須用同一版，上面的做法不能用，得停線。** 在夜班全停會讓約 1.5 萬件任務遲到，白天約 7.5 萬件；先載好再切換可少 83%。逐隊停只有在車隊能互相支援時才有用，這時夜班沒有任務遲到。**If the whole fleet must run one version, none of this applies and it has to stop.** Stopping all at night makes about 15,000 jobs late, by day about 75,000; loading beforehand cuts that by 83%. Going fleet by fleet helps only if fleets can take each other's jobs; then no job is late at night. ([W29](docs/findings/W29-one-version.md))

## 六個結論 · Six conclusions

### 1. 平均夠用，不代表現場夠用 · Enough on average is not enough
- 1,000 台機器人、10 位維運人員剛好抵銷平均需求，但 30 班中，平均等候的中位數是 7.6 分鐘，最差的一班 34.8 分鐘；12 人時中位數降到 0.9 分鐘。With 10 staff exactly matching mean demand, the median shift waits 7.6 minutes and the worst 34.8; 12 staff cut the median to 0.9. ([W1](docs/findings/W01-staffing.md))
- **故障更像實測時，12 人不再夠：** 小停頓和硬體故障混合、平均 2 台一起壞、人要走 2 分鐘，中位數變成 8.8 分鐘；16 人才降到 0.7。**With failures closer to measured ones, 12 people are no longer enough**: the median becomes 8.8 minutes, and 16 people bring it to 0.7. ([W22](docs/findings/W22-measured-faults.md))
- 全部滿電開班時，210 座充電樁平均要等 95.5 分鐘，因為大家同時沒電。只錯開第一次充電，就降到 1.4 分鐘；但開班電量本來就分散時，錯開反而更差。From a full start, 210 chargers mean a 95.5-minute wait because all run low together. Staggering the first visit cuts it to 1.4, but makes things worse when charge is already mixed. ([W2](docs/findings/W02-charging.md))
- 充到 80% 就走，180 座樁做的工作比充滿時的 240 座多。Leaving the charger at 80%, 180 chargers do more work than 240 at 100%. ([W22](docs/findings/W22-measured-faults.md))
- **1,000 台也一樣：** 充到 80% 時，180 座樁比充滿時的 240 座多做 2.7%，更新也早約 3.5 小時完成；壞版本則擴散得稍快。**The same holds for 1,000 robots**: at 80%, 180 chargers do 2.7% more than 240 at 100%, and updates finish about 3.5 hours sooner, though a bad version spreads slightly faster. ([W27](docs/findings/W27-loose-ends.md))
- 同樣遺失 5% 的回報、10 秒回報一次、連續 5 次沒收到就示警：零星遺失幾乎沒有誤報，60 秒的斷線則每小時約 1,417 次。At the same 5% loss, 10-second reports and five misses give almost no false alarms with single losses and about 1,417 an hour with 60-second outages. ([W11](docs/findings/W11-observability.md))

### 2. 先找瓶頸，再加資源 · Find the limit before adding
- 產線從 24 台加到 48 台機器人，每小時都是約 45 件；在瓶頸站加一台機器，24 台機器人就有約 58 件。Going from 24 to 48 robots leaves a line at about 45 jobs an hour; one machine at the slow station raises it to about 58. ([W3](docs/findings/W03-bottleneck.md))
- 充電樁剛好夠用時，只加機器人幾乎沒有效果，要和充電樁一起加。When chargers are just enough, robots help only together with chargers. ([W12](docs/findings/W12-production-readiness.md))

### 3. 故障的代價是拖累別人 · A failure costs what it holds up
- 60 台機器人原地修理時，機器人只有約 0.7% 的時間故障或維修，產量卻少了約 25%，因為故障車擋住道路。機器人會避開故障車和塞車時，仍少約 7%。With on-site repair, 60 robots are out of work about 0.7% of the time, yet output falls about 25%, because failed robots block the road; about 7% if robots avoid failures and queues. ([W12](docs/findings/W12-production-readiness.md), [W14](docs/findings/W14-detour.md))
- **人數相同時，先把故障車移開都比原地修理好：** 兩種場地、三種走法、三種台數，在測過的 36 種比較中全部成立。這部分來自假設：移開只要 1 分鐘、一定成功，之後不再影響交通。**With equal staff, moving a failed robot off the road first always beat repairing it on site**: all 36 comparisons over two floors, three routes and three fleet sizes. Part of this follows from the assumption that a move takes 1 minute, always works and no longer affects traffic. ([W14](docs/findings/W14-detour.md), [W19](docs/findings/W19-two-way.md))
- **先清路大約抵得上第二個人，或更好。** 1 人先移開，和 2 人原地修理相比：多數情況較好，在單行道且機器人會避塞車時分不出高下。只比過 1 人對 2 人。**Clearing the road first is worth about a second person, or more.** One person moving first does better than two on site in most cases; on the one-way floor with robots that avoid queues no difference was found. Only one against two was compared. ([W14](docs/findings/W14-detour.md), [W19](docs/findings/W19-two-way.md))
- **新模型裡也是：** 1 人拖走和 2 人原地修差不多，平均修 40 分鐘時多 1.7–2.9%。**So too in the second model**: one person towing matches two on site, and does 1.7 to 2.9% more when repairs take 40 minutes. ([W27](docs/findings/W27-loose-ends.md))
- **第二版模型更正了大小：** 人有禁區、拖車占路、機器人會讓路。修 5 分鐘以上，拖走仍較好，但修 10 分鐘時只多約 1.5%；修 2 分鐘以內差不多。**不派車去封閉的點更重要，多約 13%。** **A second model corrects the size**: people close the road round them, towing uses the road and robots yield. Towing is still better from 5 minutes of repair, but by only about 1.5% at 10 minutes, and about equal up to 2. **Not sending robots to closed stops matters more: about 13%.** ([W21](docs/findings/W21-move-or-repair.md))
- **1,000 台時，先拖走每天都划算：** 不更新、原地修時，擋路讓全廠少 4.7%，先拖走只少 1.0%；加人幾乎沒有幫助。**With 1,000 robots towing pays every day**: blocked roads cost 4.7% with repair on site and 1.0% with towing, while more staff hardly help. ([W26](docs/findings/W26-joined.md))
- **任務有交期時，派工更重要：** 每小時 3,200 件、修 10 分鐘時，照樣派車去封閉的點有 17.5% 的任務遲到，等開放再派並限制台數是 0.7%。很忙又修得久時，還是要拖走。**When every job is due, dispatch matters more**: 17.5% of jobs are late if robots are sent to closed stops, 0.7% if they wait and at most 4 go at once. Towing still matters when it is busy and repairs are long. ([W24](docs/findings/W24-deadlines.md))

### 4. 測試通過不等於安全 · Passing tests is not safety
- 「有問題才擋」的測試只跑 1,000 次，失敗率加倍的版本有 95% 會過關。A 1,000-test check that blocks only on evidence of harm passes 95% of versions that fail twice as often. ([W7](docs/findings/W07-release-testing.md))
- 測試環境的失敗率只有現場一半時，即使測 20,000 次，這種版本仍有 98% 過關。If the test site shows half the field's failure rate, 98% still pass after 20,000 tests. ([W8](docs/findings/W08-simulation-gap.md))
- 分批更新要「看結果、能停、能退」才有用。遇到失敗率 5 倍的版本，一次全部更新損失 687,625 次成功，分批但不檢查損失 584,345 次，會檢查並退版的只損失 6,230 次。A staged rollout helps only if it checks, stops and rolls back: for a version failing five times as often, updating everyone loses 687,625 successes, stages without checks 584,345, stages with checks 6,230. ([W5](docs/findings/W05-ota.md))
- **檢查時拿過時的失敗率比較，會把好版本退掉。** 帳面 0.10%、實際 0.14% 時，超過九成的好版本被誤停。**Checking against an outdated failure rate rolls back good versions**: over 90% of them when the nominal rate is 0.10% and the real one 0.14%. ([W17](docs/findings/W17-update-strategies.md))

### 5. 台數一多，先防塞車，再挑哪台車去 · In large fleets, prevent jams before choosing which robot goes
- 這裡說的「派工」是挑哪一台去做。「不派車去封閉的地點」則是防塞車的一部分，影響很大，見結論 3。"Dispatch" here means choosing which robot takes a job. Not sending robots to closed stops is part of preventing jams, and matters a great deal; see conclusion 3.
- 任務不斷時，沒有解開互卡的方法，30 台以上每一班都會鎖死。On a busy floor with no way to undo deadlocks, every shift with 30 or more robots locks up. ([W9](docs/findings/W09-multi-robot.md))
- 兩家廠牌共 40 台：只共享任務，完成約 37%；只共享交通資訊，全部完成。但 20 台以下，共享任務比較有用。Two vendors with 40 robots complete about 37% when sharing only jobs and everything when sharing only traffic. Up to 20 robots, sharing jobs helps more. ([W10](docs/findings/W10-interoperability.md))
- 機器人必須等前一格空了才能進時，兩種場地都有台數上限，之後越加越少。允許緊跟前車時，高峰會延後很多。Where a robot must wait until the next cell is empty, both floors have a largest useful fleet, after which output falls. If robots may follow each other the peak comes much later. ([W12](docs/findings/W12-production-readiness.md), [W19](docs/findings/W19-two-way.md))
- 換成兩種已發表的規劃方法，到每 100 格約 50 台都沒看到高峰；不可緊跟時，高峰在 8–15 台。With two published planners no peak appears up to about 50 robots per 100 cells; without following it lies at 8–15. ([W20](docs/findings/W20-planners.md))
- **死路會讓整場卡死：** 用 PIBT 時，公開地圖上只有 7 格死路，400 台的班次就有 95% 在 1,000 步內停擺；不把死路當目標就不會。**Dead ends can halt everyone**: with PIBT on a public map, 7 dead-end cells stop 95% of runs with 400 robots within 1,000 ticks; without goals there, none. ([W27](docs/findings/W27-loose-ends.md))

### 6. 看餘裕，不要只看單一問題 · Look at spare capacity, not single problems
- 12 人的 1,000 台工廠，13 種問題單獨發生都只少不到 4% 的產量，一起發生卻少約 19%。On a 1,000-robot site with 12 people, 13 problems cost under 4% each alone and about 19% together. ([W16](docs/findings/W16-scenarios.md))
- 老機器人單獨只少 0.7%，和其他問題一起時少 6.3%，因為大家搶同一組維修人員。這只發生在人力從夠用變成不夠時。Old robots cost 0.7% alone and 6.3% among the others, because all need the same repair crew. This happens only when that crew goes from enough to too few. ([W16](docs/findings/W16-scenarios.md))
- **換成較接近實測的故障，放大仍在，但小很多：** 13 種一起由 19% 降到 9.4%，夜班減員由 2.7% 變 3.9%。原本的放大多半來自「老機器人壞 3 倍」這個假設。**With failures closer to measured ones the effect remains but is much smaller**: all 13 cost 9.4% instead of 19%, thin nights 2.7% alone and 3.9% among the others. Most of it came from assuming that old robots fail 3 times as often. ([W22](docs/findings/W22-measured-faults.md))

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

- **「先清路勝過多一個人」**：機器人在單行道上會避塞車時，只是打平（W14）；換成雙向道（W19），或道路之間有貨架的單行道（[W28](docs/findings/W28-last-questions.md)），又較好 6.9–9.9%。打平只出現在每格都是路口的場地。**"Clearing first beats an extra person"** is only a tie on the one-way floor when robots avoid queues, and holds again, by 6.9 to 9.9%, on two-way roads and on one-way roads with storage between them. The tie is special to a floor where every cell is a crossing.
- **舊模型高估了先移開的好處**（W21）。它假設移開很快、一定成功，並照樣派車去故障點。**The older models overstated the gain from moving first**: moves were quick and certain, and robots were still sent to failed cells.
- **W16 的「老機器人是大問題」不成立了**（W22）：用較接近實測的 1.2 倍時，它只少不到 1%。**"Old robots are a major problem" (W16) no longer holds** at a more realistic 1.2 times.
- **「更新完和更新前比」不再是好方法**（W23）：W17 裡它最會抓延遲錯誤，但故障成群時，常把好版本退掉。**Comparing with the time before the update is no longer a good method**: in W17 it was the best at late bugs, but when failures cluster it often rolls back good versions.
- **獨立審核**找到 1 個重大、7 個主要、16 個次要問題，並已更正主要的部分：W16「問題會互相放大」要加上條件；W17 的判定從「是」改為「不確定」，並重跑實驗。**An independent review** found 1 critical, 7 major and 16 minor problems. W16's "problems grow together" got its condition, and W17 was rerun and its verdicts went from "yes" to "unclear". 細節見 [PROGRESS.md](PROGRESS.md)。

審核和實驗都由 AI 協助完成，不等於外部同儕審查。Both the experiments and the review were done with AI help; this is not outside peer review.

## 哪些是新的？· What is new?

- **大多不是新發現。** 塞車限制台數、故障車拖累車隊、趁充電更新、用對照組檢查，都有既有研究、產品或專利。**Mostly nothing.** Traffic limiting fleets, failed vehicles holding up others, updating at the charger and checking against a control group all exist in research, products or patents.
- **用救援車拖走故障 AGV 的模擬至少在 2001 年就有**（Ebben），故障、台數和鎖死策略也有人放在一起模擬（Müller 等人 2021）。**Towing failed AGVs was simulated by 2001** (Ebben), and failures, fleet size and deadlock strategy have been simulated together (Müller et al. 2021).
- **「先移開還是原地修」在道路和地鐵都比較過：** 道路研究早已量過占住車道和移到路肩的差別；地鐵研究的搜尋摘要指出，修理夠快時原地處理較划算（原文還沒讀到）。我們沒找到的，只是人力有限的機器人車隊中的同一個比較，不代表首創。**Roads and metros have compared moving first with repairing in place.** Road studies measured a blocked lane against the shoulder, and search extracts of a metro study say that quick repairs are better done in place (original not read). What we did not find is the same comparison for a robot fleet with limited staff; that is not a claim to be first.
- 主要論文已讀全文，其餘只看過摘要；專利只查了一部分。見 [docs/references](docs/references/README.md)。The main papers were read in full, the rest only as summaries; patents were searched only in part.

## 依問題找答案 · Find an answer

| 問題 Question | 報告 Report |
|---|---|
| 要幾位維運人員？自動復原值得嗎？ How many staff? Is recovery worth it? | [W1](docs/findings/W01-staffing.md)、[W22](docs/findings/W22-measured-faults.md) |
| 要幾座充電樁，怎麼排？ How many chargers, in what order? | [W2](docs/findings/W02-charging.md)、[W22](docs/findings/W22-measured-faults.md) |
| 產線卡在哪？ Where is the bottleneck? | [W3](docs/findings/W03-bottleneck.md) |
| 用自己的數字試算 Try my own numbers | [試算器 Calculator](docs/CALCULATOR.md) (W4) |
| 新版軟體怎麼上線？ How to roll out software? | [W5](docs/findings/W05-ota.md)、[W17](docs/findings/W17-update-strategies.md)、[W23](docs/findings/W23-update-tests.md)、[W25](docs/findings/W25-extra-staff.md)、[W29](docs/findings/W29-one-version.md) |
| 更新出錯怎麼救？ How to recover from a bad update? | [W6](docs/findings/W06-recovery.md)、[W25](docs/findings/W25-extra-staff.md)、[W26](docs/findings/W26-joined.md) |
| 要測幾次？ How many tests? | [W7](docs/findings/W07-release-testing.md) |
| 測試環境和現場不同怎麼辦？ What if tests differ from the field? | [W8](docs/findings/W08-simulation-gap.md) |
| 任務怎麼派、放幾台？ How to dispatch, how many robots? | [W9](docs/findings/W09-multi-robot.md) |
| 兩家廠牌要共享什麼？ What should two vendors share? | [W10](docs/findings/W10-interoperability.md) |
| 多久回報一次？ How often to report? | [W11](docs/findings/W11-observability.md) |
| 接下來該加什麼？ What to add next? | [W12](docs/findings/W12-production-readiness.md) |
| 故障車先修還是先移？ Repair a failed robot or move it first? | [W21](docs/findings/W21-move-or-repair.md)、[W24](docs/findings/W24-deadlines.md)，舊版 older: [W14](docs/findings/W14-detour.md)、[W19](docs/findings/W19-two-way.md) |
| 哪些問題合在一起會更糟？ Which problems get worse together? | [W16](docs/findings/W16-scenarios.md)、[W22](docs/findings/W22-measured-faults.md) |

## 限制與外部回饋 · Limitations and feedback

- **W15 到 W25 的 1,000 台模型沒有地圖，** 故障車不會擋路，所以低估了損失；W26 用量出來的曲線接上地圖，但每一區都是同一種場地。**The 1,000-robot model of W15 to W25 has no map**, so it understates losses; W26 joins the two through measured curves, with the same layout in every area.
- **故障資料仍很薄弱。** W22、W23 已用較接近實測的數字重測 W1、W2、W16、W17，但頻率只來自 2 台機器人，群的大小和維修時間仍是假設。**Failure data are still thin.** W22 and W23 repeat W1, W2, W16 and W17 with values closer to measured ones, but the rates come from 2 robots, and cluster size and repair times are still assumed.
- **路線規劃：** W9 到 W19 用簡單走法；W20、W21 用兩種已發表的方法，還沒和最新的方法比較。**Path planning**: W9 to W19 use simple rules, W20 and W21 two published planners; the newest methods were not compared.
- 全部限制依「可能太樂觀、太悲觀、方向不明」整理在 [LIMITATIONS.md](docs/LIMITATIONS.md)。All limitations are sorted there by likely direction.
- **外部回饋：尚無。** 截至 2026-12-25，沒有 issue、留言或已知的獨立重現。**External feedback: none.** No issues, comments or known independent reproductions as of 2026-12-25.
- 最想知道的事：在你的場地，移開一台故障車要多久？哪個假設明顯不對？Most wanted: how long does it take to move a failed robot at your site, and which assumption is clearly wrong?

## 自己重跑 · Reproduce

需要 Python 3.11 以上，不用安裝套件。Python 3.11 or later, no packages.

    python3 reproduce.py w3     # 只跑一週 one week
    python3 reproduce.py        # 全部，四核心約 80 分鐘 everything, about 80 minutes on four cores

程式在暫存資料夾重跑，再逐檔和 `results/` 比對，不會改動專案。It reruns in a temporary folder and compares every file with `results/`; the project is not changed.
