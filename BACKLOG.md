# First sprint
- [x] E01 FIFO baseline and deterministic tests
- [x] E02 Run seeds 0–29 for each staffing level. Report per-shift successes and mean wait, median and P95 across shifts. Preserve seed 42 reference.
- [x] E03 Add backlog at closing and per-incident P95. Hand-check a three-robot example.
- [x] E04 Compare 0% and 90% autonomous recovery. State time cost.
- [x] E05 Publish bilingual findings in repo with three plots and limitations.

# Second sprint — W2 charging demand
- [x] E06 Charging model with strategies A, B and C, hand-checked small cases and tests.
- [x] E07 Three strategies × 180, 210, 240 chargers × seeds 0–29, all robots starting full.
- [x] E08 Repeat E07 with random 20–100% starting charge.
- [x] E09 Publish bilingual charging findings in repo with plots and limitations.

# Third sprint — W3 workstation bottleneck
- [x] E10 Four-station closed line, hand-checked case, limit and exact queueing cross-checks.
- [x] E11 Capacity curve: 7 fleet sizes × 3 variation levels × seeds 0–29.
- [x] E12 Compare base, S2 +1 machine, S3 +1 machine and S2 10% faster.
- [x] E13 Publish bilingual bottleneck findings in repo with plots and limitations.

# Fourth sprint — W4 interactive calculator
- [x] E14 cli.py runs all three models with chosen parameters and seeds.
- [x] E15 JavaScript models give the same numbers as Python for the same seed.
- [x] E16 Offline single-file calculator with comparison, checked in a real browser.
- [x] E17 Bilingual usage notes and limitations.

# Fifth sprint — W5 OTA rollout
- [x] E18 OTA model with strategies A, B and C; no update must equal W1 exactly.
- [x] E19 Three strategies × three new versions, plus no update, 100 shifts each.
- [x] E20 First batch 10, 30, 100 × watching 60, 120 minutes; 2,000-seed check of the stop rule.
- [x] E21 Publish bilingual OTA findings in repo with plots and limitations.

W6 covers failed installs, failed rollbacks and lost connections; W7 regression test size; W8 simulation-to-robot gap and the test matrix.

# Sixth sprint — W6 recovery
- [x] E22 Recovery model with failed installs, failed rollbacks and lost links; without faults R1 equals W5.
- [x] E23 Three designs × three versions × three fault levels, 100 shifts each.
- [x] E24 One severe fault at a time.
- [x] E25 Publish bilingual recovery findings in repo with plots and limitations.

# Seventh sprint — W7 release testing
- [x] E26 Three release rules with exact formulas; T1 equals the W5 stop rule.
- [x] E27 Release curves for eight test lengths, a sequential rule and five versions.
- [x] E28 Combine release chances with W5 rollout losses.
- [x] E29 Publish bilingual release-testing findings in repo with plots and limitations.

# Eighth sprint — W8 simulation gap and test matrix
- [x] E30 Gap model and side-by-side rule; without a gap the simulated test equals W7.
- [x] E31 Effect of a site-wide bias and of undetectable failures on release chances.
- [x] E32 Side-by-side, real-robot and combined plans, with W5 rollout losses.
- [x] E33 Publish test matrix and bilingual findings in repo with plots and limitations.

# Ninth sprint — W9 multi-robot management
- [x] E34 Grid, dispatch and traffic model; without traffic it equals a separate event-driven model.
- [x] E35 Three dispatch rules at four loads.
- [x] E36 Fleet size from 5 to 150 robots, with and without deadlock release.
- [x] E37 Publish bilingual multi-robot findings in repo with plots and limitations.

# Plan for W10–W12 (approved with W9)
- W10 Interoperability: two vendors dispatching separately against one shared dispatcher. Only information sharing is modelled, not a real protocol.
- W11 Observability: reporting interval and lost data against detection time and false alarms.
- W12 Production readiness: combine the limits found so far into one reproducible case.

# Tenth sprint — W10 interoperability
- [x] E38 Two-vendor dispatch and deadlock model; with everything shared it equals W9.
- [x] E39 Three dispatch modes, three loads, three job splits and two dispatch rules.
- [x] E40 Shared or separate traffic data for 10 to 60 robots, with three help times.
- [x] E41 Publish bilingual interoperability findings in repo with plots and limitations.

# Eleventh sprint — W11 observability
- [x] E42 Report, loss and alarm model; perfect reports give the same alarms as the true state.
- [x] E43 Silent robots: detection delay and false alarms for reporting interval, misses and loss pattern.
- [x] E44 Jams on W10's floor: threshold, interval, loss, fleet size and help time.
- [x] E45 Publish bilingual observability findings in repo with plots and limitations.

# Twelfth sprint — W12 production readiness
- [x] E46 One floor with traffic, failures, staff and charging; equal to W9 with failures and charging off.
- [x] E47 Add the limits one at a time and compare with multiplying their separate effects.
- [x] E48 Grow a small site by whatever gains most, for both ways of clearing the road.
- [x] E49 Publish a reproducible case, bilingual findings and a W9–W12 summary.

# Thirteenth sprint — W13 summary
- [x] E50 Check three W12 conclusions against ten changed assumptions, with rules fixed first.
- [x] E51 One command that reruns every experiment and compares each file.
- [x] E52 Limitations in one place by likely direction, issue templates, clearer README.
- [x] E53 Bilingual report; tests check its main figures against the results.

# Open questions
- [x] Let robots plan around a blocked cell and repeat W12: the untested assumption most likely to change conclusions. Done in W14.
- [x] A second floor with two-way roads. Done in W19.
- [x] An established multi-robot path planner for comparison. Done in W20 and W21.
- [x] Join the floor and the 1,000-robot model, so that failed updates can block roads. Done in W26.
- [x] Failures and lost links that hit many robots at once. Done in W22 and W23.
- [ ] First independent reproduction and outside comments on the assumptions.

# Follow-up — W14 detours
- [x] E54 Routes around failed robots and queues; without failures "around" equals W12.
- [x] E55 Retest one person clearing first against two on site for three routes and fleet sizes.
- [x] E56 Split blocked time by cause.
- [x] E57 Bilingual findings; correct the report, W12 and the limitations.

# Fleet reliability simulator — W15 to W18
Question: how can 1,000 robots all get new software without interrupting production? "Without interrupting" means: no hour more than 2% below the same run without an update, 95% updated within 24 hours, and at most 2% of output lost when the new version fails twice as often.

- [x] E58 One model for 1,000 robots with seven scenarios that switch on and off.
- [x] E59 Identical to W1, W5 and W6 with the scenarios off.
- [x] E60 Each scenario alone agrees with a formula.
- [x] E61 Effect of each scenario alone, with nine more scenarios added.
- [x] E62 All scenarios together against the sum of their separate effects.
- [x] E63 Compare update strategies U1 to U7 against the three limits above.
- [x] E64 Does updating at the next charge bias the first batch when old robots charge more often?
- [x] E65 Interactive offline dashboard with the same numbers as Python.
- [x] E66 Bilingual report over W1 to W19, main figures tested.

# Follow-up — W19 second floor
- [x] E67 Fleet size on two-way roads: the peak remains.
- [x] E68 Clearing first on two-way roads: wins 18 of 18; W14's tie does not hold.
- [x] E69 A failure costs 15–35 times its down time with fixed routes.
- [x] Is it the cells with a single way out that break the tie? Mostly not. Done in W27.
- [x] Then why does moving first still win on two-way roads when robots avoid queues? Storage between the roads; the tie is special to a floor of crossings only. Done in W28.
- [x] Route "queues" above 80 robots on the one-way floor. Done in W27.

# Second version of the models — after reading the literature
Reasons and values: section 1 of the four docs/references/fulltext-*.md files.

- [x] E70 Floors: movement with and without following; stops in bays as well as on the road; PIBT and windowed cooperative A*; reproduce a published PIBT curve first. Fleets at 70 and 100% of each method's own peak: not done, because no peak was reached with following.
- [x] E71 Move first or repair on site: closed zone around people, tow trip on the road, failed moves, small stops and hardware failures. Find the break-even repair and moving times.
- [x] E72 1,000 robots: clustered failures, two failure types, repair times that vary, short link losses, faster charging. Repeat W1, W2 and W16.
- [x] E73 Updates: one cumulative test for the whole rollout, a 50% stage, a larger stratified control group, curves over many kinds of bad version. Repeat W17.
- [x] Why is our PIBT below the published curve at 400 robots? Dead ends bring everyone to a halt, which sets the mean (W27).
- [x] Why does ours halt a little earlier at 400 robots? No difference in the rules found; by the authors' rules the gap is within the margins (W28). Running their program would settle it.
- [x] One person towing against two repairing on site, in the second model. Done in W27.
- [x] Jobs with deadlines: what does avoiding closed stops cost then? Done in W24.
- [x] Failures of W22 and U9 in the dashboard.
- [x] Charging to 80% in the 1,000-robot model and the dashboard. Done in W27.
- [x] The floor of W26 in the dashboard.
- [x] Calling extra repair staff (W25) in the dashboard.
- [x] Extra repair staff during a rollback: how many, for how long? Done in W25.

# More scenarios — from W29
- [x] E85 The whole fleet must run one version: cost of the stop.
- [ ] Lifts and automatic doors between floors.
- [ ] Urgent security fixes: how fast, at what risk?
- [ ] Peaks: when to charge, update and repair around them.
- [ ] Months instead of two days: maintenance, battery ageing, spare parts.
