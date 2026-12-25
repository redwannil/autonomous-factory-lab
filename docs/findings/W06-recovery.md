# 更新出錯時，怎麼救回來？· When an update goes wrong, how do robots recover?

沿用 W5 的機隊與「分批加自動停止」，首批 30 台、再到 100 台、最後全部，每批觀察 120 分鐘。加入安裝失敗、退版失敗與斷線。每種情境 100 班（種子 0–99）。所有輸入皆為假設。

W5's fleet and gated rollout: 30, 100, then all robots, each batch watched for 120 minutes, now with failed installs, failed rollbacks and lost connections. 100 shifts per scenario (seeds 0–99). Every input is an assumption.

- **R1** 單一系統：安裝失敗要人工重灌 30 分鐘 · single system: a failed install needs a 30-minute human reflash
- **R2** 雙系統：安裝失敗自動切回舊版 · dual system: returns to the old version by itself
- **R3** 同 R2，沒收到確認就自己退版 · as R2, and reverts by itself when not confirmed

出錯程度 Fault levels（安裝失敗 install / 退版失敗 rollback / 斷線 offline）：一般 normal 1% / 1% / 5%；嚴苛 severe 5% / 5% / 20%。

以下為成功次數的平均變化，相對於同種子不更新。Figures are mean changes in successes against no update with the same seed.

## 1. 出錯程度 · Fault levels (E23)

![稍差的新版 Worse version](../../results/w6_worse.svg)

![較好的新版 Better version](../../results/w6_better.svg)

| 新版 Version | 程度 Level | R1 | R2 | R3 |
|---|---|---|---|---|
| 較好 Better | 無錯誤 none | +4,230 | +4,230 | +4,230 |
| 較好 Better | 一般 normal | +3,302 | +4,072 | +3,470 |
| 較好 Better | 嚴苛 severe | −10,473 | +3,602 | +411 |
| 稍差 Worse | 無錯誤 none | −13,334 | −12,378 | −12,378 |
| 稍差 Worse | 一般 normal | −26,583 | −18,098 | −18,977 |
| 稍差 Worse | 嚴苛 severe | −82,136 | −54,212 | −43,250 |
| 很差 Bad | 無錯誤 none | −3,761 | −3,592 | −3,592 |
| 很差 Bad | 一般 normal | −4,760 | −4,462 | −4,358 |
| 很差 Bad | 嚴苛 severe | −7,344 | −6,524 | −5,995 |

**W5 的結論仍成立，但保護力明顯變弱。** 遇到稍差的版本，R1 在嚴苛程度的損失是無錯誤時的約 6 倍。

**W5's conclusion holds, but protection weakens a lot.** With the worse version, severe faults raise R1's loss about sixfold.

**單一系統連好的新版都可能賠錢。** 嚴苛程度下，R1 平均有 50 台要人工重灌，讓原本已滿載的維運隊伍塞車，把約 4,000 次的好處變成約 10,000 次的損失。

**With a single system even a good version can lose out.** Under severe faults R1 needs 50 human reflashes on average, which jam a crew that was already fully loaded and turn a gain of about 4,000 into a loss of about 10,000.

## 2. 哪個差異可靠 · Which differences are solid

同種子配對的平均差異與 95% 區間，嚴苛程度。Mean same-seed difference with 95% interval, severe faults.

| 新版 Version | R2 − R1 | R3 − R2 |
|---|---|---|
| 較好 Better | +14,075 ± 814 | −3,191 ± 110 |
| 稍差 Worse | +27,924 ± 18,476 | +10,961 ± 12,485 |
| 很差 Bad | +821 ± 1,612 | +529 ± 385 |

- 新版較好或稍差時，R2 明顯優於 R1。R2 is clearly better than R1 for the better and worse versions.
- R3 對稍差版本的優勢，區間包含 0，**不能當成定論**。新版較好時，R3 的代價則很確定。R3's advantage for the worse version is **not established**: its interval includes zero. Its cost when the version is good is certain.

## 3. 哪種錯誤影響最大 · Which fault matters most (E24)

![單一錯誤 Single faults](../../results/w6_single.svg)

稍差的新版，每次只開一種嚴苛錯誤。Worse version, one severe fault at a time.

| 錯誤 Fault | R1 | R2 | R3 |
|---|---|---|---|
| 安裝失敗 Install | −41,188 | −15,544 | −15,544 |
| 退版失敗 Rollback | −24,420 | −23,602 | −23,602 |
| 斷線 Offline | −34,157 | −32,110 | −25,470 |

- 雙系統幾乎消除了安裝失敗的影響，但救不了退版失敗。A dual system nearly removes the cost of failed installs but does not help with failed rollbacks.
- 斷線有兩種傷害：收不到指令，也讓檢查漏看失敗，所以更常更新到全部才停止。Lost links hurt twice: robots miss instructions, and checks miss failures, so more rollouts reach the whole fleet before stopping.

## 4. 復原時間 · Recovery time

從停止到最後一台回到舊版，稍差的新版。From the stop to the last robot back, worse version.

| 程度 Level | | R1 | R2 | R3 |
|---|---|---|---|---|
| 一般 normal | 中位數 median | 70 | 62 | 62 |
| 一般 normal | P95 | 283 | 263 | 254 |
| 嚴苛 severe | 中位數 median | 138 | 136 | 96.5 |
| 嚴苛 severe | P95 | 690 | 509 | 395 |

單位：分鐘。R1 在嚴苛程度有 7 班到收班仍未全部復原，時間以收班計，實際更長。

Minutes. In 7 severe R1 shifts some robots were still out at closing; those are counted to closing and really took longer.

## 相關研究 · Related work

業界和學界的做法，以及和這裡的差別：[參考文獻 references](../references/W01-W08.md)。What others do and how this differs.

## 限制 · Limitations

- 錯誤率是假設，不代表任何產品。沒有真實資料，不可用於上線決策。Fault rates are assumptions, not any product's record. No real data; do not use for release decisions.
- 每台獨立斷線，固定 60 分鐘。整區同時斷線會更嚴重。Links fail independently for exactly 60 minutes; an area-wide outage would be worse.
- 停止規則不看安裝失敗。實務上若第一批就有多台裝不起來，也應該停止。The stop rule ignores failed installs; in practice several in the first batch should also stop the rollout.
- 只測了 30、100、全部這一種分批方式。Only the 30, 100, all rollout was tested.
- 沒有比較雙系統的儲存空間與成本。Storage and cost of a dual system are not compared.
- 稍差版本的班間差異很大，100 班仍不足以分辨 R2 與 R3。Shifts vary widely for the worse version; 100 are too few to separate R2 from R3.

## 重現 · Reproduce

    python3 -m experiments.w06_recovery

[w6_shifts.csv](../../results/w6_shifts.csv) · [w6_summary.csv](../../results/w6_summary.csv) · [w6_compare.csv](../../results/w6_compare.csv) · [EXPERIMENTS.md](../EXPERIMENTS.md)
