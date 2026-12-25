# 1,000 台機器人的完整模型 · One model for a site of 1,000 robots

研究問題：1,000 台機器人，如何在不中斷生產的情況下完成全廠軟體更新？這一週先把模型做對，**還沒有回答問題**；情境影響在 W16，更新策略比較在 W17。所有輸入皆為假設。

The question: how can 1,000 robots all get new software without interrupting production? This week only builds and checks the model. **It does not answer the question yet**: scenarios come in W16, update strategies in W17. Every input is an assumption.

## 1. 七個情境 · Seven scenarios (E58)

每個都能單獨開關。Each can be switched on alone.

| 情境 Scenario | 預設 Default | 模型 Model |
|---|---|---|
| 故障與維修 Failures and repair | 0.1%，12 人 people | W1：每次修 10 分鐘，排隊等人 · 10-minute repairs, one queue |
| 電池老化 Battery aging | 容量 capacity 70–100% | W2 的充電，240 座樁，容量每台不同 · W2's charging, 240 chargers, capacity differs by robot |
| 感測器異常 Bad sensors | 2% 的機器人 of robots | 一半每分鐘有 5% 機率誤停 1 分鐘，一半失敗率 5 倍 · half stop falsely for a minute with 5% chance, half fail 5 times as often |
| 任務衝突 Job conflicts | 0.5% 的任務 of jobs | 同時派給兩台，後到的浪費 2 分鐘 · given to two robots; the second loses 2 minutes |
| 網路中斷 Lost connection | 單台 5% 的時間；每天約一區 5% of time per robot; about one area a day | 每次 60 分鐘，手上的任務夠做 15 分鐘，之後停工 · 60 minutes; work in hand lasts 15, then the robot stops |
| 更新失敗 Failed updates | 安裝、退版各 1% install and rollback 1% | W6 的單系統或雙系統 · W6's single or dual system |
| 更新策略 Update strategy | U1–U5 | 見下表 · see below |

| 策略 Strategy | 做法 | What it does |
|---|---|---|
| U1 | 一次全部 | everyone at once |
| U2 | 30 台、100 台、全部，定時檢查，異常就退版 | 30, 100, then all, with timed checks and rollback |
| U3 | 下次充電時更新，不檢查 | each robot at its next charge, no checks |
| U4 | 同 U3，但分批檢查和退版，先充電的先更新 | as U3 in checked batches, whoever charges first |
| U5 | 同 U4，但每批的機器人事先隨機決定 | as U4, but each batch is chosen at random beforehand |

U4、U5 等新版做滿和 U2 相同的任務數才檢查。U4 and U5 check once the new version has done as many jobs as U2 would watch.

## 2. 和前幾週一致 · Same as earlier weeks (E59)

情境全關時，和舊模型**逐項完全相同**，不只是接近。With the scenarios off, results are **identical** to the earlier models, not merely close.

| 設定 Setting | 對照 Compared with | 結果 Result |
|---|---|---|
| 不更新 No update | W1 | 5 個種子相同 identical, 5 seeds |
| U1、U2 | W5 的 A、C | 3 種版本 × 3 個種子相同 identical, 3 versions × 3 seeds |
| U2，安裝與退版各 5% 失敗 U2 with 5% failed installs and rollbacks | W6 的 R1、R2 | 2 種版本 × 3 個種子相同 identical, 2 versions × 3 seeds |

## 3. 每個情境都符合公式 · Each scenario matches a formula (E60)

一次只開一個，48 小時、30 班。± 是平均值的 95% 誤差。One at a time, 48 hours, 30 runs. ± is the 95% margin of the mean.

| 情境與量測 Scenario and measure | 公式 Formula | 模擬 Simulated |
|---|---|---|
| 充電 Charging：充電時間 time on a charger | 20.813% | 20.785% ±0.019 |
| 電池老化 Aging：充電時間 time on a charger | 20.967% | 20.939% ±0.017 |
| 感測器誤停 False stops：停機時間 time stopped | 0.050% | 0.050% ±0.000 |
| 感測器漏看 Blind sensors：每次任務失敗率 failures per attempt | 0.104% | 0.104% ±0.001 |
| 任務衝突 Conflicts：浪費時間 time wasted | 0.995% | 0.993% ±0.003 |
| 單台斷線 Lost links：停工時間 time without work | 3.750% | 3.758% ±0.027 |
| 整區斷線 Lost areas：停工時間 time without work | 0.312% | 0.286% ±0.103 |
| 安裝失敗 Failed installs：占安裝 share of installs | 1.000% | 0.987% ±0.115 |

- 充電的兩列比公式略低，因為模型以整分鐘計算。The two charging rows are slightly low because the model counts whole minutes.
- **電池老化幾乎不影響充電占用的時間。** 容量小，充電次數變多，但每次也比較短，只多了靠站時間。W16 會看它是否造成其他影響。**Aging hardly changes time spent charging**: smaller batteries charge more often but for less long, adding only docking time. W16 looks for other effects.

## 相關研究 · Related work

業界和學界的做法，以及和這裡的差別：[參考文獻 references](../references/W09-W17.md)。What others do and how this differs.

## 限制 · Limitations

- **沒有地圖。** 沒有塞車，故障車也不會擋路，所以故障的代價可能被低估，見 [W12](W12-production-readiness.md)。**No map**: no traffic and no blocked roads, so failures may cost more than shown, see W12.
- 老化只減少容量。真實電池也可能充得較慢，老機器人也可能較常故障。Aging only cuts capacity; old batteries may also charge slower, and old robots fail more often.
- 感測器、任務衝突和斷線的數字都是自選的，沒有資料支持。The sensor, conflict and connection figures are chosen, with no data behind them.
- 充電樁故障、夜班減員等情境在 [W16](W16-scenarios.md) 才加入。Charger faults, thin nights and others were added in W16.
- 上表有些核對的檢驗力有限：整區斷線的誤差約為數值的三分之一，只能排除很大的錯誤。Some checks are weak: the margin for lost areas is a third of its value, so only large errors would show.

## 重現 · Reproduce

    python3 -m experiments.w15_site

四核心約 15 秒。About 15 seconds on four cores.

[w15_checks.csv](../../results/w15_checks.csv) · [EXPERIMENTS.md](../EXPERIMENTS.md)
