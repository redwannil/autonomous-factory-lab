# 限制總表 · Limitations in one place

彙整 W1–W14 各報告的限制。**方向是推論，沒有用實驗量過**，除非另外註明。所有輸入都是自訂的合成假設，沒有任何真實工廠資料。

Collected from the W1–W14 findings. **Directions are reasoning, not measurements**, unless noted. All inputs are chosen, synthetic assumptions; no real plant data was used.

## 可能太樂觀 · Likely too optimistic
真實情況可能比報告更差。Reality is likely to be worse than reported.

| 假設 Assumption | 週 Weeks | 為什麼 Why |
|---|---|---|
| 故障、斷線彼此獨立 Failures and lost links are independent | W1, W5–W8, W11, W12 | 同時發生會讓排隊和警報暴增 · Common causes hit many robots at once |
| 維運人員不休息、不走動或走動時間固定，也沒有技能差異 Staff never rest, walk little and are equally skilled | W1, W12 | 實際可用人力較少 · Fewer are available in practice |
| 處理互卡的人力沒有上限 Unlimited people for jams | W10, W11 | 誤報不會拖慢救援 · False alarms never delay real help |
| 工作站的排隊空間不限 Unlimited queue space at stations | W3 | 空間滿了會堵住前一站 · Full buffers block upstream stations |
| 任務平均分布 Jobs spread evenly over the floor | W9–W12 | 熱點會更早塞車 · Hot spots jam sooner |
| 共享資料沒有延遲、錯誤或費用 Shared data is instant, correct and free | W10 | 實際互通較難 · Real integration is harder |
| 移開故障車一定成功，1 分鐘完成 Moving a failed robot always works, in 1 minute | W12 | 放大「先移開」的好處 · Flatters moving first |
| 實機測試等於現場 Tests on real robots match the field | W8 | 仍可能有差距 · A gap may remain |

## 可能太悲觀 · Likely too pessimistic
真實情況可能比報告更好。Reality may be better than reported.

| 假設 Assumption | 週 Weeks | 為什麼 Why |
|---|---|---|
| 機器人不會繞開堵住的地方 Robots never plan around a blockage | W9–W13 | **已測（W14）**：避開塞車後，「1 人先清路勝過 2 人原地」變成打平 · **Tested in W14**: one person clearing first then only ties with two on site |
| 路線規劃很簡單 Path planning is simple | W14 | 更好的規劃可能再改變結論 · Better planning may change the result again |
| 沒有事先避免互卡的規則 Nothing prevents deadlocks in advance | W9–W12 | 真實系統通常會避免 · Real systems usually do |
| 裝卸時佔住道路 Handling blocks the road | W9–W12 | 有側邊工位會較順 · Side bays would help |
| 停止更新的規則只看失敗次數，不看安裝失敗 The stop rule ignores failed installs | W6 | 看了可以更早停 · Watching them would stop sooner |

## 方向不明 · Could go either way

| 假設 Assumption | 週 Weeks |
|---|---|
| 維修、充電、裝卸時間固定，充電為線性 Fixed repair, charging and handling times, linear charging | W1–W12 |
| 只看一班，長期影響沒算 One shift only, so no long-run effects | W1–W12 |
| 沒有價格 No prices | W3, W6, W7, W12 |
| 只有一種場地：20×20 單行道 One floor: 20 × 20, one-way | W9–W14 |
| 兩家廠牌性能相同 Both vendors perform alike | W10 |
| 舊版失敗率準確已知 The old failure rate is known exactly | W5–W8 |

## 統計上的限制 · Statistical limits
- 多數情境 30 班，W5、W6 為 100 班；尾端（P95）粗略，相近的設定不宜排名次。Most scenarios use 30 shifts, W5 and W6 use 100. Tails are rough; do not rank close settings.
- W6 稍差版本的 R2 與 R3，100 班仍分不出高下。W6 cannot separate R2 from R3 for the worse version.
- W12 的擴充路徑每次只看一步，不保證最佳。W12's growth path looks one step ahead and need not be best.

## 不可用於 · Not for
實際的人力定額、設備採購、軟體放行或安全決策。Real staffing, purchasing, software release or safety decisions.
