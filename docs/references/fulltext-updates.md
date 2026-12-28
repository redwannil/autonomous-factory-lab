# 軟體更新：讀完全文後，模型該怎麼改 · Software updates: what the full texts say about our model

引文都是原文，頁碼是所下載版本的 PDF 頁碼。「自行計算」是本文作者用簡化模型算的，不是論文數字，也不是實驗室的模擬。
Quotes are exact; pages are PDF pages of the version downloaded. "Own calculation" marks numbers worked out for this note with a simplified model: neither from a paper nor from the lab's simulation.

## 1. 重跑前必須改 · Must change before running again

依對結論的影響排序。Ranked by effect on conclusions.

| # | 選擇 Choice | 文獻怎麼做 What the literature does | 我們 Ours | 影響 Consequence | 具體改法 What to change exactly |
|---|---|---|---|---|---|
| 1 | 多次檢查的統計方法 Test under many looks | 用累積證據，隨時可看，總誤判率固定：ter Schure 等 2023，§3 命題 3.1；Lindon 與 Malek 2022，定理 2.2。Cumulative evidence, any number of looks, one total error rate | 每批各 1%；更新後每 2 小時 0.083%，而且每次清空計數。1% per batch; 0.083% per 2 hours afterwards, counts reset each time | **W17**：U8 太晚發現延遲錯誤（少 9.06%）、擋不住失敗率加倍的版本。總誤判率沒有上限（每天再加最多 1%）。**W5、W6** 每批重算，同樣丟掉證據。U8 finds the late bug late and misses versions failing twice as often; the total false-stop rate has no cap. W5 and W6 also discard evidence per batch | 改用 2.1 的演算法：整個更新和之後共用一個 1%，計數不清空。Use the algorithm in 2.1: one 1% for rollout and afterwards, never reset |
| 2 | 對照組大小 Size of the control group | 對照組和新版一樣大，最多到 50%：Uber 2019，表 II、p.3、p.7。50% 時變異最小：LinkedIn 2018，p.4。Equal groups, at most 50% new; variance is smallest at 50% | 10% 直接跳到 100%；U8 只留 30 台。From 10% straight to 100%; U8 keeps 30 | **W17**：30 比 970 的變異約是各半的 8.6 倍（自行計算：1/(0.03×0.97) ÷ 4）。30 against 970 has about 8.6 times the variance of equal groups | 加入 50% 階段：30 → 100 → 500 → 全部。長期保留 50 台（5%，仍符合第 2 條標準），並按年齡和機型分層抽。Add a 50% stage; hold back 50 (5%, still allowed by limit 2), drawn by age and type |
| 3 | 更新前的資料當標準 The time before the update as reference | 同時間比較勝過固定門檻：Meta 2026，p.2。歷史資料要另外計入不確定性：Silva 等 2019。Compare at the same time; historical data need their own uncertainty | U7 和更新前 2 小時比。U7 compares with the 2 hours before | **W17**：U7 在好版本誤停 92/300 班；無環境異常時 0 班。U7 stops a good version in 92 of 300 runs, 0 without hazards | 不要用 U7 的比較方式做結論；最多當成第二個警報，不自動退版。Drop U7's comparison as a basis for rollback; at most a second alarm for people |
| 4 | 通過檢查等於安全 Passing a check means safe | 「沒有顯著變差」不是證據：Spotify 2024，p.12；Uber 2019，p.6。要先算檢定力。"Not significantly worse" is no evidence; plan power first | 第一批 30×120＝3,600 件，預期 3.6 對 7.2 次失敗。First check: 3.6 against 7.2 expected failures | **W5–W7、W17**：第一批只能擋住很壞的版本。The first stage only catches very bad versions | 每次檢查都列出「失敗率 1.5、2、5 倍時擋下的機率」。第一批的說法改成「限制損失」。Report the chance to stop at 1.5, 2 and 5 times; call the first stage damage limiting |
| 5 | 壞版本的樣子 What bad versions look like | 效果大小用分布（Uber 模擬：平均 5%，標準差 2%，表 III 段落）；有的立刻壞，有的數小時後才壞：Meta 2026，p.2。A distribution of effects; some loud, some hours late | 固定三點：2 倍、機型 10%×20 倍、12 小時後 5 倍。Three fixed points | **W5–W7、W17**：排名可能只對這三點成立。The ranking may hold only at these points | 失敗率倍數 1.2–10、出現時間 0–48 小時、受影響比例 5–100% 各取幾個值，報告整條曲線。Vary ratio 1.2–10, onset 0–48 h, share affected 5–100% and report curves |
| 6 | 第 3 條標準用平均 Limit 3 as an average | 用機率：損失超過 C 的機率 ≤ 10%（Uber，風險式階段）；LinkedIn 用風險 ≤ τ。As a probability: chance of losing more than C at most 10% | 50 班平均 ≤2%。Mean of 50 runs at most 2% | **W17**：U8 的 1.98% ±1.09 混合了「擋下」和「沒擋下」兩種班次。U8's 1.98% ±1.09 mixes stopped and missed runs | 改成「至少 95% 的班次損失 ≤2%」，壞版本也跑 300 班。Require at most 2% lost in at least 95% of runs, with 300 bad runs |
| 7 | 新舊版互不影響 No spill-over | 共用資源會讓比較失真：Li 等 2026，p.1；Holtz 等 2020。Shared resources distort comparisons | 模型中每件工作的失敗機率和別的機器人無關。In our model each job's failure chance ignores other robots | **W17** 的排名在模型內不受威脅；對真實工廠是未測的假設。W17's ranking is safe inside the model; for a real plant it is untested | 加一組敏感度測試：排隊或塞車時，新舊版失敗率一起上升。Add a sensitivity run in which queues raise failures for both versions |
| 8 | W8 的配對修正 W8's paired correction | 只有模擬和實測相關時才省測試：SureSim 2025，p.10；Sim2Val 2025，p.8。Saves tests only if simulation and field correlate | 罕見、各自獨立的失敗，相關約為 0。Rare independent failures, correlation about 0 | **W8**：照計畫做不會有好處。The planned step would bring nothing | 先量相關係數；低於約 0.5 就不要做。Measure the correlation first; skip it when low |

> **2026-12-28：已在 [W23](../findings/W23-update-tests.md) 測試。** 第 2 項的「留 50 台」加上 1% 安裝失敗就達不到 95%，改留 30 台。2.1 的簡化計算太樂觀。Tested in W23. Holding back 50 misses the 95% once 1% of installs fail, so 30 were held; the simple calculation in 2.1 was too hopeful.

第 1、2 項會改變 W17 的數字，也可能改變 U6–U8 的排名。第 8 項的 0.5 是本文建議，不是論文門檻。
Items 1 and 2 change W17's numbers and may change the order of U6 to U8. The 0.5 in item 8 is this note's suggestion, not a published threshold.

**可以保留 · Fine as it is**

- `worse_than` 的公式：已知失敗總數時，新版的失敗數是二項分布。做一次檢查時是正確的。The formula in `worse_than` is right for one look.
- 同時間比較（U6、U8）、隨機分批（U5 起）、自動退版。Comparison at the same time, random batches, automatic rollback.
- 和同一種子的「不更新」班次比較。真實工廠做不到，但這正是論文想估的「整體效果」。Comparing with the same seed without an update: this is the total effect that papers try to estimate.
- W7 的 T3（循序檢定）：理論上最壞情況和固定檢定差不多，見 Novikov 等 2021。但要像他們一樣設上限。W7's T3 costs about as much as a fixed test at its worst point; keep an upper bound on its length.
- 事先定好的標準、精確信賴區間、固定種子。Limits fixed beforehand, exact intervals, fixed seeds.

## 2. 六個問題 · The six questions

### 2.1 用哪一種檢定？· Which test?

**建議：隨時有效的累積檢定（anytime-valid logrank／e-process）。** 它剛好處理我們的五個困難：只有失敗次數、工作量不等、一直看、對照組越來越小、失敗率隨時間變動。
**Recommended: the anytime-valid logrank test, kept as a running product.** It handles all five difficulties: counts only, unequal exposure, many looks, a shrinking control group, and a failure rate that changes with time.

**公式 · Formula** (ter Schure et al. 2023, eq. 2.5, 3.1, prop. 3.1). 第 i 次失敗發生時，p 是「當時新版機器人占全部可比較機器人的比例」。When failure i happens, p is the new version's share of comparable robots at work.

    新版失敗 failure on the new version:  E_r ← E_r × r / (1 + (r−1)p)
    舊版失敗 failure on the old version:  E_r ← E_r × 1 / (1 + (r−1)p)
    E = 各 r 的平均 average of E_r over r = 1.5, 2, 3, 5, 10       E ≥ 1/α → 停止並退版 stop and roll back

**保證 · Guarantee.** 新版不比舊版差時，「曾經」誤停的機率 ≤ α，不管看幾次、何時停。沒有失敗就不用更新 E。If the new version is no worse, the chance of ever stopping it is at most α, whatever the number of looks.

- 原文 Quotes: "unbalanced allocation presents no difficulties" (p.2)；"the maximum number of trials and the maximum sample size (number of events) per trial do not have to be fixed in advance" (p.11)。
- 同一時段有好幾次失敗時：每段用 r^(新版失敗) ÷ (1+(r−1)p)^(全部失敗)，p＝新版工作數占比。精確版是超幾何分布（§3.3）；這個簡式只會更保守（自行推導：二項分布的 r^X 期望值不小於超幾何分布）。Several failures in one interval: multiply by r^(new failures) ÷ (1+(r−1)p)^(all failures). The exact form is hypergeometric (§3.3); the short form is only more cautious (own derivation).
- 平均多個 r 也有效（§3.2；Shin 等 2023 對混合的說明）。Averaging over r keeps the guarantee.
- 計數版本的獨立來源 Second source for counts: Lindon & Malek 2022, thm 2.2 and 4.1。精確的二項版本 exact binomial version: Turner & Grünwald 2022, eq. 2。

**Python 演算法 · Algorithm in plain Python**

```python
RATIOS = (1.5, 2, 3, 5, 10)

class Watch:
    """One per rollout. Never reset. alpha is the chance of ever stopping a version that is no worse."""
    def __init__(self, alpha=.01, margin=1.):   # margin 1.1: tolerate 10% more failures
        self.limit, self.margin, self.age, self.runs = 1 / alpha, margin, 0, []

    def start(self):                             # call at the order, then every 2 hours
        self.age += 1                            # weights 1/2, 1/6, 1/12 ... add up to at most 1
        weight = 1 / (self.age * (self.age + 1))
        self.runs.append([weight / len(RATIOS)] * len(RATIOS))

    def look(self, new, old):                    # (jobs, failures) since the previous look
        jobs, failures = new[0] + old[0], new[1] + old[1]
        if failures and new[0] and old[0]:       # without a control group nothing is learned
            p = new[0] / jobs
            for run in self.runs:
                for i, r in enumerate(RATIOS):
                    r *= self.margin
                    run[i] *= ((r / self.margin) ** new[1]
                               * ((1 + (self.margin - 1) * p) / (1 + (r - 1) * p)) ** failures)
        return sum(map(sum, self.runs)) >= self.limit
```

- 每 2 小時多開一條新的 E，是為了延遲錯誤：舊的那條已經累積很多「沒問題」的證據。權重總和 ≤1，所以總誤判率仍 ≤ α。A fresh E every 2 hours is for late faults: the old one is weighed down by good evidence. Weights add up to at most 1, so the guarantee stays.
- 每分鐘或每小時呼叫 `look` 都可以。越常看越好：Silva 與 Kulldorff 2015 證明 "more frequent testing is always better"。Call `look` as often as data arrive.
- 失敗到退版之間，對照組只算「有連線、同機型」的舊版機器人；沒有對照組就學不到東西。Without connected old robots nothing can be learned.

**手算檢查 · Worked hand check** (p=½, α=1%, 只有一條 E one run with weight 1)

（以下 E＝5 個 r 的平均。）新版失敗的倍數 2r/(1+r)＝1.2、1.3333、1.5、1.6667、1.8182。連續 9 次都是新版：(5.16+13.32+38.44+99.23+217.1)/5＝74.7，還不到 100。第 10 次：(6.19+17.76+57.67+165.4+394.8)/5＝128.4，停止。
Factors for a new-version failure are 1.2, 1.3333, 1.5, 1.6667, 1.8182. After 9 in a row on the new version the average is 74.7, not yet 100; after 10 it is 128.4: stop. 對照 For comparison: 我們的單次 1% 規則在 7 次中 7 次就停（½⁷＝0.78%），因為它只保證看一次。Our one-look 1% rule stops at 7 of 7 because it is only valid for one look.

注意：上面的程式會把第一條 E 的權重設為 1/2，所以同樣情況要第 11 次才停（128.4÷2＝64）；測試程式時請用這一點核對。
Note: the program gives its first E weight 1/2, so in the same case it is at 64 after 10 and stops at the 11th. Use this to test the code.

**自行計算：新舊規則比較 · Own calculation: old rule against new**

簡化模型：1,000 台，每台每小時 48 件，舊版失敗率 0.1%，工作立即換手，沒有充電、維修或斷線；每小時看一次。每格 300–2,000 班，48 小時。這不是 W17 的模擬，只說明方向。
Simplified model: 1,000 robots, 48 jobs per robot and hour, 0.1% failures, no charging, crew or lost links, one look per hour, 300 to 2,000 runs of 48 hours. Not W17's simulation; it shows direction only.

| 版本 Version | 現在的規則，留 30 台 Rule now, 30 held | 新檢定，留 30 台 New test, 30 held | 新檢定＋50% 階段，留 50 台 New test, 50% stage, 50 held |
|---|---|---|---|
| 一樣好：誤停 No worse: false stops | 2.0% | 0.1% | 0.2% |
| 1.5 倍：擋下 1.5 times: stopped | 32% | 72% | 96% |
| 2 倍：擋下 Twice: stopped | 84% | 99.8% | 100% |
| 2 倍：多出的失敗 Twice: extra failures | 325 | 166 | 32 |
| 18 小時後才 2 倍：擋下 Twice, from hour 18: stopped | 0.3% | 92% | 99.7% |
| 18 小時後才 5 倍：擋下 5 times, from hour 18: stopped | 98% | 99.7% | 100% |

- 現在的規則在 2 倍時擋下 84%，和 W17 的 U8（80%）接近，所以簡化模型大致可信。Today's rule stops 84% here and 80% in W17, so the simple model is roughly right.
- **不只換檢定，也要有 50% 階段；** 兩者一起，2 倍版本多出的失敗從 325 降到 32。只加 50% 階段、不換檢定時是 38，但 18 小時後才 2 倍的錯誤只擋下 28%。**Both changes matter:** together extra failures fall from 325 to 32. The 50% stage alone gives 38, but then only 28% of late doublings are stopped.
- 新檢定連看 14 天，誤停 0–0.2%（各 500 班），遠低於 1%：保證是上限，代價是較保守。Watched for 14 days the new test still stops only 0 to 0.2% of good versions: the 1% is an upper bound.
- 機器人不一樣時（最老 20% 失敗率 3 倍），隨機分批誤停 0.5%，按年齡分層 0.35%，`margin=1.1` 時 0.05%（各 2,000 班）。With unequal robots false stops stay at or below 0.5%.


**和我們的規則比 · Our rules compared**

| 規則 Rule | 對嗎 Sound? | 問題 Problem |
|---|---|---|
| 每次檢查 1% · 1% per check | 看一次正確。Right for one look | 三次最多 3%；W17 看到 10/300。Up to 3% for three; W17 saw 10 of 300 |
| 每天分攤 · Split per day | 一天內是合理的 Bonferroni。Valid within a day | 每天再加最多 1%，永遠看下去就沒有上限。Another 1% each day, no cap |
| 只看最近兩小時 · Last two hours only | 不會錯，但很弱。Not wrong, but weak | 30 台對照時，至少要 233 次失敗、而且對照組 0 次，才可能停（0.97²³³＝0.00083）。With 30 held robots at least 233 failures and none on the old robots are needed before it can fire |

其他候選 · Other candidates: MaxSPRT/CMaxSPRT（疫苗監測，歷史基準；要查表或跑程式）、α-spending（要先定最長時間；ter Schure p.9 指出分組不等時不可靠）、Netflix 的事件間隔檢定（假設失敗率不隨時間變，原文 p.8 自己改推薦計數版本）。若更新一定在某天結束，group sequential 比隨時有效的方法省：Perini 等 2026，p.1 說後者 "becomes overly conservative"。

### 2.2 互相影響 · Interference

**會不會偏？** 真實工廠會。新版壞得多，維修隊就更忙，舊版也等更久。"cross-unit interference between the waiting customers" (Li et al. 2026, p.1) 就是這種情況。但要分兩件事。In a real plant, yes: a worse version keeps the crew busy and old robots wait longer too. Two things must be kept apart.

1. **每件工作的失敗率（我們拿來檢查的）。** 維修變慢只改變工作量，而工作量已算進 p。只要塞車不會讓機器人更常壞，就不偏。Failure rate per job, which our checks use: slower repair changes only the number of jobs, which p already counts. No bias unless congestion itself causes failures.
2. **產量損失。** 直接比新舊兩組會低估，因為舊版也受害。只有整廠對照看得到：我們的「同種子不更新」正好做到，真實工廠要靠模型或輪換。Output lost: comparing the groups understates it, since old robots suffer too. Our same-seed run without an update sees it; a real plant needs a model or a switchback.

**偏多少？** Airbnb：個別分組效果中 32.60% (±12.93%) 是干擾偏差（Holtz 等 2020，p.13）；第二次實驗 54.16% (±65.05%)，不顯著（p.17）。

**推薦的設計 · Designs**

- 分區（cluster）：偏差變小但變異大增。Holtz 用數千個群；我們只有 10 區，太少。Thousands of clusters there, 10 areas here: too few.
- 整廠輪換（switchback）：Bojinov 等 2025 建議時段數 T/m > 100（p.29）；Hu 與 Wager 2026 建議切換後丟掉一段資料。更新和退版各要數分鐘，也不適合「可能有害」的版本。Needs over 100 periods; unsuitable for a possibly harmful version.
- 用排隊模型分析個別分組的資料：Li 等 2026，§4–6。
- **最便宜的檢查：** 比較各階段的「新÷舊」比值。比值隨更新比例改變，就是有干擾：Han 等 2023，演算法 3，LinkedIn 在 25% 階段後使用。Cheapest check: see whether the new/old ratio changes from stage to stage.

**會改變 W17 嗎？** 模型內不會：每件工作的失敗機率和別的機器人無關，標準也是和同種子班次比。但 W17 不能宣稱在真實工廠沒有干擾。Not inside the model. But W17 cannot claim that a real plant has none.

### 2.3 第一批多大、多久？· How large and how long?

| 來源 Source | 階段 Stages | 怎麼決定 Decided by |
|---|---|---|
| Uber 2019, table II | 1、5、20、50、100%，各一天 one day each | 時間、檢定力或風險 time, power or risk |
| LinkedIn 2018 | 1、5、10、25、50%；50% 至少一週；可長期保留約 5% at least a week at 50%, optional 5% holdout | 風險 ≤ τ 就快速到 50% go to 50% as fast as risk allows |
| 我們 Ours | 3、10、100%，各 120 件 jobs each | 自選 chosen |

- 我們的 3% 和 10% 在業界範圍內；**少的是 50% 階段**，而且我們以小時計，他們以天計。Our 3% and 10% are normal; the 50% stage is missing, and we count hours where they count days.
- 要多少失敗才看得出？近似公式（ter Schure p.18，分組不等時的通用形式為自行推廣）：失敗數 ≈ (z_α+z_β)² ÷ (p(1−p)·ln²r)。r＝2、α＝1%、檢定力 80%、各半：約 84 次失敗，也就是在 0.1% 失敗率下約 56,000 件工作。500 對 500 時全廠約 1–2 小時；30 對 970 要約 720 次失敗、約 15 小時。About 84 failures with equal groups, roughly 56,000 jobs at 0.1%: one to two hours for the whole site at 500 against 500, about 15 hours (720 failures) at 30 against 970.
- 所以 120 件只夠限制損失，不夠證明安全。階段長度應由證據決定，不是固定件數。So 120 jobs limit damage but prove little; let evidence set the length.
- 多數公司其實靠直覺：Schermann 等 2018 摘要（只讀摘要 abstract only）。

### 2.4 版本多常壞、多壞、多晚？· How often, how bad, how late?

**沒有找到機器人車隊的公開數字。** 以下都來自網站、手機或雲端。No published figure for robot fleets was found; these come from web, phones and cloud.

| 問題 Question | 證據 Evidence | 我們 Ours |
|---|---|---|
| 多常 How often | LinkedIn 重播 484 個實驗，29% 在 50% 前被標記（包含「變好」的）。作業系統的修補有 14.8–24.4% 是錯的（Yin 等 2011，只讀摘要）。 | 沒有設機率。None assumed |
| 多壞 How bad | Uber 模擬用平均 5%、標準差 2%。Lindon 與 Malek 的案例：錯誤影響約 60% 的裝置。 | 2 倍合理但偏明顯；要加 1.2–1.5 倍。Twice is plausible but easy; add 1.2 to 1.5 |
| 只影響部分機型 Some hardware | 兩篇都說明錯誤常限於特定裝置；沒有比例數字。 | 10%×20 倍是假設。Assumption |
| 多晚 How late | Meta p.2："others are slow burns visible only after hours of cumulative traffic"。Android 壓力測試：72 次中多數在 6 小時內變慢，平均多 380 毫秒（Cotroneo 等 2020，p.22）；但測試是加速的。 | 「12 小時後 5 倍」同一量級，但真實老化是**逐漸**變差，不是突然跳升。Same order of magnitude, but real ageing is gradual, not a jump |

改法：加一種「失敗率每小時慢慢上升」的錯誤。Add a bug whose failure rate climbs slowly.

### 2.5 什麼叫「不中斷生產」？· "Without interrupting production"

- 更新論文只看下載或停機時間。Kröger 等 2026：汽車的一個模組，更新 10 毫秒，超過 35 毫秒就沒有可靠的計畫（p.13）。ScalOTA 2023：充電時更新，但沒有量產量。Update papers look at download or stop time only, never at factory output.
- 維護論文看的是產線產量和單位成本。Renna 2026：十台機器、九個緩衝區，利用緩衝區的高低決定何時保養；模擬 3,000 小時，誤差控制在 5%。Maintenance papers measure throughput and unit cost.
- 「保養機會窗」在 Gu 等 2017、Ni 等 2015（只有書目，未讀）。Known from the catalogue only.

**我們的三條合理嗎？** 沒有論文用同樣的三條，所以要說明是自選。第 1 條（每小時 ≤2%）在問題多的工廠量到的是雜訊，W17 自己也看到了；改成「任何連續 4 小時 ≤2%」，並扣掉兩個不同種子的「不更新」班次之間的差異。第 2 條 24 小時合理偏快（Uber 47–67 小時完成）。第 3 條改成機率，見第 1 節第 6 項。
No paper uses these three, so call them our choice. Limit 1 measures noise on the bad site: use any 4 hours in a row and subtract the difference between two runs without update. Limit 2 is on the fast side: Uber needed 47 to 67 hours. Limit 3 should be a probability.

### 2.6 沒有現場資料，怎樣讓人相信模擬？· Trust without field data

Sargent 2011, p.189–190：無法觀察的系統，"it is usually not possible to obtain a high degree of confidence in the model"。這時要徹底探索模型行為，並和其他可信的模型比。For a system that cannot be observed, explore the model thoroughly and compare with other valid models.

| 要做的事 To do | 來源 Source | 我們 Ours |
|---|---|---|
| 事先寫下需要的準確度 State needed accuracy first | Sargent, p.194 步驟 2 | 有標準，沒有「模型準確度」。Limits yes, model accuracy no |
| 逐項改參數看結論變不變 Vary parameters | Sargent §4；SIMPLER 2024 | 部分。Partly |
| 簡單情況和公式比 Compare simple cases with formulas | Sargent §4 | W1 等有，更新部分沒有。Yes for W1, not for updates |
| 請懂現場的人看流程 Ask people who know the site | Sargent "face validity" | 沒有。Missing |
| 用另一個模擬器或獨立重寫比 Second simulator | SIMPLER 2024 | dashboard 是同一模型，不算獨立。The dashboard is the same model |
| 只宣稱排名，不宣稱絕對值 Claim rankings, not absolute values | SIMPLER, p.3 | 應採用。Should adopt |
| 可重現 Repeatable | Afzal 等 2020, p.5 | 做得好。Good |

## 3. 每篇一張卡 · One card per paper

【全】全文 read in full　【部分】partly　【摘要】abstract only　【未讀】not read

**指定的論文 · Papers named in the brief**

1. 【全】Lindon, Sanden, Shirikian (Netflix), *Rapid Regression Detection in Software Deployments through Sequential Testing*, KDD 2022, arXiv 2205.14762。方法：對整個分布的循序信賴帶。數字：約 65 秒和 11 秒發現問題，固定檢定要 30 分鐘以上；100 次無差別測試一直看，固定檢定誤報 57–64 次，循序 0 次。對我們：一直看就要用循序檢定；它的計數法假設失敗率不變，請改用第 25 張。For us: use its principle, not its count method.
2. 【全】Zhao, Liu, Deb (Uber), *Safely and Quickly Deploying New Features with a Staged Rollout Framework…*, ICCIA 2018, pp. 59–70, arXiv 1905.10493 (2019)。方法：以時間、檢定力或風險推進階段。數字：1/5/20/50/100%；誤報 0.01–0.04；47–67 小時完成。對我們：對照組同大小、先到 50%。For us: equal control group, a 50% stage.
3. 【全】Johari, Pekelis, Walsh, *Always Valid Inference: Continuous Monitoring of A/B Tests*, arXiv 1512.04922 v3 (2019)；期刊版 Operations Research 作者另有 Koomen（依他文引用）。方法：混合似然比。"Type I error can easily increase fivefold" (p.3)。對我們：理論基礎；兩組二元資料用常態近似，不適合罕見失敗。For us: the theory; its binary version is a normal approximation.
4. 【全】Schultzberg, Ankargren, Frånberg (Spotify), *Risk-aware product decisions in A/B tests with multiple metrics*, arXiv 2402.11609 (2024)。方法：一條決策規則合併四種檢定。數字：10 個護欄各 80% 檢定力，合起來低於 11%。對我們：看多個指標時要修正檢定力。For us: with several metrics, correct the power.
5. 【全】Johari, Li, Liskovich, Weintraub, *Experimental Design in Two-Sided Platforms: An Analysis of Bias*, arXiv 2002.05670 (2021)。方法：市場模型。偏差可 "at times as large as the treatment effect itself" (p.2)。對我們：偏差多大取決於資源有多緊，也就是維修隊有多忙。For us: bias depends on how scarce the shared resource is.
6. 【全】Li, Zhao, Johari, Weintraub, *Interference, Bias, and Variance in Two-Sided Marketplace Experimentation*, arXiv 2104.12222 (2021)；WWW 2022。方法：偏差與變異的取捨。對有害的改變，"a smaller treatment allocation actually reduces bias" (p.21)。對我們：小的第一批偏差小、變異大。For us: small first stages have less bias, more variance.
7. 【全】Holtz, Lobel, Liskovich, Aral, *Reducing Interference Bias in Online Marketplace Pricing Experiments*, arXiv 2004.12489 (2020)。方法：Airbnb 分群對照個別分組。數字：32.60% (±12.93%)；2,982+2,982 群。對我們：10 區太少。For us: 10 areas are too few.
8. 【全】Novikov, Novikov, Farkhshatov, *A computational approach to the Kiefer-Weiss problem for sampling from a Bernoulli population*, arXiv 2110.04802 (2021)；Sequential Analysis 41(2), 2022。方法：最壞情況最省的循序檢定。數字：SPRT 的 99% 分位可達固定檢定的 3–5 倍；最佳檢定在最壞點省 1.3–1.5 倍。例子只到 5% 以上的失敗率。對我們：T3 要設上限。For us: bound T3's length.
9. 【全】Shoker, Alves, Esteves-Verissimo, *ScalOTA*, arXiv 2307.02032 (2023)。方法：車子在充電站互傳更新。數字：實測下載時間最多降到約五分之一（圖 2），網路是模擬的。對我們：支持「充電時更新」，沒有分批或失敗資料。For us: supports updating at the charger, nothing on batches or failures.
10. 【全】J. Kröger, P. Kröger, Fränzle, *Synthesizing Update Schedules with Game-Based Extension of Bounded Model Checking*, FROM 2026, EPTCS 452, 19–34, arXiv 2609.34878。方法：形式驗證找更新時刻。數字：更新 10 毫秒，上限 35 毫秒。對我們：只有一輛車的一個模組，不是車隊。For us: one module of one car, not a fleet.
11. 【全】Badithela et al., *Reliable and Scalable Robot Policy Evaluation with Imperfect Simulators* (SureSim), arXiv 2510.04354 (2025)。方法：成對的實測修正模擬。數字：相關 0.59–0.70 時省 20–25%；相關 −0.05 時沒有幫助。For us: item 8 in section 1.
12. 【全】Xuanlin Li, Hsu, Gu et al., *Evaluating Real-World Robot Manipulation Policies in Simulation* (SIMPLER), arXiv 2405.05941 (2024)。方法：約 1,500 次成對測試，比排名一致性。"a simulator will always be an imperfect proxy for the real world"。For us: validate rankings.
13. 【全】Snyder et al., *Is Your Imitation Learning Policy Better than Mine?* (STEP), arXiv 2503.10966 (2025)。方法：近最佳停止的成對二元檢定。數字：最多省 32%；上限 500 次。對我們：適合兩個版本各跑一樣多次的 W8，不適合工作量不等的車隊。For us: fits W8 with equal counts, not a fleet with unequal exposure.
14. 【全】Luo et al., *Sim2Val*, arXiv 2506.20553 (2025)。方法：控制變量。數字：相關 >0.9 時變異少最多 82.9%，0.07 時沒有。For us: gain grows with the square of the correlation.
15. 【全】Afzal, Katz, Le Goues, Timperley, *A Study on the Challenges of Using Robotics Simulators for Testing*, arXiv 2004.07368 (2020)。方法：問卷，82 份完成。數字：85% 用模擬測試。For us: repeatability is a real strength of ours.
16. 【全】Zhao, Salako, Strigini, Robu, Flynn, *Assessing safety-critical systems from operational testing*, Information and Software Technology 128:106393 (2020), arXiv 2008.09510。方法：保守貝氏。數字：事前信心 0.9 時 6,900 萬哩，傳統 2.75 億哩；信心 0.1 時 4.76 億哩。對我們：只有事前證據很強時才省。For us: saves testing only with strong prior evidence.
17. 【全】Dadgar, Phillips, Currey (HashiCorp), *Lifeguard: Local Health Awareness for More Accurate Failure Detection*, arXiv 1707.00788 (2018)。方法：反應慢的節點先懷疑自己。數字：誤報少 50 倍以上，預設設定下偵測時間中位數不變。對我們：斷線和故障要分開算；我們的 `heard` 已做到。For us: separate lost links from failures; `heard` does.

**自行找到或補充的 · Found or added**

18. 【全】Prakash KL, Korenkov, Thakore, Hegre (Meta), *Making Deployments Safe at Meta*, arXiv 2608.20513 (2026)。數字：一年內健康檢查的誤報率 12.1% → 2.7%。最小的階段因檢定力不足而略過檢查。For us: comparing at the same time beats fixed limits.
19. 【全】Xu, Duan, Huang (LinkedIn), *SQR: Balancing Speed, Quality and Risk in Online Experiments*, KDD 2018, arXiv 1801.08532。數字：每年 5,000 個以上實驗，平均 4 階段、每階段約 6 天。For us: go to 50% early; formula for risk per stage.
20. 【部分】Li, Johari, Kuang, Wager, *Experimenting Under Stochastic Congestion*, arXiv 2302.12093 v6 (2026)：正文 1–23 頁，證明未讀 proofs not read。方法：排隊模型中的輪換與個別分組。數字：用排隊模型的估計法，變異是「空閒時間」估計法的一半（定理 5）。For us: closest theory to a shared repair crew.
21. 【部分】Hu, Wager, *Switchback Experiments under Geometric Mixing*, arXiv 2209.00197 v5 (2026)：1–15 頁。方法：切換後丟掉一段資料。For us: only for whole-site policies such as charging rules.
22. 【部分】Bojinov, Simchi-Levi, Zhao, *Design and Analysis of Switchback Experiments*, arXiv 2009.00148 v4 (2025)：1–18、23–31 頁。數字：建議 T/p > 100。
23. 【部分】Cortez, Eichhorn, Yu, *Staggered Rollout Designs Enable Causal Inference Under Interference Without Network Knowledge*, arXiv 2205.14552 (2022)：1–12 頁。方法：用各階段的整體平均外推到 100%。For us: needs a stable baseline over time.
24. 【部分】Han, Li, Mao, Wu, *Detecting Interference in A/B Testing with Increasing Allocation*, arXiv 2211.03262；KDD 2023：附錄未讀。方法：排列檢定，看差異是否隨階段改變。LinkedIn 例子 p＝0.002、0.027。For us: cheap extra check per stage.
25. 【全】Lindon, Malek, *Anytime-Valid Inference for Multinomial Count Data*, NeurIPS 2022, arXiv 2011.03567。數字：10,000 次無差別模擬，一直看的 χ² 誤報 654 次，循序 37 次。For us: counts version when the split is constant.
26. 【全】ter Schure, Pérez-Ortiz, Ly, Grünwald, *The Anytime-Valid Logrank Test*, arXiv 2011.06931 v4 (2023)。數字：α＝5%、檢定力 80% 時，固定檢定分辨 0.5 倍要 52 次事件，0.7 倍 195 次，0.9 倍 2,228 次。限制：以「病人時間」計且陸續加入時，保證仍在研究（p.12）；我們用時鐘時間，沒有這個問題。**For us: the recommended test.**
27. 【全】Lindon, Kallus, *Anytime-Valid Continuous-Time Confidence Processes for Inhomogeneous Poisson Processes*, arXiv 2410.09282 (2024)。方法：單組對已知失敗率。For us: replacement for `looks_worse` in U2, U4, U5 and T1 if a nominal rate must be used.
28. 【全】Turner, Grünwald, *Exact Anytime-valid Confidence Intervals for Contingency Tables and Beyond*, arXiv 2203.09785 (2022)。方法：每塊兩組件數可依過去資料改變，但要在該塊開始前固定。For us: also gives an interval for the failure ratio.
29. 【部分】Shin, Ramdas, Rinaldo, *E-detectors*, arXiv 2203.03532 v4 (2023)：1–7 頁。方法：把許多不同時間開始的 E 加總，偵測「何時開始變壞」；保證平均多久才誤報一次。For us: alternative for late faults when watching never ends.
30. 【全】Perini et al. (Meta), *Let Them Peek: Group Sequential Designs for A/B Testing*, arXiv 2610.27899 (2026)。數字：約 2,000 個實驗，平均時間少 43.1%。For us: better if a rollout has a fixed last day.
31. 【全】Silva, Kulldorff, *Continuous versus group sequential analysis…*, Biometrics 71(3), 2015, PMC4888780。證明：任何分批檢定都有不輸它的連續檢定。For us: check at every failure.
32. 【全】Kulldorff, Silva, *Continuous Post-Market Sequential Safety Surveillance with Minimum Events to Signal*, Revstat 15(3), 2017, PMC8363220。數字：建議至少 3–6 次事件才發警報。For us: a minimum of 4 failures is a sensible extra rule; it never raises the false-stop rate.
33. 【全】Silva, Li, Kulldorff, *Exact conditional maximized sequential probability ratio test adjusted for covariates*, Sequential Analysis 38(1), 2019, PMC7061912；Silva, Lopes, Dias, Yih, *Alpha spending for historical versus surveillance Poisson data with CMaxSPRT*, Statistics in Medicine 38(12), 2019, PMC6955154。方法：歷史資料當基準的正確檢定。For us: the right test if U7 is kept; it still assumes conditions did not change.
34. 【全】Cotroneo, Iannillo, Natella, Pietrantuono, *A Comprehensive Study on Software Aging across Android Versions and Vendors*, arXiv 2005.11523 (2020)。數字：72 次、每次 6 小時；啟動時間平均多 380 毫秒，最壞 2.5 秒（Android 6）。For us: model gradual ageing.
35. 【全】Pritchard, Nagaraju, Fiondella, *Automating Staged Rollout with Reinforcement Learning*, ICSE-NIER 2022, arXiv 2204.02189。數字：只用一組 136 個缺陷的舊資料；學到的策略比簡單列舉差約 2.7 倍。For us: no reason to use learning here yet.
36. 【全】Liu, Mattos, Bosch, Olsson, Lantz, *Size matters? Or not: A/B testing with limited sample in automotive embedded software*, SEAA 2021, arXiv 2107.02461。方法：28 輛車，先配對再分兩組。數字：標準差比前後比較少約 37%。For us: draw batches balanced by age and type instead of purely at random.
37. 【全】Sargent, *Verification and Validation of Simulation Models*, Winter Simulation Conference 2011, 183–198。See 2.6.
38. 【全】Renna, *Reducing Costs While Maintaining Throughput*, Applied Sciences 16(10), 4607 (2026)。See 2.5.

**只有摘要或未讀 · Abstract only or not read**

39. 【摘要】**Chang Wang, *Repair Fast or Learn First? Safety Updates and Recovery Capacity in Autonomous Fleets*, SSRN 7602716 (2026 年 10 月)，未見同儕審查資訊 no peer review found.** 最接近我們的工作：有限期間內，車隊決定更新比例和備用車數；修補可能帶來共同的新錯誤；運行產生資訊，警報確認後停止並退版；背景取自 12 次自駕召回文件。和 W17 比：它最佳化「速度、學習、備援」，我們比較固定策略並模擬維修隊、充電和斷線；它把警報當成已確認，我們的重點正是檢查會不會看錯。**W17 不能再說「沒有人把分批更新和維修能力一起研究」。** The closest work to ours; its results were not readable. W17 must not claim that nobody studied staged updates together with recovery capacity.
40. 【摘要】Crameri et al., *Staged Deployment in Mirage*, SOSP 2007：按機器設定分群、逐群更新。For us: order batches by hardware type to catch the hardware bug earlier.
41. 【摘要】Schermann, Cito, Leitner, Zdun, Gall, *We're Doing It Live*, IST 99, 2018：31 次訪談、187 份問卷；許多組織靠直覺。
42. 【摘要】Schermann et al., *Bifrost*, Middleware 2016；Tarvo et al., *CanaryAdvisor*, ISSTA 2015；Mattos et al., *Automotive A/B testing*, SEAA 2020 和 *HURRIER*, J. Software: Evolution and Process 2021；Kohavi et al., KDD 2013；Johari et al., *Peeking at A/B Tests*, KDD 2017；Li & Kulldorff, Statistics in Medicine 2009；Kulldorff et al., *MaxSPRT*, Sequential Analysis 2011。
43. 【摘要】Yin et al., *How do fixes become bugs?*, ESEC/FSE 2011；Zhang et al., *…Software Upgrade Failures in Distributed Systems*, SOSP 2021（123 件升級失敗）；Kerzazi & Adams, *Botched Releases*, SANER 2016（345 次發布）。
44. 【未讀】Gu, Jin, Guo, Ni, J. Manufacturing Systems 2017；Ni, Gu, Jin, CIRP Annals 2015（保養機會窗 maintenance windows）。
45. 【未讀】Li et al. (Microsoft), *Gandalf: An Intelligent, End-To-End Analytics Service for Safe Deployment in Large-Scale Cloud Infrastructure*, NSDI 2020：全文下載被擋 full text not reachable。搜尋摘要說超過 20% 的發布持續 1,000 分鐘以上。它可能有「多常壞」的實測數字，值得取得。It may hold measured rates of bad rollouts; worth obtaining.

## 4. 更正 · Corrections

| 檔案 File | 現在的寫法 Wording now | 更正 Correct wording |
|---|---|---|
| W09-W17.md l.58 (Lifeguard) | 「它處理的是電腦太忙，不是斷線」"its cause is busy computers, not lost links" | **錯。** 論文 p.1 的原因包含 "CPU contention, network delay or loss"。偵測更快只在另一組設定（偵測時間 −45%）；預設設定中位數不變。Wrong: network delay and loss are named too |
| W09-W17.md l.128 (ScalOTA) | 「下載時間和流量最多可降約 10 倍」"by up to about ten times" | 摘要這樣寫，但自己的量測是降到約五分之一，網路為模擬；流量節省只是計算。Its measurement shows about one fifth on an emulated network; data savings are only calculated |
| gaps-updates.md l.24 (2609.34878) | 「最近的理論對手」"Closest theory work" | 單一汽車模組的 10 毫秒更新，不是車隊、沒有失敗或退版。較近的是 Wang 2026（SSRN 7602716）。One module of one car; Wang 2026 is closer |
| gaps-updates.md l.90 (always valid) | 「可取代 U4–U8 的每批 1% 門檻」"Could replace…" | 原則可以，但其兩組二元檢定是常態近似，且分組比例要事先固定。請改用 ter Schure 等 2023。The principle, yes; the test itself assumes a fixed split and normality |
| W01-W08.md l.87；W09-W17.md l.148 (Netflix) | 建議採用其計數檢定 advises its count test | 該法假設事件間隔穩定；原文 p.8 推薦多項式計數檢定（Lindon 與 Malek）。It assumes stable gaps; the paper itself points to the multinomial test |
| W01-W08.md l.137 (Spotify) | 「就是我們的 T2」"This is our T2" | 只是四個條件之一，而且和同時間對照組比。主要結果是檢定力修正。One of four conditions, against a concurrent control |
| gaps-updates.md l.88 (2008.09510) | 「可減少所需測試」"can cut testing" | 只有事前信心高且沒有失敗時；否則要更多（信心 0.1：4.76 億哩對 2.75 億哩）。Only with strong prior belief and no failures |
| W01-W08.md l.88；W09-W17.md l.149 (Uber) | 由樣本數決定階段 sample size sets the stage | 只是三種方法之一。還要寫：對照組同大小、最多 50%。作者 Zhao, Liu, Deb；ICCIA 2018，arXiv 2019。One of three methods; equal control, cap 50% |
| W01-W08.md l.157 (SIMPLER) | 「1,500 多次」"Over 1,500" | 約 1,500 次。About 1,500 |
| gaps-updates.md l.97 (interference) | 偏差為三分之一到同樣大 "a third to the full size" | 出自 2104.12222 p.4，是整理他人研究。作者 Li, Zhao, Johari, Weintraub。From 2104.12222, summarising other studies |
| gaps-updates.md l.98 (Holtz) | 正確 correct | 補數字：32.60% (±12.93%)；第二次實驗不顯著。Add numbers |
| W01-W08.md l.135、136、155、156 | 標題或作者不完整 titles or authors incomplete | 見卡 11–14。節省幅度取決於相關係數。See cards 11 to 14; gains depend on correlation |
| README.md 和各檔開頭 headers | 全部只看過搜尋摘要 only search summaries | 對第 3 節標【全】【部分】的論文已不成立。No longer true for papers marked read |
