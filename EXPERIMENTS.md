# E01 — Intervention queue
One 1,200-minute shift, 1,000 initially active robots, seed 42. One minute per attempt, independent failure probability 0.001. FIFO, 10 minutes per repair, no travel or breaks. A failed unit stops until serviced. Success counts only attempts completed by closing. Mean wait includes eventual queue time even when service starts after closing and excludes repair duration.

單次模擬中，8、10、12 人平均等候分別為 80.75、5.04、0.61 分鐘。停機會減少嘗試次數，故失敗總數較低可能源於停機較久。尚未估計跨班變異，不宜用於實際人力定額。

# E02 — Seeds 0–29
Same model as E01, 30 shifts each for 8, 10 and 12 staff. Across-shift median is the mean of the two middle shifts; P5/P95 are nearest-rank, so with 30 shifts P95 is the 29th value and is imprecise. Seed 42 is outside this range and stays the reference in baseline.csv.

# E03 — Closing backlog and per-incident P95
Backlog at closing (minute 1,200) counts robots that requested a human and whose repair has not started. Robots in repair are reported separately; a repair ending exactly at closing is finished. Per-incident P95 is nearest-rank over all human interventions of one shift, including waits that end after closing.

Hand check: three robots, one worker, failure probability 1, 12 minutes.

| Request | Robot | Repair | Wait |
|---|---|---|---|
| 1 | A | 1–11 | 0 |
| 1 | B | 11–21 | 10 |
| 1 | C | 21–31 | 20 |
| 12 | A again | 31–41 | 19 |

Mean 12.25, P95 = 4th of 4 = 20. At minute 12, B is in repair; C and A wait, so backlog is 2.

# E04 — Autonomous recovery
Each failure is cleared autonomously with probability 0% or 90%. With 90%, every failure first costs a fixed 2 minutes of downtime; unsuccessful ones then join the human queue for the usual 10 minutes. With 0%, no recovery is attempted and no time is charged. Recovery uses its own random stream derived from the shift seed. Staff 1, 2, 3, 8, 10, 12; sensitivity at 1, 5 and 10 minutes for 2 staff. Seeds 0–29. The 90% and 2 minutes are assumptions, not measurements.

Regenerate every file in results/ with `python3 experiments.py`.

# E06 — Charging model
1,000 robots, 1,200 minutes. A full battery gives 480 work minutes; each robot has one consumption factor per shift, uniform within ±10%. Charging is linear, 120 minutes from 0% to 100%. Each visit adds 5 minutes of docking that occupy the charger. FIFO; queued robots stop working and use no charge.

- A: go at 20%, charge to 100%.
- B: go at 20%, charge to 60%.
- C: as A, but robot i (1 to 1,000) makes its first visit no later than minute 384 × i / 1,000.

Mean wait and P95 cover every visit requested by closing, including waits that end later. Longest queue counts robots waiting, not those on a charger.

Hand check: strategy A, two robots, one charger, no variation, 600 minutes. Both arrive at 384. The first occupies the charger 384–485 (5 + 96), the second waits 101 and occupies it 485–586. Work: 384 + 115 and 384 + 14, total 897. Closing charge: 1 − 115/480 and 1 − 14/480.

Capacity estimate without queues: A and C need 1,000 × 101 / (384 + 101) ≈ 208 chargers; B needs 1,000 × 53 / (192 + 53) ≈ 216.

# E07 and E08 — Strategies, chargers and starting charge
Strategies A, B, C with 180, 210 and 240 chargers, seeds 0–29. E07 starts every robot at 100%; E08 draws each starting charge uniformly from 20% to 100%. For one seed, all strategies face the same robots. Percentiles as in E02. Regenerate with `python3 charging_experiments.py`.
