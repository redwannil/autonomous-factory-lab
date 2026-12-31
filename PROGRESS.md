# 2026-12-16
E01 completed locally. Four tests passed. Seed 42 output saved to baseline.csv. No real plant data. Next E02. Cloud runs require separate verification.

# 2026-12-23
E02–E05 completed on a review branch at the owner's request (four tasks in one go). 15 scenarios × seeds 0–29 = 450 synthetic shifts, saved in results/. Seed 42 output still matches baseline.csv, which was not edited. Assumptions: 90% recovery at 2 minutes per attempt, with 1, 5 and 10 minutes as sensitivity; nearest-rank percentiles; no backlog carried between shifts. Evidence: unit tests include the three-robot hand check and rerun seed 0 of every scenario against results/shifts.csv. Findings in FINDINGS.md. Next W2 charging demand; backlog has no open task yet.

# 2026-12-23 — W2
E06–E09 completed on a review branch; owner approved the strategies and assumptions first. 18 scenarios × seeds 0–29 = 540 synthetic shifts in results/w2_shifts.csv. W1 code results and baseline.csv unchanged. Evidence: hand-checked cases for A, B and C, a time and energy balance test, and a rerun of all 540 published shifts. Staggering wins only when robots start full together; with mixed charge it loses to A at 210 and 240 chargers. Findings in FINDINGS_W2.md. Next W3 workstation bottleneck.

# 2026-12-23 — W3
E10–E13 completed on a review branch; owner approved the assumptions first. 84 scenarios, 1,708 synthetic shifts in results/w3_shifts.csv (seeds 0–29; constant times run once). W1 and W2 results and baseline.csv unchanged. Evidence: hand-checked two-robot line, theoretical limit, Little's law, and a long exponential run within 2% of the exact queueing formula. Unit tests rerun every seventh published shift. Findings in FINDINGS_W3.md. Next W4 integrated interactive calculator, checked against the CLI.

# 2026-12-23 — W4
E14–E17 completed on a review branch; owner approved the design first. calculator.html runs offline with no dependencies; cli.py exposes the same parameters. All tested cases match Python exactly after rounding: baseline.csv, 117 published scenarios and 21 random parameter sets. Checked in Chromium from a local file: six page results against the printed cli.py command, invalid input, comparison, tab switching mid-run, 375 px width and dark mode. Other browsers not tested. Models, results/ and baseline.csv unchanged. Next W5–8 OTA simulation.

# 2026-12-24 — W5
E18–E21 completed on a review branch; owner approved the design first. 25 scenarios × seeds 0–99 = 2,500 shifts in results/w5_shifts.csv, plus 12,000 short runs of the stop rule. Clarified from the draft: C also checks after the full rollout. W1–W4 results and baseline.csv unchanged. Evidence: no update equals W1 exactly for six cases, hand-checked rollouts for B and C, and stop rates close to the Poisson estimate. Findings in FINDINGS_W5.md. Next W6 recovery.

# 2026-12-24 — W6
E22–E25 completed on a review branch; owner approved the design first. 54 scenarios × seeds 0–99 = 5,400 shifts in results/w6_shifts.csv. Without faults R1 equals W5 exactly. Fixed a latent double-count in ota.py found by that comparison; W5 results regenerate unchanged. Evidence: hand-checked failed install, failed rollback and lost link cases. R2 beats R1 clearly under severe faults except for the bad version; R3's advantage over R2 is not established for the worse version under combined faults. Findings in FINDINGS_W6.md. Next W7 regression test size.

# 2026-12-24 — W7
E26–E29 completed on a review branch; owner approved the design first. 85 rule and version combinations, 10,000 simulated flows per version, plus 1,100 rollout shifts. Evidence: all simulated release rates agree with exact values within four standard errors, T1 equals the W5 rule, T3 matches a step-by-step reference, and gated losses match results/w5_trials.csv. Unexpected: the 0.15% version loses more in the gated rollout than the 0.2% one, because it reached the whole fleet in 70 of 100 shifts against 14. Earlier results and baseline.csv unchanged. Findings in FINDINGS_W7.md. Next W8 simulation-to-robot gap and test matrix.

# 2026-12-24 — W8
E30–E33 completed on a review branch; owner approved the design first. 360 gap, version and plan combinations, 10,000 simulated flows each. Evidence: no-gap results equal W7, all release rates agree with exact values within four standard errors, side-by-side risk stays below 5% at every site scale tested. No data on real gaps exist here; sizes are chosen, not measured. Earlier results and baseline.csv unchanged. This closes W5–W8. Findings and test matrix in FINDINGS_W8.md. Next W9 multi-robot management.

# 2026-12-24 — W9
E34–E37 completed on a review branch; owner approved the W9–W12 split and the design first. 120 scenarios × seeds 0–29 = 3,600 shifts. Changed from the draft: added a deadlock release rule beside the approved record-only version, since the latter stops almost every busy fleet above 20 robots; added fleet sizes 5 and 15. Fixed before publishing: idle robots making way jumped to the wrong cell, found because light-load waits were too long; a test now checks that every move follows a road. Evidence: equal to a separate event-driven model without traffic for six cases, no shared cells in three traced runs. Earlier results and baseline.csv unchanged. Findings in FINDINGS_W9.md. Next W10 interoperability.

# 2026-12-24 — W10
E38–E41 completed on a review branch; owner approved the design first. 91 scenarios × seeds 0–29 = 2,730 shifts in results/w10_*; three of them appear in both files. fleet.py gained optional dispatch, help delay and log arguments; W9 results regenerate unchanged. Evidence: everything shared equals W9 exactly for six cases and the published waits, help that takes no time equals shared traffic, and a hand-checked mixed ring. The expectation that job data matters for small fleets and traffic data for large ones held. Findings in FINDINGS_W10.md. Next W11 observability.

# 2026-12-24 — W11
E42–E45 completed on a review branch; owner approved the design first. 144 silence settings and 46 jam scenarios × seeds 0–29 = 1,380 shifts. Changed from the draft: jam settings vary one at a time around a main grid instead of a full cross. Fixed before publishing: people staying beside queued robots made monitoring beat instant knowledge (D012); outages already under way at the start counted as false alarms, about 5% too many at worst; robots just done handling counted as blocked since their last move. The closest-pair search in fleet.py is faster and W9 and W10 regenerate identically. Evidence: false alarms and delays agree with exact formulas, perfect reports match the true state, instant knowledge matches W10. Findings in FINDINGS_W11.md. Next W12 production readiness.

# 2026-12-24 — W12
E46–E49 completed on a review branch; owner approved the design first. 124 scenarios × seeds 0–29 = 3,720 shifts. Changed from the draft: a step-by-step growth path replaces the full grid of robots, staff and chargers, and adding robots with chargers was included as an option (D013). Fixed before publishing: repaired robots could fail again at the same step; shifts started without the charger queue that too few chargers build up, which made robots look useful without chargers; the growth path stopped when its largest gain was unclear although smaller ones were clear. A test of that queue used too few seeds at first (6, now 40; one shift varies by 2.8 robots) with its tolerance unchanged. Evidence: equal to W9 with failures and charging off, equal to a job-by-job calculation for one robot. Earlier results and baseline.csv unchanged. This closes W9–W12. Findings in FINDINGS_W12.md. Next W13 summary.

# 2026-12-24 — W13
E50–E53 completed on a review branch; owner approved the design first. 11 assumption sets × 8 cases × seeds 0–29 = 2,640 shifts. All three W12 conclusions held in every set; the best fleet size moved from 80 to 100 robots with half the battery. plant.py gained optional handling, repair, walk and battery arguments; W12 regenerates identically. Evidence: `python3 reproduce.py` reran W1–W13 in 22 minutes on four cores with all 71 files and baseline.csv identical; tests check the report's main figures against the results. No external feedback or independent reproduction exists yet (no issues or comments on 2026-12-24). This completes the 90-day plan's experiments. Open questions are in BACKLOG.md.

# 2026-12-24 — Tidy-up
At the owner's request, files moved into docs/, factory/, experiments/ and tests/; experiments now run as `python3 -m experiments.wNN_name`. No model, seed or result changed. reliability.py, baseline.csv, cli.py, calculator.html and reproduce.py stay at the top level, so the commands in AGENTS.md still work. Old names are mapped in docs/README.md. Evidence: all 123 tests are found by `python3 -m unittest`, and `python3 reproduce.py` gives identical files.

# 2026-12-24 — W14 follow-up
E54–E57 completed on a review branch; owner approved the design first. 45 scenarios, seeds 0–29, and seeds 30–99 for the three unclear pairs = 1,770 shifts, plus 150 for tuning on seeds 1000–1009. Result: conditional. One person clearing first beats two on site with fixed routes and simple detours, and ties when robots also avoid queues. With equal staff clearing first won all 18 comparisons. Report, W12 findings and limitations corrected. Evidence: all 450 fixed-route shifts equal W12's, two separate planners agree on 400 random cases, blocked time by cause adds up exactly. baseline.csv unchanged. Findings in docs/findings/W14-detour.md.

# 2026-12-25 — W15
E58–E60 completed on a review branch; owner approved the design first. factory/site.py combines W1, W2, W5 and W6 for 1,000 robots with seven scenarios and update strategies U1–U5. 240 runs, seeds 0–29. Fixed before publishing: after the last check passed, places left in the final batch were dropped, so about 100 robots never got a good version under U4; a test covers it. Evidence: identical to W1, W5 and W6 for the same seeds with scenarios off, every robot-minute has exactly one state, all eight formulas agree, lost links match a minute-by-minute count for 30 seeds. Earlier results and baseline.csv unchanged. Findings in docs/findings/W15-site-model.md. The research question is not answered yet; next W16.

# 2026-12-25 — W16
E61–E62 completed. The owner asked for many scenarios and continuous work, so nine scenarios were added to the seven planned. 62 cases × seeds 0–29 = 1,860 runs, plus 210 for checks. Main result: with 12 people, scenarios that use the repair crew make each other worse; the rest overlap (corrected after review, see below). All 13 together cost 18.945% with ample staff against 13.303% when multiplied. Evidence: seven formulas agree; one first did not, because it ignored that robots with a hardware bug spend much time in repair, and the formula was corrected, not the model. W15 regenerates identically. baseline.csv unchanged. Findings in docs/findings/W16-scenarios.md. Next W17, update strategies.

# 2026-12-25 — W17
E63–E64 completed. 2,900 runs with seeds 0–49 and 2,100 with seeds 0–299. On a normal site U4 to U7 update 1,000 robots without interrupting production as defined beforehand; only U7 also contains a bug that appears after 12 hours. With all scenarios none qualifies. The expected bias from updating whoever charges first was not found; the false stops came from an outdated nominal failure rate. Evidence: the side-by-side rule checked by hand, published runs reproduce, W15 and W16 rows unchanged. Findings in docs/findings/W17-update-strategies.md.

From here on work runs in parallel at the owner's request: references, the dashboard, a second floor and an independent review of every week.

# 2026-12-25 — Dashboard and references
E65 completed: dashboard/index.html runs factory/site.py's model offline. Evidence: tests compare it with Python for every strategy, both systems and every scenario; 560 further random settings gave no difference. A single run is marked as such, and its hourly verdict can be "unclear" because hours are noisy. References for W1–W17 were added; all were seen only as search summaries.

# 2026-12-25 — Independent review and corrections
A separate reviewer went through W1–W17 and found 1 critical, 7 major and 16 minor problems, all shown by a run or a calculation. All were checked and all but three fixed.

- W16: the claim that problems sharing the crew multiply reverses with 8 people. A sweep over 8 to 20 people shows that they grow together only while spare capacity is being used up.
- W17: rerun with new seeds, 300 runs of the good version, the approved per-run limit, exact intervals and "unclear" verdicts. U4 to U7 go from "yes" to "unclear" on a normal site. The biased-first-batch guess goes from "wrong" to "open". U8, with 30 robots held back, added.
- W10: waits of an overloaded vendor marked as growing with run length. REPORT and W12: the 25% loss holds only without detours, about 7% with them.
- W1, W5, W8, W12, W15: intervals and wording. W6: two columns had the same name. CI now also runs on pull requests.

Not changed: "agrees" in W15 and W16 still means within twice the 95% margin, now with a note on weak checks; most tests on published rows still compare the code with its own output; the owner's address in old commits is for the owner to decide.

# 2026-12-25 — W19
E67–E69 completed. Second floor with two-way roads (factory/twoway.py, 256 road cells). 3,390 shifts, seeds 0–29, and 0–99 for the tie; layout and rules tried out on seeds 1000 and up only. A, B, C1 and D hold; C2, the tie when robots avoid queues, does not (one person moving first +3.3, +4.9 and +7.1%). At 26 robots that gain only just passes the 3% limit. Evidence: the full run was made twice and all jobs, blocked and down times were identical; the second run skipped finding causes where they are not used, which only saves time. Earlier results and baseline.csv unchanged. Findings in docs/findings/W19-two-way.md.

# 2026-12-25 — E66
REPORT.md now covers W1 to W19: the answer on updating 1,000 robots, six conclusions, which of them held under changed assumptions, detours and a second floor, what was overturned, and what is not new. Its main figures are checked against the results by tests/test_report.py. No external feedback exists yet.

# 2026-12-25 — Literature
8,251 works in 20 topics were collected from OpenAlex; of the 20 most cited in each topic we cited 0 to 6. The main papers were then read in full from open copies; each note says what was read. Consequences: conditions added to the claims on fleet size, clearing first, failure costs, W16 and W17, and a second version of the models planned in BACKLOG.md. No published result was changed. Patents were searched only in part.

# 2026-12-27 — W20 and W21, second models
E70–E71 completed. The owner asked for the second version after the literature and patent survey. PIBT matches a published curve within 2% up to 300 robots and is 14% low at 400, cause unknown; the check exposed a missing rule against changing places, which cannot occur on our one-way lanes. With following, no fleet peak up to about 50 robots per 100 cells; without, 8–15. W21: 4,200 shifts, seeds 0–29; claims A–D hold. Avoiding closed stops gains 13.0%, towing afterwards 1.5%; towing is about equal up to 2 minutes of repair and better from 5. Trials on seeds 1000–1005 first showed losses near 20%; four modelling faults were found and fixed before the published run (listed in W21). Correction notes added to W12, W14, W19 and REPORT. Open: the 400-robot gap, one person towing against two on site, jobs with deadlines.

# 2026-12-27 — W22, failures closer to measured ones
E72 completed; the owner chose to do it before the article. Seeds 0–29, claims A–E hold. With two kinds of failure, clusters of 2 and 2 minutes to reach a robot, 12 people leave a median wait of 8.8 minutes instead of 0.9; the 2 minutes matter most. Leaving the charger at 80%, 180 chargers beat 240 at 100%. W16's problems still grow together, but all 13 cost 9.4% instead of 19%, mainly because old robots now fail 1.2 instead of 3 times as often. The new failures are off by default: tests show that W1, W15 to W17 and the dashboard are unchanged. Values rest on thin data; cluster size and repair times are assumptions. Open: W17 (E73) and the dashboard with these failures.

# 2026-12-28 — W23, checking updates when failures cluster
E73 completed. Claims A, B, C and E hold, D does not. With clusters of 5, W17's U7 stops 57% of good versions and U5 20%, the new U9 1%. With a correct nominal rate the simple U5 still beats U9 at a version failing twice as often (0.3% against 2.2% lost). A bug that starts after 12 hours is not contained by any test with 30 robots held back; holding 400 brings the loss from 20.8% to 0.9%. We first explained the slow stop by the swamped crew; a check with more staff showed that detection takes as long, and that the crew explains the size of the loss instead. Two statements in the literature notes were corrected (50 held back; the simple calculation). W17's limit 1 is dominated by noise with varied repairs. Second versions E70–E73 are now complete.

# 2026-12-29 — W24 and the dashboard
E75 completed: jobs that cannot be swapped for others. Claims A, C and D hold, B is unclear. At 3,200 jobs an hour, sending robots to closed stops makes 17.5% of jobs late, waiting with at most 4 robots per stop 0.7%. Towing still removes 24 points when it is busiest and repairs take 40 minutes, so W21's small gain from towing holds only for short repairs. Trials exposed idle robots that filled the stops; they now give way. The published rows of W21 checked are unchanged.

Dashboard: W22's failures and U9 added, now the default; Node and Python agree on every run in the tests, 32 new ones included. The verdict on single hours called a harmless update an interruption in 10 of 160 runs, 9 of them on the site with all scenarios and the new failures; the margin for chance was doubled, which leaves 1, and everyone-at-once is still caught in 152 of 160. Backlog items already done were ticked.

# 2026-12-29 — W25, extra repair staff
E76 completed. Claims A, B, D and E hold, C does not. Calling 26 people when 40 robots wait for repair cuts the loss from a late bug from 20.8% to 2.0%; calling when the update stops leaves 18.1%. Without a bug the threshold of 40 still calls in 8% of runs, above the 5% set beforehand; 80 did not call in 100 runs and costs 0.5% more. The site model can now plan its repair queue again when people come or go; off by default, and all earlier tests pass. PIBT: with 160 new seeds the gap at 400 robots is 8% instead of 14%, and the tie-breaker is not the reason.

# 2026-12-29 — W26, the two models joined
E77 completed; claims A–E hold. The floor model is measured once and its curves go into the 1,000-robot model. Nine settings not used for the curves are predicted within 1.3 percentage points on average, 5.2 at most. A first set of curves from robots that never move again was too hopeful and was dropped. With the floor, a late bug costs 27.9% instead of 19.8%, blocked roads cost 4.7% a day with repair on site and 1.0% with towing, and help plus 200 robots held back keep the late bug at 2.1%. Reruns of W15, W20, W21, W22 and W25 gave identical files.

# 2026-12-29 — W27, loose ends
E78–E82 completed; claims A–E hold. At 1,000 robots, 180 chargers with robots leaving at 80% do 2.7% more than 240 at 100%. The PIBT gap at 400 robots comes mostly from a halt caused by 7 dead-end cells of the public map; about 11% remains unexplained. The authors' program was read but not run, so that their figures contain the same halts is an inference. W19's guess about cells with a single way out was mostly wrong. One person towing matches two on site in the second model. The dashboard can now charge to 80%; Node and Python agree on every run in the tests. All new options are off by default.

# 2026-12-29 — Blocked roads in the dashboard
The dashboard can now use W26's curves for robots that stop on the floor, repaired there or towed first; off by default. The curves are ON_SITE and TOW in factory/site.py, tested against results/w26_curves.csv. Node and Python agree on every run in the tests, 18 new ones included. Single hours are noisier with blocking: with the old margin a good version was called an interruption in 6 of 160 runs on the normal site (seeds 5000-5079, both ways of clearing), with 2.5 times in 2, and U1 is still caught in 149. On 80 fresh runs (seeds 5100-5139): 1, and 65 of 80. With all scenarios it is 8 of 160 and U1 is mostly "unclear".

# 2026-12-30 — W28 and extra staff in the dashboard
E83–E84 completed; claims A and B hold. W14's tie between one person moving first and two on site is special to a floor where every cell is a crossing; with storage between the roads, one moving first does 6.9 to 9.9% more. Trials ruled out the load of the single person and the number of parallel roads as reasons. For PIBT no difference in the rules was found; by the authors' rules our mean at 400 robots is within the margins of the paper's, though all our runs together are still about 9% low. The authors' program was read, not run.

Dashboard: W25's extra repair staff, called when 40 robots wait or when the update stops; off by default, not together with half the crew at night. The site without an update is compared without extra staff. Node and Python agree on every run in the tests, 12 new ones included. What is left in the public backlog is an independent reproduction, which needs someone else.

# 2026-12-31 — W29 and two corrections to the report
E85 completed; claims B, C, D and E hold, A does not (0.18% of jobs undone with 7 people, above the 0.1% set beforehand). When a fleet must run one version, stopping delays jobs rather than losing them. Off-peak, loading beforehand and sharing jobs between fleets are what help; fleet by fleet without sharing cuts late jobs by only 3%, and with long stops it runs into the day and is worse. How to judge the new version is not covered.

REPORT.md: the heading of conclusion 5 seemed to contradict conclusion 3 on dispatch, and the opening table did not say that its figures come from the older failure model. Both are clarified; no figure changed.
