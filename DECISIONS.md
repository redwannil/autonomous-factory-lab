# D001
Python standard library and a finite fleet priority queue keep the reference runnable offline. No dependency installation. Hold service time constant to isolate staffing effects.

# D002
Plots are hand-written SVG from the standard library, keeping D001's no-dependency rule. Autonomous recovery draws from a separate random stream, so the E01 reference is unchanged.

# D003
Charging lives in its own module and excludes failures, isolating charger effects from W1 staffing. Time is continuous and charging linear. Closing charge is always reported beside work done, because a strategy can look productive by draining batteries.
