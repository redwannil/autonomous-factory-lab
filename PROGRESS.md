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
