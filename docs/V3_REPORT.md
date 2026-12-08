# V3 opponent and player intelligence

## Outcome

The audit preceded analytical changes; see [availability audit, URLs and blocked-source options](V3_DATA_AUDIT.md). The new credential-free pipeline accepts 12 team profiles, 170 team-player rows and 115 team-game records as of December 7, 2026. Counts reconcile internally, game histories reconcile to cumulative totals, and official/ESPN common counts agree. Providence's 612-versus-613 FGA conflict is quarantined. The three upcoming opponents are Central Arkansas (Dec 12), Cal Poly (Dec 15) and Purdue (Dec 19). Later upcoming opponents can be added to the source registry after the same audit; the complete remaining schedule was not imported.

The V2 React court, pointer dragging, timeline, portrait profiles, scenario lifecycle/ranking, continuity explorer and Gurobi model are preserved. The optional new data layer and UI add:

- Season team/opponent counts, twelve descriptive metrics, individual opponent personnel and game histories.
- Three-game pooled eFG, scoring and margin context, with small-sample cautions.
- An evidence table connecting opponent observation, the explicit peer panel, coaching response and bounded weight.
- Per-player coefficient contributions and actual balanced-versus-matchup paired solves, retaining complete inputs and audits.
- A scouting editor with coach notes, source labels and optional event proxies. Neutral defensive ratings remain the default.
- Ten actual strategy candidates, including perimeter and interior protection, and a separate six-scenario sensitivity experiment.

## Analytical definitions

Let `P = [(FGA-ORB+TO+0.475*FTA)_team + (FGA-ORB+TO+0.475*FTA)_opponents]/2`. The coefficient 0.475 is a declared college-box-score approximation, not a fitted possession count. Offense/defense are points scored/allowed per 100 `P`; pace is `P * 200 / team_player_minutes`, including overtime. eFG = `(FGM+0.5*3PM)/FGA`; 3PA share = `3PA/FGA`; 2P% uses `(FGM-3PM)/(FGA-3PA)`; ORB% = `ORB/(ORB+opponent DRB)`; DRB% = `DRB/(DRB+opponent ORB)`; TO rates use `P`; FTr = `FTA/FGA`. Percentages multiply fractions by 100. A zero denominator is missing, never a fabricated zero. These are unadjusted descriptions, not opponent-adjusted efficiency or predicted outcomes.

For each accepted opponent, compare four tendencies to the **equal-team mean of the ten other accepted opponents**, excluding Colorado and the selected team. There are eleven accepted opponents overall; Providence is not in that panel. Three-point attempt share informs perimeter priority; its complementary two-point share informs interior priority; forced turnover percentage informs ball security; offensive rebound share informs rebounding. The explicit response is `clamp(1 + n/(n+5) * (observed/reference - 1), 0.75, 1.50)`. The five-game prior, equal-team reference and bounds are coaching-policy assumptions. They are not estimated tactical effects. Above/below classifications mean at least 10% relative to the mean; otherwise near. Shooting/creation remain 1. Custom coaching weights override this policy.

The fallback retains V2's separately labeled one-game rule. Cumulative December data is used only for prospective hypothetical planning as of the displayed cutoff, never a leakage-free replay of a November decision. CU player-rating facts remain the same verified nine-game snapshot through December 5.

## Scouting and defense

Four statistical rating transforms and all hard constraints remain unchanged. The editor distinguishes immutable counts, derived ratings, neutral assumptions, coach edits and coach-selected event proxies. Notes and source labels travel with scenario inputs. Restore source ratings recovers the original four derived and two neutral values for the selected CU player.

For event `X`, `adjusted X40 = 40*(X+100*pooled_X40/40)/(minutes+100)`. Optional perimeter event rating = `clip(1+9*STL40/4)`; optional interior event rating = `clip(1+9*(0.7*BLK40/4+0.3*DRB40/10))`, with limits 1–10. Scaling constants and mixtures are subjective preferences. Public boxes omit containment, rotations, contest quality and assignments. These proxies are not complete defensive skill and are never silently enabled.

## Executed numerical findings

`v3_results.json` contains 33 actual scenario bundles: V2 recovery, V3 CSU, 12 opponent balanced/response pairs, one all-player optional-proxy case and six sensitivity cases. Each bundle includes a rotation solve, immediate-lineup solve, benchmark, independent audit, full inputs and versions.

- V2 single-game CSU objective: **435.486607**. V3 season CSU objective: **438.976139**, benchmark **407.763269**, eleven entries. The objective definitions differ; subtracting them is not an improvement estimate. Under fixed V2 reference scoring the returned V3 plan has zero loss and unchanged aggregate minutes.
- All twelve opponent response cases return the same total minutes as their balanced reference under the default neutral-defense roster and constraints. Scores differ; that does not justify manufacturing different allocations. Stint order and tied optima can differ. Handler coverage, shooter coverage, six-minute maximum runs and relative player preferences strongly restrict this case; equal defensive ratings cannot distinguish defenders.
- Opting all nine CU players into the disclosed defensive event proxies in the CSU experiment gives Sanders **4 rather than 10** minutes, Holland **12 rather than 10**, and Feddersen **4 rather than 0**. It loses **0.220832** under the neutral-defense common reference. It is a change in assumptions, not evidence that the team would perform better. The editor permits accepting proxies individually.
- Six CSU sensitivity cases are all optimal and keep the same aggregate minute allocations. They return three distinct next fives, including ties. Inman, Dickeson and Malual appear in the next five in all six returned solutions. These counts describe one selected optimum per scenario, not selection probabilities or proof of a uniquely necessary starter.
- Current constraints and budgets make the default cap-minus-two case nonbinding. The experiment reports that limitation instead of claiming comprehensive workload robustness.

The sensitivity grid varies one factor at a time: four matchup weights ±15%; the highest current coefficient player's two defense ratings ±1; every cap minus two; and baseline. It does not optimize a minimax/stochastic objective or estimate a probability distribution. Stronger coach-defined ranges, individual film ratings and longer horizons may be useful subsequent experiments.

## Verification and limits

Forty Python tests and five frontend tests pass, including the unchanged original objective fixtures, exhaustive/enumeration checks, full-game 200-minute accounting, source rejection, cutoff checks, raw-cache integrity, atomic failure preservation, fallback behavior, optional proxy shrinkage, paired actual solves and sensitivity accounting. The frozen data refresh replays offline to the same snapshot SHA-256. Browser checks exercise paired solves, Central Arkansas selection/solve, six sensitivity cases, coach note/proxy proposals and solve, Providence fallback, and season views at 1440, native 900 and 600 px. Wide contribution/personnel tables scroll horizontally on compact screens.

The data panel is selected by application coverage and access; it is not a representative national sample. Independent-provider agreement is corroboration, not proof against all shared upstream errors. WMT team tables provide partial common-count corroboration; ESPN game boxes supply individual/game details for SDSU, Stanford and Purdue. No defensive matchup tracking, learned interactions, strength-of-schedule adjustment, causal basketball response, possession-level validation or staff review is claimed. Recording and final academic submission remain team responsibilities.

Identifiers: Sidearm player keys are scoped to team plus published jersey within this frozen season; they are not global longitudinal athlete identifiers. The three ESPN-box adapters retain ESPN athlete IDs. ESPN game IDs reconcile dates/scores across sources; the existing CU game IDs remain stable for historical/fallback views. A multi-season or transferred-player model would require a reviewed identity crosswalk rather than name-only joins.

## Production release check

V3 was pushed to GitHub `main` and verified in Chrome at https://courtside-optimizer.streamlit.app/. The host initially retained loaded V2 Python modules while serving the updated frontend; a normal app reboot loaded model **3.0** and the accepted December 7 snapshot. The live initial solve returned **438.98**, **+31.21** versus the same-input benchmark, **0.00%** gap, 216 variables and 329 constraints. Live paired balanced/matchup solves returned the actual unchanged aggregate allocations; all six live sensitivity cases were certified optimal and returned three next fives. The live next-five counts differ from the local saved run (for example Dickeson/Malual 5/6 rather than 6/6), consistent with the documented selection of one among tied optimal schedules; the aggregate minute ranges agree. No frequency is presented as a probability or unique requirement. The live season-intelligence view was retained for the user.

The complete ZIP includes the reviewed five-page memo with embedded fonts, the compiled frontend, source, accepted/rejected provenance, all 33 new experiment bundles, a file-hash manifest and 72 cached public source responses. Extracting the package and running the refresh with `--offline` reproduced `data/intelligence.json` byte-for-byte: SHA-256 `35d649c055ae4b7593acd86b460e5fe4143592a6520553832c617018c030b148`. Original V2 fact files were checked unchanged against the recovery tag. Local verification servers were stopped after release checks.
