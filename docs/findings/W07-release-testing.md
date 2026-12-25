# 上線前要測多少次才夠？· How many tests before release?

舊版失敗率 0.1%，不能接受的界線是 0.2%。每種新版模擬 10,000 次測試流程，並與公式精確值比對。所有輸入皆為假設。

The old version fails 0.1% of attempts; 0.2% must not be released. 10,000 simulated test flows per version, checked against exact formulas. Every input is an assumption.

- **T1** 有問題才擋 · block only on evidence of harm
- **T2** 證明沒問題才放 · release only when 0.2% is ruled out
- **T3** 邊測邊判斷 · keep testing until the evidence is clear

## 1. 固定次數的測試 · Fixed test lengths (E27)

![放行稍差 Releasing worse](../../results/w7_worse.svg)

![放行相同 Releasing equal](../../results/w7_same.svg)

放行機率，精確值。Chance of release, exact.

| 測試次數 Tests | T1 相同 Same | T1 稍差 Worse | T1 很差 Bad | T2 相同 Same | T2 稍差 Worse | T2 很差 Bad |
|---|---|---|---|---|---|---|
| 1,000 | 99.6% | 94.8% | 44.0% | 0.0% | 0.0% | 0.0% |
| 3,000 | 99.6% | 84.7% | 3.7% | 19.9% | 1.7% | 0.0% |
| 6,000 | 99.1% | 57.6% | 0.0% | 60.6% | 4.6% | 0.0% |
| 10,000 | 99.3% | 38.1% | 0.0% | 79.2% | 3.9% | 0.0% |
| 20,000 | 99.2% | 8.5% | 0.0% | 97.8% | 4.3% | 0.0% |
| 30,000 | 99.0% | 1.3% | 0.0% | 99.8% | 4.9% | 0.0% |
| 60,000 | 99.2% | 0.0% | 0.0% | 100.0% | 4.3% | 0.0% |
| 100,000 | 99.1% | 0.0% | 0.0% | 100.0% | 4.6% | 0.0% |

**「測試通過」不等於「沒問題」。** 用 T1 只測 1,000 次，稍差的版本有 95% 會通過，連很差的版本也有 44% 會通過。

**A passed test is not proof of safety.** With 1,000 tests, T1 passes the worse version 95% of the time and even the bad one 44%.

T2 把風險換到另一邊：測太少時擋下好的版本，而不是放行壞的。兩種規則都要約 20,000–30,000 次，才能同時做到「放行相同、擋下稍差」。

T2 moves the risk: short tests block good versions rather than release bad ones. Both rules need roughly 20,000–30,000 tests to release an equal version and block the worse one reliably.

## 2. 邊測邊判斷 · Testing until sure

| 新版 Version | 放行 Released | 平均次數 Mean tests | P95 次數 P95 tests |
|---|---|---|---|
| 較好 Better, 0.05% | 100% | 4,563 | 7,833 |
| 相同 Same, 0.1% | 99.2% | 9,515 | 22,389 |
| 難判斷 Borderline, 0.15% | 50.8% | 20,645 | 55,351 |
| 稍差 Worse, 0.2% | 5.0% | 11,396 | 25,949 |
| 很差 Bad, 0.5% | 0.0% | 1,958 | 3,551 |

T3 的準確度接近 T2 測 20,000 次，但相同與稍差版本平均只需約一半次數。代價是時間不固定：難判斷的版本每 20 次約有 1 次要測超過 55,000 次。

T3 is about as accurate as T2 with 20,000 tests, using about half as many on average for the equal and worse versions. The price is an unpredictable schedule: about one borderline version in 20 needs more than 55,000 tests.

次數與平均為精確值，P95 為模擬值。Released and mean are exact; P95 is simulated.

## 3. 加上分批更新 · Combined with the gated rollout (E28)

![預期損失 Expected loss](../../results/w7_loss.svg)

成功次數的預期變化 = 放行機率 × 該版本在 W5 分批更新的平均變化（首批 30 台、觀察 120 分鐘）。

Expected change in successes = chance of release × mean change in W5's gated rollout (first batch 30, 120 minutes).

| 規則 Rule | 較好 Better | 難判斷 Borderline | 稍差 Worse | 很差 Bad |
|---|---|---|---|---|
| 不測試 No testing | 4,230 | −28,287 | −13,334 | −3,761 |
| T1，1,000 次 | 4,229 | −27,764 | −12,634 | −1,655 |
| T1，10,000 次 | 4,230 | −23,184 | −5,084 | 0 |
| T1，30,000 次 | 4,230 | −11,900 | −176 | 0 |
| T2，10,000 次 | 4,221 | −7,564 | −519 | 0 |
| T2，30,000 次 | 4,230 | −18,480 | −653 | 0 |
| T3 | 4,230 | −14,381 | −668 | 0 |

- **測試與分批更新互補。** 測試 10,000 次讓稍差版本的損失從 13,334 降到 5,084（T1）或 519（T2）。Testing and gated rollout complement each other.
- **沒想到的是，「難判斷」的損失比「稍差」還大。** 它較難被線上檢查發現，100 班中有 70 班更新到全部機隊，稍差只有 14 班。**Unexpectedly, the borderline version loses more than the worse one.** Online checks miss it more often: it reached the whole fleet in 70 of 100 shifts, against 14.
- **T2 和 T3 沒有解決難判斷的版本。** 它低於 0.2% 的界線，所以測得越多，T2 反而越會放行。要擋下它，必須把界線設得更嚴，並接受更多測試。**T2 and T3 do not solve the borderline case.** It is under the 0.2% limit, so more tests make T2 release it more often. Blocking it needs a stricter limit and more tests.
- 和舊版一樣好的新版，更新本身仍平均損失約 8,400 次，因為停機。An equal version still costs about 8,400 successes from update downtime.

## 相關研究 · Related work

業界和學界的做法，以及和這裡的差別：[參考文獻 references](../references/W01-W08.md)。What others do and how this differs.

## 限制 · Limitations

- 假設測試環境和現場失敗率完全相同。這通常不成立，留待 W8。Tests are assumed to match the field exactly, which rarely holds; see W8.
- 舊版失敗率當作已知。若也要估計，需要更多測試。The old rate is treated as known; estimating it would need more tests.
- 每次測試互相獨立，只看失敗率，不看功能是否正確。Tests are independent and measure only the failure rate, not whether functions work.
- 損失只算一班，低估壞版本的長期損失，也低估好版本的長期效益。Losses cover one shift, understating long-run harm and benefit.
- 分批更新的平均值來自 100 班，仍有抽樣誤差。Rollout means come from 100 shifts and carry sampling error.
- T3 的 100,000 次上限是自訂的。現成的可靠度驗收標準（IEC 61124）有自己的測試計畫和截止點，沒有拿來比較。T3's cap of 100,000 tests is our own. The standard for reliability acceptance tests (IEC 61124) has its own plans and stopping points, which were not compared.
- 沒有計算測試本身的成本，也不可用於實際放行決策。Testing cost is not included; do not use for real release decisions.

## 重現 · Reproduce

    python3 -m experiments.w07_regression

[w7_curve.csv](../../results/w7_curve.csv) · [w7_rollout.csv](../../results/w7_rollout.csv) · [w7_combined.csv](../../results/w7_combined.csv) · [EXPERIMENTS.md](../EXPERIMENTS.md)
