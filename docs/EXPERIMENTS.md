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

Regenerate every file in results/ with `python3 -m experiments.w01_staffing`.

# E06 — Charging model
1,000 robots, 1,200 minutes. A full battery gives 480 work minutes; each robot has one consumption factor per shift, uniform within ±10%. Charging is linear, 120 minutes from 0% to 100%. Each visit adds 5 minutes of docking that occupy the charger. FIFO; queued robots stop working and use no charge.

- A: go at 20%, charge to 100%.
- B: go at 20%, charge to 60%.
- C: as A, but robot i (1 to 1,000) makes its first visit no later than minute 384 × i / 1,000.

Mean wait and P95 cover every visit requested by closing, including waits that end later. Longest queue counts robots waiting, not those on a charger.

Hand check: strategy A, two robots, one charger, no variation, 600 minutes. Both arrive at 384. The first occupies the charger 384–485 (5 + 96), the second waits 101 and occupies it 485–586. Work: 384 + 115 and 384 + 14, total 897. Closing charge: 1 − 115/480 and 1 − 14/480.

Capacity estimate without queues: A and C need 1,000 × 101 / (384 + 101) ≈ 208 chargers; B needs 1,000 × 53 / (192 + 53) ≈ 216.

# E07 and E08 — Strategies, chargers and starting charge
Strategies A, B, C with 180, 210 and 240 chargers, seeds 0–29. E07 starts every robot at 100%; E08 draws each starting charge uniformly from 20% to 100%. For one seed, all strategies face the same robots. Percentiles as in E02. Regenerate with `python3 -m experiments.w02_charging`.

# E10 — Serial line model
Robots carry one job through S1 (1 min, 1 machine), S2 (4 min, 3), S3 (2 min, 2) and S4 (1 min, 1), travelling 2 minutes after each station including the return. FIFO, unlimited queue space, no failures or charging. All robots start at S1. One 1,200-minute shift; the first 120 minutes are warm-up, and jobs, utilization and queues are measured over the remaining 1,080.

Processing times: none (constant), medium (uniform ±50%), high (exponential), all with the same mean. Each station has its own random stream. A lap runs from arrival at S1 to the next arrival at S1.

Limit: min(robots / lap without queues, bottleneck rate). Base lap is 8 + 8 = 16 minutes and S2 gives 45 per hour, so 12 robots are the theoretical minimum. A finite window can cut laps, so the test allows one extra job per robot at its edges.

Hand check: two robots, S1 (1 min, 1 machine), S2 (4 min, 1), constant times, 20 minutes, no warm-up.

| Robot | S1 | Arrives S2 | S2 | Back at S1 | Lap |
|---|---|---|---|---|---|
| 1 | 0–1 | 3 | 3–7 | 9 | 9 |
| 2 | 1–2 | 4 | 7–11 | 13 | 13 |
| 1 | 9–10 | 12 | 12–16 | 18 | 9 |
| 2 | 13–14 | 16 | 16–20 | 22 | 9 |

Four jobs. Robot 1 is at S1 again 18–19, so S1 is busy 5/20 and S2 16/20. Waiting averages 1/20 at S1 and 3/20 at S2.

Other checks: Little's law (throughput × lap ≈ robots, within 8% in one shift), and a 100,000-minute exponential run within 2% of the Gordon–Newell product-form result, a standard closed queueing network formula.

# E11 and E12 — Capacity curve and improvement plans
Robots 4, 8, 12, 16, 24, 36, 48; three variation levels; four plans. Seeds 0–29, except constant times, which need one run. Regenerate with `python3 -m experiments.w03_line`. Limits and exact exponential values are in results/w3_theory.csv.

# E14–E17 — Calculator parity
Seeds and parameters go to both implementations and every output column must be equal after the rounding used in results/. Cases: baseline.csv; one shift from each of the 117 published scenarios (15 staffing, 18 charging, 84 line), rotating seeds; and 21 random parameter sets, 7 per model. The random stream and Python's round() are also tested directly.

JavaScript and Python may use different logarithm routines, so unrounded values under high (exponential) variation could differ in the last digits. Rounded values matched in every tested case.

# E18 — OTA model
The W1 fleet: 1,000 robots, 10 staff, 10-minute repairs, 1,200 minutes, old failure rate 0.1%. New versions: better 0.05%, worse 0.2%, bad 0.5%. An update or rollback takes 10 minutes offline and always succeeds. Robots queueing or in repair update once repaired; a rollback cancels installs that have not started.

- A: all robots at minute 120.
- B: 10 robots, then 100 in total, then all. Each batch is watched for 60 minutes after its 10-minute update.
- C: as B, but after each batch, including the last, stop if the new version's failures in the watching window would have a probability below 1% at the old rate (Poisson). Updated robots then roll back.

Hand check for C: two robots, one worker, old version never fails, new version always fails, update at minute 2, first batch 1 robot, 3 minutes watched, 40 minutes.

| Minute | Robot 1 | Robot 2 |
|---|---|---|
| 1–2 | 2 successes | works every minute |
| 2–12 | updating | |
| 13 | fails, repaired 13–23 | |
| 15 | check: 1 failure in 1 attempt, stop | not updated |
| 23–33 | rolls back after repair | |
| 34–40 | 7 successes | 40 successes in total |

Total 49 successes, 1 failure, 1 robot exposed.

# E19 and E20 — Strategies and trial size
Seeds 0–99. Change in successes is against no update with the same seed. E20 varies C's first batch (10, 30, 100) and watching time (60, 120 minutes); the second batch is 100 in total, so a first batch of 100 has only one check before the full rollout. With 100 shifts a share near 50% is uncertain by about ±10 points.

The first check is also run with 2,000 seeds for 10 and 100 robots, including a new version identical to the old one, to measure false stops. Regenerate with `python3 -m experiments.w05_ota` (about one minute on four cores).

# E22 — Recovery model
W5's strategy C with batches of 30, 100 and all, each watched for 120 minutes. Faults use random streams separate from robot attempts.

| | R1 single system | R2 dual system | R3 dual, confirmed |
|---|---|---|---|
| Failed install | human reflash, 30 min | returns to old version in 5 min | as R2 |
| Rollback | 10 min | 2 min | 2 min |
| Failed rollback | human reflash, 30 min | same | same |
| No connection | waits for the link | same | reverts if unconfirmed 10 min after its batch's check |

A robot whose install fails stays on the old version for the shift. Reflashes and repairs share one FIFO queue. At the first order and at each check, every robot independently loses its link with the given probability for 60 minutes; it keeps working, misses instructions, and its failures are missing from that check. On reconnecting it follows the server's current instruction, so an R3 robot that reverted from a good version installs it again. Confirmation is given once per robot.

Recovery time runs from the stop to the last robot back on the old version. If any is still out at closing, the time to closing is used.

Hand check, R2, one robot, one worker, every rollback fails, old version never fails, new version always fails: installs 2–12, fails at 13, repaired 13–23, rollout stopped at 15, rollback 23–25 fails, reflashed 25–55. Recovery is 40 minutes and human work 40 minutes.

# E23 and E24 — Fault levels and single faults
Install failure, rollback failure, offline share: none 0/0/0; normal 1%/1%/5%; severe 5%/5%/20%. E24 applies one severe fault at a time. Seeds 0–99. Designs are compared on same-seed shifts; margins are 95% intervals of the mean difference (normal approximation). R3 equals R2 whenever no link is lost. Regenerate with `python3 -m experiments.w06_recovery` (about 75 seconds on four cores).

# E26 — Release rules
Tests are independent and fail at the version's field rate. The old rate, 0.1%, is known. The rate that must not be released is 0.2%.

- T1: release unless the failures would have a probability below 1% at the old rate. Same rule as W5's stop check.
- T2: release only if so few failures would have a probability below 5% at 0.2%. With fewer than 1,498 tests no result can qualify, so everything is blocked.
- T3: Wald's sequential test of 0.1% against 0.2%, with target risks of 1% for blocking the old rate and 5% for releasing 0.2%. Undecided after 100,000 tests means blocked.

Thresholds use the Poisson distribution, as in W5; exact release chances use the binomial.

Hand check for T3: each failure adds ln 2 = 0.6931, each success subtracts 0.0010015. Block at ln(0.95/0.01) = 4.554, release at ln(0.05/0.99) = −2.986. Seven failures in a row block (4.852). No failures release after 2.98568 / 0.0010015 = 2,981.2, so 2,982 tests. One failure on the first test needs 3,673.3 successes after it, so release comes at test 3,675.

# E27 and E28 — Release curves and combined loss
Test lengths 1,000 to 100,000; versions 0.05%, 0.1%, 0.15%, 0.2% and 0.5%. 10,000 simulated flows per version, seeds 0–9,999; all rules judge the same flow. T3's exact release chance and mean length come from stepping the probability of each failure count through every test.

Expected change = exact release chance × mean change in the W5 shift, for the gated rollout (30, 100, all, 120 minutes) and for updating everyone at once, seeds 0–99. A blocked version changes nothing. Regenerate with `python3 -m experiments.w07_regression`.

# E30 — Simulation gap
- G1, bias: every version fails at the test site at `scale` times its field rate; 0.5, 0.75, 1, 1.5, 2.
- G2, missed: a share of the failures a new version adds over the old 0.1% never appears in testing; 0, 50, 90, 100%. Better and equal versions add none, so G2 leaves them unchanged.

Simulated test: W7's T2 with 20,000 tests, which compares with the known field rate of the old version. Real-robot test: W7's T1 with 1,000, 3,000 or 10,000 tests at the field rate.

Side by side: equal numbers of old and new tests at the same site, 20,000 or 60,000 each. If the new rate is twice the old, each failure belongs to the new version with probability 2/3 whatever the site scale. Release only if so few new failures would have a probability below 5%. Hand check: with 5 failures in total, at most 1 new failure passes, (1 + 10)/243 = 4.5%.

# E31 to E33 — Release chances, plans and matrix
Eight gap settings (none, four G1, three G2), five versions, nine plans, 10,000 flows each, seeds 0–9,999. Old, new and real-robot tests use separate random streams. Plans with two checks require both to pass. Simulated new-version flows without a gap are W7's own.

Expected change = exact release chance × mean change in the W5 shift from results/w7_rollout.csv. Matrix: test cells show the chance of blocking; gated cells show 1 − gated loss / all-at-once loss; dual-system cells show 1 − R2 loss / R1 loss from results/w6_compare.csv, and for faults only the loss added by the severe fault. Regenerate with `python3 -m experiments.w08_gap` after the W6 and W7 scripts.

# E34 — Many robots on one floor
20 × 20 cells, one robot per cell. Even rows run right and odd rows left; even columns run up and odd columns down, so every cell can reach every other. One tick is 2 seconds, the time to cross a cell. Pickup and drop-off take 5 ticks each and block the cell. A run is 7,200 ticks (4 hours); the first 900 are not counted.

- Jobs: pickup uniform over cells, drop-off uniform over the others. The same seed gives every rule the same jobs.
- D1 sends the oldest job to a random idle robot, D2 to the nearest idle robot, D3 picks the closest pair of any waiting job and idle robot. Distance is along the one-way roads. Robots take no new job until the current one is done.
- Traffic: a robot enters a cell only if it was empty when the tick began. Robots use shortest routes only, taking a free one where two are equal. The robot blocked longest goes first. Idle robots stay put and make way when asked, passing the request on if boxed in.
- Deadlock: a set of robots in which each wants only cells held by others in the set. None can ever move again. Checked every 10 ticks.
- Waits of jobs not yet picked up when the run ends count up to that moment, so overloaded waits are lower bounds.

Hand check on a 4 × 4 floor: from cell 0, pickup at 3 takes 3 moves, drop at 7 takes 1, so a job arriving at tick 1 finishes at 1 + 3 + 5 + 1 + 5 = 15.

# E35 and E36 — Load and fleet size
Load: 20 robots at 50, 80, 95 and 110% of what random dispatch could just carry without traffic, 38.72 ticks per job from exact mean distances, or 929.7 jobs an hour. Run without traffic, with traffic and release, and with traffic stopping at the first deadlock.

Fleet size: 5 to 150 robots with 50 jobs always waiting, with release and with stopping. Seeds 0–29 everywhere, 3,600 shifts in total. Regenerate with `python3 -m experiments.w09_fleet`, about 3 minutes on four cores.

# E38 — Two vendors
W9's floor, robots and jobs, with deadlock release. Half the robots belong to each vendor, with equal performance. Every job is contracted to a vendor at random with the given split; its place and time are W9's.

- I1 separate: a job is done only by its own vendor.
- I2 overflow: as I1, but once no vendor can serve any more of its own waiting jobs, idle robots take the other vendor's.
- I3 shared: one dispatcher for all, exactly W9.

Traffic shared: every ring of blocked robots is moved on at the next 20-second check, as in W9. Not shared: only rings of a single vendor are. For a mixed ring a person is called, arrives after the help time and stays until that ring is gone. Any number of people can be out at once.

Hand check: on a 2 × 2 floor four robots of both vendors form one ring, each two cells from its drop-off. With shared traffic it turns at ticks 10 and 20 and all jobs are done at 26. With help after 30 ticks it turns at 40 and 50 and they are done at 56.

# E39 and E40 — Jobs and traffic
E39: 20 robots, traffic shared, loads 50, 80 and 95% of W9's reference, splits 50/50, 60/40 and 70/30, closest-pair and nearest-robot rules. E40: closest pair, 80% load, 50/50, 10 to 60 robots, traffic shared or separate with 10-minute help, plus 2 and 30 minutes for shared jobs. Seeds 0–29. Completed share is drop-offs after warm-up over jobs arriving after warm-up, so it can slightly exceed 100%. Regenerate with `python3 -m experiments.w10_interop`, about 3 minutes on four cores.

# E42 — Reports and alarms
Each robot reports every interval, starting at a random moment. Reports are correct and immediate, or lost: one by one with a fixed chance, or in outages of random length (exponential, mean 10, 60 or 300 seconds) that take the same average share of time.

- Silence alarm: a number of reports in a row did not come. False when the robot was working all along.
- Jam alarm: received reports show a travelling robot in the same cell for at least the threshold. Handling and idle robots report as such and are not counted. Real when the robot is in, or queued behind, a ring of both vendors at that moment. One robot raises one alarm until it moves or someone has come.

Hand checks: 10% single losses, 60-second interval, two misses give 60 × 0.9 × 0.1 × 0.1 = 0.54 false alarms per robot-hour. On W10's 2 × 2 ring, robots want to move from tick 5, alarms come at 15 with a 10-tick threshold, help at 45, turns at 50 and 60, all jobs done at 66.

# E43 — Silent robots
1,000 robots; intervals 2, 10, 30, 60 s; losses 1, 5, 20%; 2, 3 or 5 misses. False alarms from 2 simulated hours and from the exact two-state formula; delays from 4,000 stops at random moments. The share of real alarms assumes 60 stops an hour, W1's failure rate, and uses the exact false alarm rate.

# E44 — Jams
W10's shared dispatch without shared traffic data, 80% load. Main grid: 40 robots, help after 2 minutes, 5% loss in 60-second outages, all intervals and thresholds of 20, 30, 60, 120 s that are not shorter than the interval. Then one change at a time: loss share and pattern (threshold 60 s, intervals 10 and 60 s), 20, 30 and 60 robots (interval 10 s), and 10-minute help (interval 10 s). This is not the full cross of all settings. Interval 0 in the tables is W10, where a ring is known at the next 20-second check. Seeds 0–29. Regenerate with `python3 -m experiments.w11_observe`, about 3 minutes on four cores.

# E46 — One floor
W9's floor, pair dispatch, endless jobs and automatic release of rings, 4 simulated hours with the first 30 minutes ignored, plus:

- Failures (W1): 0.1% per job, half at pickup and half at drop-off. The robot stands in its cell. The alarm comes after 30 seconds, one person takes the alarm in order, walks 2 minutes and repairs for 10.
- On site: repaired where it stands. Move first: 1 minute to take it off the floor, then the same 10-minute repair, then it returns through a door. The step it failed at then succeeds.
- Charging (W2): 480 minutes per full battery ±10% per robot, 120 minutes to charge fully, 5 minutes docking. A robot that finishes a job at 20% or below leaves by the nearer of two doors on the left edge and comes back at 100%. Shifts start at a random point of each robot's cycle, including the queue that too few chargers would cause.

Hand checks: with failures and charging off, jobs and blocked time equal W9 exactly. One robot that fails at every step, or that charges, equals a job-by-job calculation. Four chargers keep 4 × 384 / 101 = 15.2 of 40 robots at work.

# E47 — Limits one at a time
20, 40, 60 and 80 robots, 2 staff, one charger per 4 robots. Multiplied = W9 × (charging only / W9) × (failures only / W9).

# E48 — What to add next
Start with 20 robots, 1 person, 4 chargers. Try each addition with the same 30 seeds, keep the largest mean gain among those clearly above zero (95% interval of the paired differences), stop when there is none. Not a full grid. Regenerate with `python3 -m experiments.w12_plant`, about 4 minutes on four cores.

# E50 — Robustness of W12
Base: W12 with 60 robots. One change at a time: failure rate × 0.5 and × 2; repair 5 and 20 minutes; walking 1 and 5 minutes; battery 240 and 720 minutes; handling 4 and 20 seconds. Chargers follow the battery, 20% above the long-run need, which gives W12's one per 4 robots for the base. Seeds 0–29, fleets of 40 to 120 for the largest useful size. The three conclusions and the rules for judging them are at the top of `experiments/w13_robustness.py`. Regenerate with `python3 -m experiments.w13_robustness`, about 5 minutes on four cores.

# E51 — One-command rerun
`python3 reproduce.py` copies the programs to a temporary folder, removes each week's results from the copy, reruns it and compares every file byte by byte with `results/`. W8 reads the W5–W7 results, which by then are the rerun ones.

# E54 — Going round
W12's floor with three routes. Fixed is W12. Around takes a shortest route that enters no cell with a known failed robot, except the goal itself; where none exists it takes the usual one. Queues finds the cheapest path where each standing robot costs 5 extra moves, and plans again when a known failure appears or ends and after every 20 seconds of standing.

Hand check on 4 × 4: from 1 to 10 the only shortest way is 1-5-9-10. With 5 closed it is 1-2-3-7-11-15-14-10, 4 moves longer, so a standing robot at 5 is avoided when it costs 5 and not when it costs 3.

# E55 and E56 — Clearing first, and why robots wait
40, 60 and 80 robots, one charger per 4, 0 to 2 staff, both ways of clearing, three routes, seeds 0–29. Rules fixed in the approved draft: "holds" if one person moving first is clearly better in all nine cases, "conditional" if in some, "overturned" if clearly worse in any. Pairs unclear with 30 seeds run with 100. The queue weight comes from seeds 1000–1009.

Blocked time follows the robots in front to the first that is not waiting. If that one has failed, the cause is "not noticed" in the first 30 seconds, "at destination" if the robot right behind wants that very cell, and otherwise "no way round". Everything else is "other". Regenerate with `python3 -m experiments.w14_detour`, about 13 minutes on four cores.

# E58 — Site of 1,000 robots
One tick is a minute; runs last 48 hours, updates start at minute 120. W1's failures and crew (12 people), W2's charging (240 chargers, consumption ±10%, start at a random point of each robot's cycle), W5's and W6's update rules. Every scenario has its own random stream, so switching one on does not change the draws of another.

- A robot goes to charge once its work minutes above 20% are used up. Capacity is uniform between 70 and 100% per robot; charging time shrinks with it.
- A connection is lost for 60 minutes at a time, at random moments, so that each robot is without it 5% of the time. Ten areas of 100 robots lose it as a whole, together about once a day.
- Robots without connection miss instructions and their jobs are missing from the checks.
- A robot told to update while charging installs on the charger. If fewer than 10 minutes are left it stays until done. A dual system also falls back there without losing work.
- A rollback never waits for a charge.
- U4 and U5 check a batch when connected robots on the new version have done batch size × 120 jobs since it opened.

# E59 and E60 — Checks
E59 compares every count with W1, W5 and W6 for the same seeds. E60 runs each scenario alone for seeds 0–29 with failures off (on for blind sensors) and compares with: charging c/(w + c) averaged over consumption and capacity; false stops 1% × 5%; failures 0.1% × (1 + 1% × 4); conflicts 2p/(1 + p); connections share × 45/60; installs 1%. "Agrees" means within twice the 95% margin. Regenerate with `python3 -m experiments.w15_site`, about 15 seconds on four cores.

# E61 and E62 — Scenarios alone and together
Normal site: W15 with charging, new batteries and W1's failures. Added to W15's scenarios:

- Server cut: the whole site loses its connection for 60 minutes, once at a random moment. Power cut: all chargers stop for 60 minutes, once; charges under way resume.
- Broken chargers: each out 5% of the time, 4 hours at a time. One in use finishes its robot first.
- Few staff at night: half the crew is away in the second 12 hours of each day; repairs under way are finished. Missing parts: 10% of failures wait 4 hours before asking for a person.
- Old robots: the oldest 20%, by the same age as their batteries, fail 3 times as often. Area hazards: about once a day one of ten areas fails 20 times as often for 2 hours.
- New version only: a hardware bug (10% of robots fail 20 times as often) and a late bug (5 times as often once 12 hours have passed).
- Limited demand: 0.7 jobs per robot and minute on average, more by day than by night; robots without a job rest.

Failures beyond the usual rate come from their own random stream. Loss is against the normal site with the same seed. "Within all" is the loss with everything minus the loss with everything but that scenario. "Multiplied" multiplies what each scenario leaves over. The crew table repeats this for 8 to 20 people with 240 chargers and the three scenarios that use the crew most. Seeds 0–29.

Hand checks: a robot that always fails with one person who works days only is repaired at 1, 12, 23 … 716 and at 727 waits until 1440. The formula for robots that fail often counts the 10 minutes they spend in repair. Regenerate with `python3 -m experiments.w16_scenarios`, about 7 minutes on four cores.

# E63 — Update strategies
W15's site for 48 hours, dual-system robots, 1% failed installs and rollbacks, 12 people, 240 chargers, update ordered at minute 120. Normal site and all of W16's scenarios; good version on seeds 1000–1299; twice the failures, hardware bug and late bug on seeds 1000–1049. The three limits come from the approved draft. Shares of runs are judged by exact 95% intervals, the mean loss by a normal one. Strategies were tried out on seeds below 600.

- U2, U4 and U5 stop when the new version's failures would have a probability below 1% at the nominal rate.
- U6 stops when, given all failures of both versions since the batch opened, so many on the new version would have a probability below 1% if failures fell in proportion to jobs. Hand check: with equal jobs, 6 of 6 failures on the new version (1/64) is not enough, 7 of 7 is.
- U7 adds the same test every 120 minutes after the last batch passed, against the site before the update, with 1% shared over the checks of a day.
- U8 keeps 30 robots, chosen by number and so at random, on the old version. The last batch and the checks every 120 minutes afterwards compare with these only.

# E64 — Why good versions are stopped
Normal site with aging batteries where the oldest 20% fail 3 times as often. The new version equals the old. Seeds 1000–1299, checks against 0.10%, against the fleet's real mean of 0.14%, and against robots on the old version. "Newcomers only": U4 gives places only to robots that plug in after the batch opened. Regenerate with `python3 -m experiments.w17_strategies`, about 25 minutes on four cores.

# E67 — Two-way roads: the floor and fleet size
Same 20 × 20 area and doors. Roads two lanes wide at rows and columns 0–1, 6–7, 12–13 and 18–19, storage of 4 × 4 cells between them, 256 road cells. Rows run left in the upper lane and right in the lower; columns run down in the left lane and up in the right. The four cells of a crossing form a small roundabout. Between crossings a robot may turn into the other lane at even positions from one lane and odd positions from the other, so no two cells lead to each other. Head-on pairs cannot arise and every ring has at least four robots; W9's release applies unchanged.

20 to 120 robots, seeds 0–29, fixed routes: traffic only, with charging, and with failures and two staff for both ways of clearing. The best fleet must clearly beat 120 robots. Route "queues" with two staff is reported, not judged.

Hand checks: (7, 7) to (7, 10) takes 3 moves; with (7, 9) failed it takes 19, round the block above. From (7, 8) there is then no way out. Four robots that fill a roundabout and each want to go halfway round turn at ticks 10 and 20 and are done at 26. One robot equals a job-by-job calculation, with and without failures.

# E68 — Clearing first on two-way roads
26, 38 and 51 robots, the density of W14's 40, 60 and 80, one charger per 4, W14's three routes and queue weight 5. Moving first against on site with the same staff: 18 comparisons, seeds 0–29. One person moving first against two on site: fixed routes, seeds 0–29, must be clearly better; route "queues", seeds 0–99, is a tie if the whole 95% interval lies within 3% of the output of two on site.

# E69 — What a failure costs on two-way roads
Two staff on site against no failures, same fleets. Output lost must be at least 5 times the share of time that robots are failed, waiting or in repair. Rules for E67–E69 are at the top of `experiments/w19_two_way.py`. Regenerate with `python3 -m experiments.w19_two_way`, about 8 minutes on four free cores.

# E70 — Planners and fleet size
Check: factory/benchmark.py runs our PIBT on random-32-32-10 (922 cells), 100 runs of 1,000 ticks for 100 to 400 robots, ties broken at random as in the paper. The map was read off Fig. 3 and the values off Fig. 4 of arXiv 2505.12623. Fleet size: three floors, PIBT, windowed A* and W9's rule, no failures, seeds 0–9, 7,200 ticks with 900 of warm-up. "Falls": the largest fleet is clearly below the best; "still rising": the largest is the best. Trials used seeds 1000–1005. Regenerate with `python3 -m experiments.w20_planners`.

# E71 — Move or repair, second model
factory/incident.py. Base: two-way floor with 108 side stops, 100 robots, 2 staff, PIBT, a failure per 50 operating hours, lognormal repairs with mean 10 minutes and equal standard deviation, closed zone of 1 cell, 2 minutes' walk, 1 minute to get hold, towed at half speed. Repairs of 1, 2, 5, 10, 20 and 40 minutes by zones of 0, 1 and 3 cells and the whole floor; then 20 single changes. Seeds 0–29, compared seed by seed with the same floor without failures. Claims A–D are at the top of `experiments/w21_move_or_repair.py`; they were written after trials on seeds 1000–1005. Regenerate with `python3 -m experiments.w21_move_or_repair`.

# E72 — Failures closer to measured ones
factory/site.py with a Faults: one small stop per 20 working hours (mean 5 minutes) and one hardware failure per 200 (mean 60), lognormal with standard deviation equal to the mean, clusters of 2 robots of one area on average (geometric, total rate unchanged), 2 minutes to reach the robot, gaps of 2 minutes. Old robots fail 1.2 times as often, links and areas are lost 0.1% of the time. W1: 20 hours, 8 to 20 people. W2: 20 to 80% in 60 minutes, half speed above. W16: 13 people and 240 chargers or 9 and 210, 48 hours; changes added one by one. Seeds 0–29; claims at the top of `experiments/w22_measured_faults.py`, written after trials on seeds 1000–1005. The first rows of the staff and model tables repeat W1 and W16 exactly. Regenerate with `python3 -m experiments.w22_measured_faults`.

# E73 — Checking updates when failures cluster
W22's failures, 13 people, 240 chargers, dual systems, 48 hours, 1% failed installs and rollbacks. U3, U5 to U8 as in W17; "U5, old rate" compares with a rate 1.4 times too low. U9 (`Plan` in factory/site.py): 100, 300, 500, then all but 30; a batch opens after 60 jobs per robot of the one before; anytime-valid logrank test with ratios 1.5 to 10, a fresh start every 2 hours, alpha 1%, robots at work of the same area and age group. Bugs: twice the failures; 5 times from 12 hours after installation; 20 times on 10% of robots; curves over 1.2 to 10 times and an onset of 0 to 24 hours with 3 times. Seeds 2000–2299 for good versions, twice the failures and clusters of 1, 2 and 5; 2000–2049 for the rest. Claims at the top of `experiments/w23_update_tests.py`, written after trials on seeds 1000–1099. Hand check of the test: tests/test_faults.py. Regenerate with `python3 -m experiments.w23_update_tests`.

# E75 — Jobs that are due
W21's base case with jobs that arrive at random at 2,500, 3,200 or 3,800 an hour, repairs of 10 or 40 minutes on average, three dispatch rules, on site or towed, seeds 0–29. Late: not done 15 minutes after arrival. Jobs from after the warm-up until 15 minutes before the end count. Claims at the top of `experiments/w24_deadlines.py`, written after trials on seeds 1000–1007. Regenerate with `python3 -m experiments.w24_deadlines`.

# E76 — Extra repair staff
W23's normal site and U9 with 13 people. Extra people (`Extra` in factory/site.py) start after a delay, take over the queue in its order and stay 8 hours. Called when the update stops or when 20, 40 or 80 robots wait; 13, 26 or 52 people; 30, 60 or 240 minutes. Late bugs with 5 and 3 times the failures from 12 hours, twice the failures from the start, and no bug. Seeds 4000–4099, and 4000–4299 for false calls at 40. Claims at the top of `experiments/w25_extra_staff.py`, written after trials on seeds 1000–1015. Regenerate with `python3 -m experiments.w25_extra_staff`.

# E77 — The floor and the 1,000-robot site joined
Curves: W21's floor with 80 robots, repairs of 10 minutes on average, 2 staff, a failure per 1 to 100 operating hours, seeds 0–29; output per working robot against robots standing, by half hour, for repair on site and towing. Checks: nine other settings with the same seeds. Site: W23's normal one, 13 people unless stated, no update, U5, U9 and U9 with 200 held back, with and without W25's help, seeds 4300–4399. Each area of 100 robots uses the curve for the robots standing in it; a towed robot is in the way until 4 minutes after someone is free. Claims at the top of `experiments/w26_joined.py`, written after trials on seeds 1000–1011. Regenerate with `python3 -m experiments.w26_joined`.

# E78–E82 — Five loose ends
E78: W23's normal site, 13 people, `leave` in factory/site.py on W22's curve, 150 to 270 chargers, seeds 4400–4429; U9 with a good version, one failing twice as often and a late bug, seeds 4400–4499. E79: `reached` in factory/benchmark.py, 100 to 400 robots, goals anywhere or not in the 7 dead-end cells, seeds 4500–4599. E80: W19's comparison on its floor and on `TURNS`, route "queues", seeds 4600–4699. E81: W12's one-way floor, route "queues", 60 to 150 robots, seeds 4700–4729. E82: W21's floor, one towing, two towing and two on site, seeds 4800–4859. Claims at the top of `experiments/w27_loose_ends.py`, written after trials on seeds 1000–1023. Regenerate with `python3 -m experiments.w27_loose_ends`.

# E83–E84 — Two last questions
E83: W12's model, route "queues", chargers for a quarter of the robots, on W9's floor, three floors of one-way roads with storage between them (`STREETS` in factory/twoway.py) and W19's floor, about one robot per 5 cells, seeds 4900–4999. E84: `throughput` and `as_published` in factory/benchmark.py, 100 to 400 robots, seeds 6000–6299, against values and bands measured in the paper's vector figure. Claims at the top of `experiments/w28_last_questions.py`, written after trials on seeds 1000–1019 and 5000–5299. Regenerate with `python3 -m experiments.w28_last_questions`.

# E85 — One version for the whole fleet
factory/switch.py: 1,000 robots in 10 fleets, 0.65 jobs per robot and minute with 15% more by day and less at night, 13 people, W22's failures, leaving the charger at 80%. A fleet stops for the server (15 minutes) and the install (10, or 2 if loaded beforehand); 3% then need a person for 7 minutes and 1% of installs fail. All fleets together or one after the other, from minute 300 (day) or 900 (night), with and without shared jobs; seven changes of the setting. Seeds 5000–5099, compared with the same seeds without an update. Claims at the top of `experiments/w29_one_version.py`, written after trials on seeds 1000–1005. Regenerate with `python3 -m experiments.w29_one_version`.
