# 測試環境和現場不一樣，怎麼辦？· What if the test site is not the field?

W7 假設測試環境和現場完全相同。這裡放寬這個假設，並彙整 W5–W8 的測試矩陣。每種情境模擬 10,000 次流程，表中為公式精確值。所有輸入皆為假設。

W7 assumed the test site matches the field. This drops that assumption and closes W5–W8 with a test matrix. 10,000 simulated flows per scenario; tables show exact values. Every input is an assumption.

- **整體偏差 Bias**：測試環境讓所有版本的失敗率等比例改變 · the site multiplies every version's failure rate
- **測不到 Missed**：新版多出來的問題，有一部分不會在測試中出現 · part of the new version's extra failures never shows in testing

## 1. 差距會讓測試給出錯誤答案 · Gaps make tests wrong (E31)

![稍差 Worse version](../../results/w8_worse.svg)

![相同 Equal version](../../results/w8_same.svg)

放行機率。模擬測 20,000 次；並排為新舊版各 60,000 次；實機 10,000 次。

Chance of release. Sim: 20,000 tests. Side by side: 60,000 each. Real robots: 10,000.

| 差距 Gap | 稍差 Worse：模擬 sim | 並排 side | 模擬＋實機 sim + real | 相同 Same：模擬 sim | 並排 side | 模擬＋實機 sim + real |
|---|---|---|---|---|---|---|
| 無差距 None | 4.3% | 4.3% | 1.6% | 97.8% | 97.5% | 97.1% |
| 偏差 Bias ×0.5 | 97.8% | 4.0% | 37.3% | 100.0% | 80.5% | 99.3% |
| 偏差 Bias ×0.75 | 47.6% | 4.2% | 18.1% | 100.0% | 92.8% | 99.2% |
| 偏差 Bias ×1.5 | 0.0% | 4.4% | 0.0% | 47.6% | 99.8% | 47.2% |
| 偏差 Bias ×2 | 0.0% | 4.4% | 0.0% | 4.3% | 100.0% | 4.3% |
| 漏掉 Missed 50% | 47.6% | 49.4% | 18.1% | 97.8% | 97.5% | 97.1% |
| 漏掉 Missed 90% | 94.0% | 93.8% | 35.8% | 97.8% | 97.5% | 97.1% |
| 漏掉 Missed 100% | 97.8% | 97.5% | 37.3% | 97.8% | 97.5% | 97.1% |

- **測試環境太寬鬆，壞版本會過關。** 失敗率只有現場一半時，稍差的版本有 98% 被放行。**A lenient site lets bad versions through.** At half the field rate, 98% of worse versions pass.
- **測試環境太嚴格，好版本過不了。** 失敗率是現場兩倍時，相同的版本只有 4% 被放行。**A harsh site blocks good ones.** At twice the field rate, only 4% of equal versions pass.
- 單純增加模擬次數沒有幫助，只會更確定地得到錯誤答案。More simulated tests do not help; they only make the wrong answer more certain.

## 2. 三種補救 · Three remedies (E32)

- **並排測能抵銷整體偏差。** 不論偏差多大，放行稍差版本的機率都維持在約 4%。但它對測不到的問題完全無效，而且這裡用了 120,000 次測試，是模擬方案的 6 倍；各測 20,000 次時，相同版本只有 64% 能通過。**Side by side cancels bias**: releases of the worse version stay near 4%. It does nothing for missed failures, and it uses 120,000 tests here, six times the simulated plan. With 20,000 each, only 64% of equal versions pass.
- **實機測試兩種差距都能看到**，但次數少時只抓得到大問題。**Real robots see both gaps**, but short tests catch only large problems.
- **加上實機測試，救不回被太嚴格的環境擋下的好版本**，因為兩關都要通過。**Adding real tests cannot rescue good versions blocked by a harsh site**, since both checks must pass.

最壞的情況：新問題在測試中完全測不到。損失為之後以 W5 分批更新的平均值。

The worst case: every new failure is missed in testing. Loss is the mean in W5's gated rollout afterwards.

![測不到的問題 Missed failures](../../results/w8_missed.svg)

| 方案 Plan | 放行很差 Releases bad | 難判斷 Borderline | 稍差 Worse | 很差 Bad |
|---|---|---|---|---|
| 不測試 None | 100.0% | −28,287 | −13,334 | −3,761 |
| 模擬 Sim, 20,000 | 97.8% | −27,670 | −13,043 | −3,679 |
| 並排 Side by side, 60,000 ×2 | 97.5% | −27,583 | −13,002 | −3,667 |
| 模擬＋實機 Sim + real, 1,000 | 43.0% | −27,161 | −12,359 | −1,619 |
| 模擬＋實機 Sim + real, 3,000 | 3.6% | −26,561 | −11,054 | −137 |
| 模擬＋實機 Sim + real, 10,000 | 0.0% | −22,681 | −4,974 | 0 |

實機 3,000 次就能擋下 96% 的很差版本，但稍差的仍有 83% 會通過，要靠分批更新接手。

3,000 real tests block 96% of bad versions, but 83% of worse ones still pass and are left to the gated rollout.

## 3. 測試矩陣 · Test matrix (E33)

W5–W8 的總結：哪道防線能擋住哪種風險。What each defence does against each risk, from W5–W8.

| 風險 Risk | 模擬 Sim 20,000 | 並排 Side by side 60,000 ×2 | 實機 Real 3,000 | 分批更新 Gated rollout | 雙系統 Dual system |
|---|---|---|---|---|---|
| 很差的版本 Bad, 0.5% | 強 strong 100% | 強 strong 100% | 強 strong 96% | 強 strong 100% | 弱 weak 4% |
| 稍差的版本 Worse, 0.2% | 強 strong 96% | 強 strong 96% | 弱 weak 15% | 強 strong 96% | 弱 weak 7% |
| 難判斷的版本 Borderline, 0.15% | 部分 partial 52% | 部分 partial 51% | 弱 weak 4% | 強 strong 84% | 未測 untested |
| 稍差＋環境偏差 ×0.5 Worse, biased site | 弱 weak 2% | 強 strong 96% | 弱 weak 15% | 強 strong 96% | 未測 untested |
| 稍差＋完全測不到 Worse, all missed | 弱 weak 2% | 弱 weak 2% | 弱 weak 15% | 強 strong 96% | 未測 untested |
| 安裝失敗 Failed install, 5% | 未測 untested | 未測 untested | 未測 untested | 未測 untested | 強 strong 89% |
| 退版失敗 Failed rollback, 5% | 未測 untested | 未測 untested | 未測 untested | 未測 untested | 弱 weak −1% |
| 斷線 Lost links, 20% | 未測 untested | 未測 untested | 未測 untested | 未測 untested | 弱 weak 5% |

**數字有兩種意思，不能跨欄直接比較。** 前三欄是**擋下的機率**。後兩欄是**減少的損失**：分批更新和一次全部更新相比；雙系統和單一系統相比，後三列只看該錯誤多造成的損失。強 ≥ 80%，部分 20–80%，弱 < 20%；這是自訂的界線。

**The numbers have two meanings; do not compare across them.** The first three columns are the **chance of blocking**. The last two are **loss avoided**: gated against updating everyone at once, and dual against single system, where the last three rows count only the loss the fault adds. Strong is 80% or more, partial 20–80%, weak below 20%; these cut-offs are our own.

- **沒有一道防線能擋住所有風險。** No single defence covers every risk.
- **在這裡測過的防線中，分批更新是唯一不受測試差距影響、對三種問題版本都有效的，前提是錯誤會在觀察時間內以失敗次數增加的形式出現（[W17](W17-update-strategies.md) 的延遲錯誤就會漏掉）。** 但 W6 顯示，斷線和退版失敗會削弱它。**Among the defences tested here, gated rollout is the only one that works on all three problem versions whatever the test gap, as long as the fault shows as more failures within the watching time (W17's late bug gets through)**, though W6 shows lost links and failed rollbacks weaken it.
- **退版失敗和斷線沒有有效的防線。** 雙系統幾乎沒有幫助。W6 的自動退版（R3）對斷線可能有用，但證據還不夠。**Failed rollbacks and lost links have no strong defence here.** Dual systems barely help; W6's self-reverting design (R3) may help with lost links, but the evidence was not conclusive.
- 「未測」表示沒有模擬過，不代表無效。Untested means not simulated, not ineffective.

- 「強」和「部分」的界線是 80%，安裝失敗的 89% 只來自 100 班，實際可能低於界線。The line between strong and partial is 80%; the 89% for failed installs comes from 100 shifts and may really be below it.

## 相關研究 · Related work

業界和學界的做法，以及和這裡的差別：[參考文獻 references](../references/W01-W08.md)。What others do and how this differs.

## 限制 · Limitations

- 差距大小是自選的，沒有真實資料。這裡回答「如果差這麼多會怎樣」，不是「實際差多少」。Gap sizes are chosen, not measured: this shows what a gap would do, not how large real gaps are.
- 兩種差距分開測試，沒有同時發生。The two gaps are studied separately, never together.
- 實機測試假設和現場完全相同，實際上可能也有差距。Real-robot tests are assumed to match the field; they may not.
- 模擬測試的界線用現場失敗率，沒有先校正測試環境。The simulated test uses the field limit without calibrating the site first.
- 損失只算一班，也沒有計入測試成本或實機測試造成的失敗。Losses cover one shift and exclude testing cost and failures caused by real tests.
- 分批更新與雙系統的數字來自 100 班，有抽樣誤差。Gated and dual figures come from 100 shifts and carry sampling error.
- 不可用於實際放行決策。Do not use for real release decisions.

## 重現 · Reproduce

    python3 -m experiments.w08_gap

會讀取 W6、W7 已發布的結果。Reads the published W6 and W7 results.

[w8_release.csv](../../results/w8_release.csv) · [w8_combined.csv](../../results/w8_combined.csv) · [w8_matrix.csv](../../results/w8_matrix.csv) · [EXPERIMENTS.md](../EXPERIMENTS.md)
