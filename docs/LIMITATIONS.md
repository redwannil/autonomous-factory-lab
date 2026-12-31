# 限制總表 · Limitations in one place

彙整 W1–W29 各報告的限制。**方向是推論，沒有用實驗量過**，除非另外註明。所有輸入都是自訂的合成假設，沒有任何真實工廠資料。

Collected from the W1–W29 findings. **Directions are reasoning, not measurements**, unless noted. All inputs are chosen, synthetic assumptions; no real plant data was used.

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
| 1,000 台的模型沒有地圖 No map in the 1,000-robot model | W15–W17 | 故障車不擋路，也沒有塞車 · Failed robots block nobody and there is no traffic |
| 充電時更新不影響充電 Updating on the charger costs nothing | W17 | 實際可能變慢或不允許 · It may slow charging or not be allowed |
| 新舊版軟體可以同時運作 Old and new software work side by side | W5, W6, W17 | 有些產品要求全車隊同一版（停線的代價見 [W29](findings/W29-one-version.md)），法規也可能要求重新評估 · Some products need one version for all, and the law may ask for a new assessment |
| 實機測試等於現場 Tests on real robots match the field | W8 | 仍可能有差距 · A gap may remain |

## 可能太悲觀 · Likely too pessimistic
真實情況可能比報告更好。Reality may be better than reported.

| 假設 Assumption | 週 Weeks | 為什麼 Why |
|---|---|---|
| 故障率 0.1%、斷線 60 分鐘 0.1% failures, 60-minute outages | W1–W19 | 小停頓的頻率相近，但斷線短得多、維修長短不一、故障會集中，見[全文筆記](references/fulltext-reliability.md)；**W1、W2、W16、W17 已在 W22、W23 重測 W1, W2, W16 and W17 repeated in W22 and W23** · Small stops are about as frequent, but links are lost for shorter, repairs vary and failures cluster |
| 機器人不會繞開堵住的地方 Robots never plan around a blockage | W9–W13 | **已測（W14）**：避開塞車後，「1 人先清路勝過 2 人原地」變成打平；換成雙向道則仍較好（W19）· **Tested in W14**: one person clearing first then only ties with two on site; on two-way roads it still wins (W19) |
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
| 只有兩種場地：單行道與一個雙向道場地 Two floors only: one-way, and one with two-way roads | W9–W14, W19 |
| 雙向道只能在標示的格子迴轉，不能超車 On two-way roads robots turn only at marked cells and never overtake | W19 |
| 封閉的停靠點可以改做別處，不算延誤（已在 W24 測試）Work at closed stops is replaced at no cost (tested in W24) | W21 |
| 臨時支援的人一定叫得到，能力相同 Extra people can always be found and are as able as the crew | W25 |
| 每區場地相同，用平均曲線接上地圖 Every area has the same layout, joined through average curves | W26 |
| 沒有算充電樁價格和電池壽命 Charger prices and battery ageing left out | W2、W22、W27 |
| 移開時間、禁區大小沒有實測 Moving times and closed zones are not measured | W21 |
| 轉彎不花時間 Turning takes no time | W9–W21 |
| 每種情境的嚴重程度是自選的 The severity of each scenario is chosen | W16, W17 |
| 批次大小、檢查間隔和 2% 門檻是自選的 Batch sizes, check intervals and the 2% limits are chosen | W17 |
| 兩家廠牌性能相同 Both vendors perform alike | W10 |
| 舊版失敗率準確已知 The old failure rate is known exactly | W5–W8 |

## 統計上的限制 · Statistical limits
- 多數情境 30 班，W5、W6 為 100 班，W17 為 50 或 300 班；尾端（P95）粗略，相近的設定不宜排名次。Most scenarios use 30 shifts, W5 and W6 use 100, W17 50 or 300. Tails are rough; do not rank close settings.
- W6 稍差版本的 R2 與 R3，100 班仍分不出高下。W6 cannot separate R2 from R3 for the worse version.
- W12 的擴充路徑每次只看一步，不保證最佳。W12's growth path looks one step ahead and need not be best.

## 不可用於 · Not for
實際的人力定額、設備採購、軟體放行或安全決策。Real staffing, purchasing, software release or safety decisions.
