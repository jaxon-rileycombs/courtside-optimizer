# Proposed workload alternatives — not implemented

These alternatives respond to MSBC 5680 practice Q2(d) and Q2(e–g). Separate authorization is required before any enters production. Current caps remain hard. None of the alternatives represents validated fatigue, injury risk or medical advice.

Let x_it be the existing binary selection, d=2 minutes, a_i actual played minutes, P_i a coach's preferred total-game limit and H_i an independent hard maximum, with 0 ≤ a_i ≤ H_i ≤ 40 and 0 ≤ P_i ≤ H_i. Let total m_i = a_i + d sum_t x_it. The current objective J is in preference score-minutes. All current eligibility, rest and role constraints remain.

## A. Fixed cost for an exception

Add binary z_i. Impose m_i ≤ H_i and m_i ≤ P_i + B_i z_i, where B_i=H_i−P_i is a valid tight bound. Maximize J−sum_i k_i z_i, k_i>0. k_i is preference score-minutes per player exception, not per minute. Positive penalty sets z_i=0 when no exception is needed, provided it has no other role. Example: preferred 28 minutes and hard maximum 32 permits up to four exceptional minutes at one fixed coaching cost. Once paid, that fixed cost does not discourage the second or fourth excess minute.

If a_i>P_i, the exception has already occurred. Record z_i=1; its penalty is sunk and constant for all remaining decisions. Do not charge the same fixed exception again on each replan. If H_i=P_i, B_i=0 and the limit stays hard. Never set H_i above a non-negotiable restriction to make a plan feasible.

## B. Constant penalty per excess minute

Add continuous e_i≥0, e_i≥m_i−P_i and e_i≤H_i−P_i; retain m_i≤H_i. Maximize J−sum_i r_i e_i with r_i>0 in preference score-minutes per excess minute. At an optimum e_i=max(0,m_i−P_i). This prices each excess minute equally; it does not require a binary exception. The two-minute grid still makes selected future minutes discrete. For consistent reoptimization, subtract sunk excess max(0,a_i−P_i) when reporting future costs; that is an objective constant and does not alter the remaining decision.

## C. Increasing marginal workload penalty

Represent excess as e_i=sum_k u_ik, with 0≤u_ik≤b_ik, sum_k b_ik=H_i−P_i, and e_i≥m_i−P_i. Maximize J−sum_ik r_ik u_ik with 0<r_i1<r_i2<… . In this separable increasing-cost minimization term, the optimizer fills cheaper bands first without extra sequencing binaries, assuming the band variables have no other role. This differs from the decreasing-rate trap in practice Q2(f). Example: the first two minutes above 28 carry a lower preference cost than the next two, with hard maximum 32. Breakpoints and slopes must be coach-specified; no physiological calibration is claimed.

## Requirements before implementation

- Collect P_i, H_i, penalty type/units and approved penalty values. Validate actual history and exceptional use already incurred. Specify whether a preferred cap is a full-game target or future-window target; never silently switch units.
- Extend input validation, saved-run schemas, fingerprints and experiment deduplication. Preserve old records and default hard-cap semantics. Treat changed independent hard maxima as changed feasible conditions in comparison.
- Extend the independent checker to verify hard bounds, linking, exception activation or exact excess and band costs. Recompute the complete objective independently. Report raw preference, entry cost and workload cost separately.
- Common-reference evaluation must apply the reference's preferred cap, hard maximum and penalty to candidate minutes, recomputing reference exceptions/excess rather than using the candidate's auxiliary values. Enforce reference feasibility. The benchmark must use those same reference rules; old objectives cannot be compared to new penalized objectives without re-evaluation.
- Verify below/at/above preference, at/beyond hard maximum, P=H, actual already above P, odd preferred caps with the two-minute grid, zero/invalid penalties, infeasibility, repeated replan/undo and monotonic penalty sensitivity. Small enumerated cases must match Gurobi exactly. Specify handling of uncertified auxiliaries and ensure reports do not call a soft preference a medical limit.

## Other future methods

Lineup interactions require sufficient observed possessions, regularization and chronological validation. A substitution network may describe observed rotations; it does not by itself validate optimized assignments. A flow-based reformulation, column generation or nonlinear fatigue model is unnecessary for the current roster/horizon and is not implemented. Individual defensive assignments require verified matchup observations rather than team rates or invented ratings.
