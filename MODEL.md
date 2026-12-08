# Model, data dictionary, and decision scope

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

`id` is unique and stable; names have no modeling effect. Qualifying shooters have shooting >=7. Role qualifications may overlap; one player can satisfy both coverage tests. No measured statistics are included; future observed statistics must be stored separately from subjective ratings.

## Scoring

For player i, attribute a, rating r_ia, nonnegative coaching weight w_a:

s_i = sum_a(w_a r_ia) / sum_a(w_a).

A lineup's scouting score is sum_i(s_i x_i), between 5 and 50. Equal weights form the baseline. Pressure defense uses weights (1,2,3,1,1,1); interior scoring/rebounding uses (1,1,1,1,3,3); perimeter shooting uses (1,1,1,3,1,1); spacing response uses (3,2,1,1,1,1). Order: shooting, creation, security, perimeter, interior, rebounding. Profiles are strategic hypotheses, not estimated matchup effects.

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
- e_it >= x_it-x_i,t-1; e_it <= x_it; e_it <=1-x_i,t-1.
- l_it >= x_i,t-1-x_it; l_it <= x_i,t-1; l_it <=1-x_it.
- x_ik <=1-l_it for k=t,...,min(T-1,t+R-1).
- Every window of L+1 consecutive stints ending at future t contains at most L on-court assignments, including any carried current playing streak.
- If currently resting for b_i<R stints, force x_it=0 for t<R-b_i.

Streak history represents a continuous on-court or bench spell immediately before the planning boundary. Earlier history cannot affect these future constraints once a completed qualifying rest has occurred. Historical violations cannot be undone; a player already at or above the run limit must leave immediately.

The planning grid approximates legal substitution opportunities; no claim is made that substitutions can occur at arbitrary live-ball times. A shorter remaining interval than two minutes is outside this version's scope.

## Verification and interpretation

Only certified OPTIMAL solutions become recommendations. Infeasible models return a Gurobi irreducible inconsistent subsystem (IIS); an IIS identifies one conflict set and need not be the smallest or unique conflict. Other solver statuses produce no recommendation. License failures are shown explicitly.

An independent audit simulates run/rest streaks and checks five players, coverage, availability, locks, minutes, and total player-minutes. Tests compare single-lineup objectives with enumeration and a seven-player/two-stint rotation with exhaustive plan enumeration. These checks verify the coded preference model, not the realism of its assumptions.

## Limitations and future work

Scores are additive; player-pair chemistry, opponent lineup interaction, uncertainty, and score/clock-dependent utility are not learned. Coaches can express game strategy through weights, restrictions, and remaining horizon; the app does not automatically infer a strategy from the score or opponent's five. Actual history requires manual, consistent entry. There are no guarantees of athletic health or superior game outcomes. Historical data, predictive models, automatic feeds, and staff review remain future work and must not be described as completed validation.
