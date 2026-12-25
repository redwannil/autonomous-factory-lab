# D001
Python standard library and a finite fleet priority queue keep the reference runnable offline. No dependency installation. Hold service time constant to isolate staffing effects.

# D002
Plots are hand-written SVG from the standard library, keeping D001's no-dependency rule. Autonomous recovery draws from a separate random stream, so the E01 reference is unchanged.

# D003
Charging lives in its own module and excludes failures, isolating charger effects from W1 staffing. Time is continuous and charging linear. Closing charge is always reported beside work done, because a strategy can look productive by draining batteries.

# D004
The W3 line is a closed loop of robots, so throughput is studied against fleet size. Exponential processing is included because it has an exact product-form solution to check the simulator against, not because real stations behave that way.

# D005
calculator.html reimplements the models and Python's random generator in JavaScript, because an offline page cannot run Python. Parity is enforced by tests, so any model change must be made in both places. The three models stay side by side: their fleets and assumptions differ, so multiplying their results would be unfounded. Node.js is needed only for the parity tests; they are skipped without it, but fail in CI.

# D006
The OTA model extends W1 rather than starting afresh, and must reproduce it exactly when nothing is updated. C also checks after the final, full-fleet batch, so results separate stops before and after full rollout. The calculator does not include OTA yet; that waits until W8.

# D007
Recovery is a separate module that must equal ota.py when nothing fails, giving two independent implementations to check against each other. That comparison exposed a latent ota.py defect: a robot whose install was cancelled while it queued for repair could be counted twice. It is fixed and tested; none of the 1,200 published W5 shifts that could roll back triggered it, and W5 results are unchanged.

# D008
Release rules are computed exactly as well as simulated: binomial sums for T1 and T2, and a test-by-test recursion for T3. Expected losses use the exact release chances, so their only sampling error comes from the 100 rollout shifts. No prior mix of versions is assumed; results are reported per version.

# D009
The test matrix holds only numbers computed in W5–W8; untested pairs are marked, never estimated. Two measures are used because the defences act differently: chance of blocking for tests before release, share of loss avoided for gated rollout and dual systems. Grades: strong from 80%, partial from 20%, otherwise weak. These cut-offs are a chosen convention.

# D010
Deadlocks are recorded and end the run, as approved. Because that stops almost every busy fleet above 20 robots, fleet size is also run with a release rule: a controller moves each closed ring of blocked robots on by one cell at the same time. It was chosen because one-way roads make it always possible and it adds no routing choices. Both versions are published.

# D011
Interoperability is split into two kinds of information, jobs and traffic, so that each can be valued alone. No real protocol or vendor is modelled or judged. A ring with robots of both vendors, which neither can clear without traffic data, waits for a person instead of ending the run as in W9; idle robots still make way for the other vendor, so the cost shown is that of deadlocks only.

# D012
A person sent to a jam alarm leaves once that ring is gone, and everyone else called to it leaves too; robots still standing are watched afresh. Letting people stay beside every queued robot made late detection look better than instant knowledge, because help was then always on site.

# D013
No prices. W12 reports jobs gained per added robot, person or charger, so any real cost can be applied to them. A step adds 10 robots, 1 person, 2 chargers, or 10 robots with 2 chargers. The last was added after the approved draft: once chargers are the limit, robots alone and chargers alone both gain almost nothing, which hid that they help together.

# D014
The rules for "holds", "unclear" and "no" in W13 were written into robustness_experiments.py before any result was seen. Only W12's conclusions were checked, since they combine the earlier limits. The report says so, and says that external feedback is absent rather than leaving it out.

# D015
W14 weakened a published conclusion: one person clearing the road first beats two repairing on site only while robots ignore traffic. W12's figures stay, with a note at the claim, and the report now says "worth about one extra person". The weight of a queue was tuned in favour of on-site repair, on seeds used nowhere else, so that the test is strict.

# D016
The 1,000-robot simulator stays in this repository, because it reuses and is checked against W1, W2, W5 and W6. It has no map: W12's floor is full at about 80 robots. New update methods that might be patented do not belong in this public repository.

# D017
A robot that loses its connection works on for 15 minutes and then stops. In W6 it kept working, because only updates mattered there; here lost output counts too. W6's other rules are unchanged.

# D018
On 2026-12-25 the owner asked for work to continue without a question at each step, for enough scenarios to be built first, and for Claude to merge the pull requests. W16 therefore grew from seven to sixteen scenarios without a separate draft. Defaults chosen this way are listed in the findings.

# D019
W17 adds two strategies to the approved five: U6 compares with robots still on the old version, U7 also keeps checking after the rollout. Trying out U1 to U5 showed that a nominal failure rate stops most good versions on a site whose robots really fail more often, and that a late bug passes every check that ends with the rollout. Both are known practice for web services.

# D020
W17's first version averaged the hourly limit over runs without saying that the approved limit was per run. The approved one is now the rule and the average has its own column. Verdicts are "unclear" when the 95% interval reaches the limit. U8, a group held back on the old version, was added because comparing with the time before the update stops good versions when conditions change; it is known practice.

# D021
The second floor uses separate lanes and one-way turning places, not cells open to all four sides. Reason: robots in one lane cannot swap places, so open cells would need an extra rule for head-on pairs, and that rule would decide the results. `size` in fleet.py, plant.py and detour.py may now be TWO_WAY; whole numbers give the old floor unchanged.

# D022
Literature before simulation, at the owner's request. A planned comparison with established planners (first design in commit da16374) was not run: full texts showed that its fleet sizes, stops on the road and handling of goals held by failed robots would have favoured one side. The two planners stay in factory/planners.py with their tests; they are used by no published result yet.
