# Objective, roster and functional review — December 10, 2026

The preference objective grew because the workstation changed from a short study window to a full regulation plan. First/Second half now preview portions of that full plan: they do not independently optimize or display a half-only objective. A larger total does not mean better basketball performance.

## Independent arithmetic

All cases below use the same frozen CU ratings, CSU policy, two-minute stints and entry cost 1.5. The first three use the original nine-player study pool; the last uses the newly requested all-14 pool. Initial actual minutes are zero.

| Candidates | Future game minutes | Player-minutes | Raw preference | Entries | Entry cost | Objective |
|---:|---:|---:|---:|---:|---:|---:|
| 9 | 16 | 80 | 455.476139 | 11 | 16.5 | 438.976139 |
| 9 | 20 | 100 | 571.726213 | 15 | 22.5 | 549.226213 |
| 9 | 40 | 200 | 1138.677410 | 31 | 46.5 | 1092.177410 |
| 14 | 40 | 200 | 1161.547964 | 31 | 46.5 | 1115.047964 |

For each player, s_i=sum_a(w_a r_ia)/sum_a(w_a). The objective is J=2 sum_(i,t)(s_i x_it)−1.5 sum_(i,t)e_it. For the new default: 1161.547964−1.5(31)=1115.047964. Initial pregame selection is not counted as entry; genuine in-game entry from carried history is counted.

The 40-minute nine-player objective is 1.988575 times the standalone 20-minute objective, and 2.488011 times the 16-minute objective. It is not exactly proportional: the full game jointly enforces total caps, continuous runs, rest and transitions. Two separately optimized halves cannot simply be added as a valid full-game rotation. Whole-plan objective per game minute is 27.4360 (16), 27.4613 (20), and 27.3044 (40), illustrating why the total alone is not a quality comparison. These descriptive averages are not a replacement for common-reference evaluation.

Benchmark gains are computed against the feasible benchmark for the same inputs. Nine-player study16 gain: 31.212870 / 407.763269 = 7.654655%. Nine-player full40 gain: 87.758346 / 1004.419063 = 8.737224%. New all14 full40 gain: 100.606276 / 1014.441688 = 9.917404% (rounding only). This measures the stated preference objective, not predicted points or wins. Different horizons and player pools remain excluded from like-for-like Strategy ranking.

## Findings and narrowly scoped fixes

| Finding | Before | After |
|---|---|---|
| Score scope | “Preference objective” could be mistaken for the currently previewed half. | Label explicitly states “Plan objective · 40 min” (or actual displayed horizon), with a whole-plan note during half playback. No score formula changes. |
| Foul-out presentation | A real solve assigned a five-foul Sanders zero minutes, but he remained in “Available bench” with Require next enabled. | FOULED OUT badge and restricted listing; excluded from available bench; Require next disabled. The solver's correct existing foul eligibility rule is unchanged. |
| Roster switching after play | A live nine→14 switch reset Hargress actual minutes from 2 to 0 while the clock stayed at 2. | Shared players retain actual minutes/run/rest, fouls, coach ratings, caps and restrictions. Removing recorded players or a next-stint lock is blocked. Unused/unlocked players can be removed; irrelevant exclusions/sit-next requests are filtered. |
| Requested roster default | Startup/reset used the nine-player study pool. | Startup/reset use all14 published players, full40 regulation. The original study inputs and fixtures remain unchanged; nine-player filtering remains available. |

Local browser verification after fixes: 14-player startup objective1115.05, 840 binaries/1214 constraints, zero gap; record2 minutes, expand9→14 and retain Hargress2 actual; re-solve remaining38 for190 future player-minutes; reject removal of locked Chase Hill; reset to14/full40; show five-foul Sanders as fouled out with no available-bench entry and disabled Require next. No application console errors were observed.

## Verification coverage

- All59 Python tests and21 frontend tests pass on the revised code.
- The reusable mathematical audit freshly solved35 rotation cases plus their immediate-lineup models: objective weights, defense assumptions, availability, caps, run/rest, qualifications, continuity, horizons, locks/sit-next, foul-outs, infeasibility and all supported opponent policies. Independent objective/constraint checks pass. Audit-injected invalid weights, time-limit status and license errors do not become valid recommendations.
- Exhaustive enumeration of216 small rotation sequences matches the Gurobi optimum.
- Fresh16/20/40 solves independently recompute normalized ratings, raw value, entries, minute totals and penalized objectives. The all14/full40 model is separately solved and checked. Shared nine-player ratings remain unchanged.
- Live pre-fix Strategy generation with a fouled-out player yielded8 eligible reference options and retained identical IDs on a repeat run; infeasible cases stayed unranked. Actual recording advanced0→2 minutes and undo restored0. Earlier half-playback, opponent, continuity, sensitivity and pending-input acceptance evidence is reused where the related code is unchanged.
- The source model, independent checker, coefficient policy, frozen data and original experiment outputs match the accepted checkpoint. No data acquisition or mathematical extension was added.

Detailed numerical evidence: `audit/objective/review.json`; test logs in the same directory. `tools/audit_final.py` reproduces the mathematical audit. These checks are evidence for the exercised cases, not a claim that every possible input/device combination has been proven correct.

## Highest-value improvements to consider

1. **Review limited-evidence player inputs first.** The all14 optimum assigns Chase Hill28 minutes (2 observed season minutes), Rider Portela28 (5 observed), and Nick Randall24 (2 observed). Those80 combined minutes are mathematically valid under the hypothetical32-minute caps and supplied ratings, but sparse observations/prior-driven ratings do not establish those workloads or comparative ability. Obtain coaching assessments of ratings, roles, availability and caps. No unsupported adjustment was silently imposed; the requested14-player default is retained and limited samples are flagged.
2. **Improve individual defensive evidence.** Neutral5/5 defensive ratings cannot distinguish defenders. Team tendencies and steals/blocks do not establish individual matchup effectiveness. Film-based assessments would be more valuable than adding new mathematical complexity.
3. **Use a stronger managerial comparison where available.** The balanced-minutes benchmark is feasible and reproducible, but is not a validated coach's rotation. Larger gains after adding low-minute players should not be sold as improved basketball performance.
4. **Keep preview and actual state distinct.** The new score-duration label addresses this report's confusion. Actual recording remains explicit; two-minute boundaries, no overtime, no added halftime rest and session-scoped history remain disclosed limits. Persisted coaching plans could be future work, outside this submission iteration.

Soft workload exceptions, nonlinear fatigue, chemistry and predictive win models remain unimplemented. The new defaults change the decision inputs, not the accepted formulation.
