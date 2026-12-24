# 互動試算器 · Interactive calculator

下載專案後，用瀏覽器直接開啟 `calculator.html`。不需安裝，也不會連網。在 GitHub 上點開只會看到原始碼。

Download the repository and open `calculator.html` in a browser. Nothing to install and no network use. GitHub itself shows only the source.

## 使用方式 · How to use

1. 選分頁：維運人力（W1）、充電（W2）或產線瓶頸（W3）。Pick a tab: staffing, charging or bottleneck.
2. 改參數，結果會自動重算。Change any input; results update by themselves.
3. 按「存為方案 A」，再改參數比較差異。Save the current run as A, then change inputs to compare.
4. 複製頁面上的 `cli.py` 指令，用 Python 核對每一班的數字。Copy the `cli.py` command to check every shift in Python.

預設跑種子 0–9 共 10 班，顯示中位數與最小、最大值。班數越多越可靠，也越慢。

By default it runs seeds 0–9 and shows the median with minimum and maximum. More shifts are more reliable and slower.

## 命令列 · Command line

    python3 cli.py staffing --staff 12 --recovery-pct 90 --seeds 0-9
    python3 cli.py charging --strategy C --chargers 180 --start random --seeds 0-9
    python3 cli.py line --robots 24 --stations 1x1,4x4,2x2,1x1 --seeds 0-9

`--stations` 為「每件分鐘 x 機台數」。`--stations` is minutes per job x machines.

## 限制 · Limitations

- 所有輸入皆為假設，不可用於實際人力定額或設備採購。Synthetic inputs only; not for staffing or purchasing decisions.
- 三個模型各自獨立，不能把結果相乘當成整廠產能。The models are independent; do not multiply their results into a plant-wide figure.
- 維修 10 分鐘、充電速度、移動 2 分鐘等設定固定，頁面上無法調整。Repair time, charging speed and travel time are fixed.
- 各模型的完整限制見 [W1](findings/W01-staffing.md)、[W2](findings/W02-charging.md)、[W3](findings/W03-bottleneck.md)。See each week's findings for full limitations.
- 只在 Chromium 測試過。Tested in Chromium only.
