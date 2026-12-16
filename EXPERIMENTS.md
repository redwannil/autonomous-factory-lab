# E01 — Intervention queue
One 1,200-minute shift, 1,000 initially active robots, seed 42. One minute per attempt, independent failure probability 0.001. FIFO, 10 minutes per repair, no travel or breaks. A failed unit stops until serviced. Success counts only attempts completed by closing. Mean wait includes eventual queue time even when service starts after closing and excludes repair duration.

單次模擬中，8、10、12 人平均等候分別為 80.75、5.04、0.61 分鐘。停機會減少嘗試次數，故失敗總數較低可能源於停機較久。尚未估計跨班變異，不宜用於實際人力定額。
