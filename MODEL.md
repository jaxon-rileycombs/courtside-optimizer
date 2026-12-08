# Model, data dictionary, and decision scope

## V4 preservation

The formulation, optimizer/checker and V3 weight/rating functions are unchanged. Historical program data and opponent personnel are presentation context only. A separate presentation signature refreshes the scouting catalog without changing optimization data identity. `v4_verify.py` and the protected-file hash fixture certify unchanged V3 inputs, model files and numerical baseline. [V4 report](docs/V4_REPORT.md).


## V3 information layer (same optimization constraints)

V3 leaves the player-by-stint MILP and independent checker unchanged. Accepted season counts and an explicit coaching response change only the weight inputs `w_a`; optional coach-selected event proxies or scouting edits change rating inputs `r_ia`. Formula details and units are in [the V3 report](docs/V3_REPORT.md). Each scenario still uses `s_i = sum_a(w_a r_ia)/sum_a(w_a)` and the original objective/constraints below.

Season-response weights are `clip(1+n/(n+5)*(observed/reference-1),0.75,1.50)` for perimeter, interior, security and rebounding. The reference is the equal-team mean of other accepted opponents (excluding CU and the selected opponent), not the national population. Five prior games and the scaling bounds are declared coaching assumptions. The original one-game policy remains only as a labeled fallback. Current cumulative observations cannot support historical evaluation before their cutoff.

Balanced-versus-matchup analysis solves both complete models with otherwise identical inputs. Its contribution decomposition is `r_ia * (w_a/sum(w)-1/6)`. Actual minute differences appear only for matching saved inputs/data. Scenario boards retain common-reference rescoring and feasibility checks; own objectives with different weights are not directly ranked. The six sensitivity cases are deterministic one-factor-at-a-time re-solves; no robust/minimax objective or probability distribution is asserted. Returned next-five counts can reflect tied optimal schedules.


CU official-statistics mode is now the app default. The formulation below is shared by both modes. The fictional data description remains applicable to the demonstration only; see [DATA.md](DATA.md) for CU data, derived ratings, source dates, initial role hypotheses, and verified historical rotations.

## Decision and intended user

A coach selects a legal next five and plans substitutions over a short remaining-game horizon. The objective measures how well lineups fit explicit scouting priorities while accounting for scarce player minutes, fatigue proxies, and continuity. The coach can override the plan and record actual completed play before replanning.

## Fictional data and scales

Ten invented players represent creators, shooters, perimeter defenders, and interior players. Ratings deliberately create tradeoffs rather than one universally dominant five. Values are design assumptions with no empirical calibration.

All six ratings use 1–10: 1 = very limited relative ability, 5 = average in the fictional roster's competitive setting, 10 = exceptional. Higher is always preferable. These anchors are proposals for team review, not externally validated measurements.

| Field | Definition and units |
|---|---|
| shooting | Ability to provide shooting and spacing |
| creation | Ability to create a useful offensive opportunity |
| security | Ability to retain possession under pressure |
| perimeter | Ability to defend perimeter actions |
| interior | Ability to defend interior actions |
| rebounding | Ability to secure available rebounds |
| handler | 0/1 qualification to initiate offense |
| big | 0/1 qualification to cover interior responsibilities |
| available | 0/1 coaching availability flag |
| minutes_cap | Maximum total-game minutes, integer minutes |
| minutes_played | Actual completed total-game minutes, never inferred from a future plan |
| prior_run | Consecutive completed two-minute stints currently playing; zero if on bench |
| prior_rest | Consecutive completed two-minute stints currently resting; zero if on court |
| fouls | Actual fouls; five or more makes a player ineligible in this prototype |

`id` is unique and stable; names have no modeling effect. Qualifying shooters have shooting >=7. Role qualifications may overlap; one player can satisfy both coverage tests. Fictional rows contain no measured statistics. CU mode stores observed counts separately from the derived and subjective ratings.

## Scoring

For player i, attribute a, rating r_ia, nonnegative coaching weight w_a:

s_i = sum_a(w_a r_ia) / sum_a(w_a).

A lineup's scouting score is sum_i(s_i x_i), between 5 and 50. Equal weights form the manual Balanced baseline. Named-opponent Matchup response is documented below. The legacy reproducibility profiles are preserved: Pressure defense uses weights (1,2,3,1,1,1); interior scoring/rebounding uses (1,1,1,1,3,3); perimeter shooting uses (1,1,1,3,1,1); spacing response uses (3,2,1,1,1,1). Order: shooting, creation, security, perimeter, interior, rebounding. Profiles are strategic hypotheses, not estimated matchup effects.

Example: Alex's balanced rating is (8+9+8+6+2+3)/6 = 6.0. Against the pressure profile, it is (8+2*9+3*8+6+2+3)/9 = 61/9 = 6.778. The change expresses the coach's increased preference for creation and security.

## Single-lineup formulation

Binary x_i selects player i. Maximize sum_i(s_i x_i), subject to exactly five players, at least one handler, at least one interior-qualified player, and at least K qualified shooters. Selected players must be available, not fouled out, not excluded, eligible to play after required rest, below the maximum consecutive-playing limit, and have at least one stint of minutes remaining. All next-lineup locks must be selected.

Enumerating every five-player combination is an independent exact benchmark. With ten players there are only C(10,5)=252 combinations. The MILP's optimal objective must match the best feasible enumerated lineup; tied selections need not match exactly.

## Rotation formulation

Indices: players i and future stints t=0,...,T-1. Each stint lasts d=2 minutes. Binary x_it indicates on-court assignment. Binary e_it indicates entry and l_it indicates exit. Initial assignment x_i,-1 is the actual current-five indicator; at pregame all are zero.

Maximize d * sum_it(s_i x_it) - lambda * sum_it(e_it).

The entry sum includes the current-to-first-plan transition during a game. At pregame initial selection is excluded from the substitution penalty. Units are preference score-minutes; lambda is score-minutes per entering player. Defaults: T=8, d=2, lambda=1.5, max run L=3 stints, minimum rest R=1 stint, K=2 shooters.

For every t:

- sum_i x_it = 5.
- sum_i handler_i x_it >=1; sum_i big_i x_it >=1.
- sum_i 1[r_i,shooting>=7] x_it >=K.
- x_it=0 for unavailable, excluded, or fouled-out players.

For every player:

- d * sum_t x_it <= minutes_cap_i - minutes_played_i.
- x_i0=1 for each next-lineup lock.
- e_it-l_it = x_it-x_i,t-1; e_it+l_it <=1, with binary e/l. If the assignment changes 0→1 these force (e,l)=(1,0); 1→0 forces (0,1); unchanged forces (0,0). These two constraints replace six equivalent inequalities, preserving the feasible set and objective while reducing model size for a full regulation horizon.
- x_ik <=1-l_it for k=t,...,min(T-1,t+R-1).
- Every window of L+1 consecutive stints ending at future t contains at most L on-court assignments, including any carried current playing streak.
- If currently resting for b_i<R stints, force x_it=0 for t<R-b_i.

Streak history represents a continuous on-court or bench spell immediately before the planning boundary. Earlier history cannot affect these future constraints once a completed qualifying rest has occurred. Historical violations cannot be undone; a player already at or above the run limit must leave immediately.

The planning grid approximates legal substitution opportunities; no claim is made that substitutions can occur at arbitrary live-ball times. A shorter remaining interval than two minutes is outside this version's scope.

## Verification and interpretation

Only certified OPTIMAL solutions become recommendations. Infeasible models return a Gurobi irreducible inconsistent subsystem (IIS); an IIS identifies one conflict set and need not be the smallest or unique conflict. Other solver statuses produce no recommendation. License failures are shown explicitly.

An independent audit simulates run/rest streaks and checks horizon, five unique known players, coverage, availability/exclusions, locks, run/rest, individual minutes, total player-minutes, raw score, exact entrants and penalized objective. Checks explicitly raise errors even with Python optimization flags; they are not disabled assertions. Gurobi uses one thread, a 30-second limit and zero requested relative gap. Runtime, actual gap/bound and model dimensions are exported. Tests compare single-lineup objectives with enumeration and a seven-player/two-stint rotation with exhaustive plan enumeration. These checks verify the coded preference model, not the realism of its assumptions.

## Limitations and future work

Scores are additive; player-pair chemistry, opponent lineup interaction, uncertainty, and score/clock-dependent utility are not learned. Coaches can express game strategy through weights, restrictions, and remaining horizon; the app does not automatically infer a strategy from the score or opponent's five. Actual history requires manual, consistent entry. There are no guarantees of athletic health or superior game outcomes. Historical exposure from reconciled official logs is available as context. Predictive models, automatic feeds and staff review remain future work and must not be described as completed validation.

## Named-opponent response and valid comparisons

`matchup.py` derives security, perimeter and rebounding weight factors from, respectively, opponent steals per 40 game minutes, three-point attempt share, and offensive rebound percentage. Each factor is `clamp(opponent observation / mean of other eight opponent observations, 0.75, 1.50)`. Other weights remain 1. The normalized player score formula is unchanged. This is a bounded coaching-policy hypothesis, not a learned opponent effect; each observation covers one game against CU. All-neutral perimeter ratings cannot discriminate defensive player quality. Effective field-goal percentage is contextual only. Manual policies override these factors and make opponent selection contextual unless weights are edited.

Every saved scenario stores the full roster, configuration, matchup context, data-content hash, model version, result, benchmark and diagnostics. Fingerprints exclude the human display name but include every model/context input. Changed inputs withhold old recommendations. No optimization results are cached. Fact transformations use a data-content cache key.

`decision.comparison` requires identical candidate player IDs and time grid, recomputes both plans under the reference ratings/weights/penalty, and independently checks whether the candidate obeys the reference restrictions. A candidate infeasible under those restrictions is explicitly labeled; its common score cannot establish dominance. Different horizons/pools or uncertified results are not compared. Own objective values use each scenario's own preferences and may not be comparable.

The minutes-balancing benchmark chooses the feasible next five with least accumulated minutes, breaking ties by immediate score and IDs. Locks apply to its first stint only. It uses the same restrictions and is independently audited over the whole horizon. If it gets stuck, no full-plan improvement is reported.

## V2 direct-manipulation restrictions and ranking

The React workstation proposes constraints; Python remains authoritative. A court→bench operation adds a next-stint exclusion `x_i0=0`. Unlike a full-horizon exclusion or availability flag, this leaves later stints eligible. The Gurobi model, exact next-lineup enumeration, greedy benchmark and independent audit all implement this distinction. A manual five adds five next-stint locks while retaining existing restrictions; conflicts are returned, never silently relaxed. Spatial court coordinates do not enter the model.

Scenario ranking uses the common-reference calculation above and additionally partitions changed game conditions: player availability/fouls/actual minutes/run/rest, opponent, full-horizon exclusions, horizon/pool and data version must match to rank together. Reference-infeasible plans are also unranked. Policy changes to weights, entry cost or caps can be compared under fixed reference scoring and feasibility. Pareto labels use reference raw preference and entrant count with at least one strict improvement. Ranking against a benchmark is unavailable if that benchmark did not complete a feasible horizon. No shadow prices or basketball outcome effects are inferred.

The continuity explorer independently solves each specified entry cost with other inputs fixed. `v2_results.json` stores inputs, lineups, minutes, status, raw/penalized objectives, entrant accounting, diagnostics and common-reference evaluations for reproducibility. JSON canonicalization treats numerically equal integer/float representations as one configuration. Revision and event identifiers prevent stale or duplicate actions.

After a coach confirms an actual completed stint, its next-stint locks and sit-next exclusions are consumed. Full-horizon exclusions remain. Undo restores both the prior inputs and segment-completion flag; preview playback never commits actual history.
