> Historical record. Use the [current documentation](../README.md) and [latest objective review](../OBJECTIVE_REVIEW.md) for current defaults, tests and submission instructions.

# Courtside V2: strategy workstation

## Architecture and recovery

The verified V1 release is retained at Git tag `courtside-v1-verified` (commit a644134). V2 uses a custom React interface served as a bidirectional Streamlit component. Python remains authoritative for validation, optimization, independent audits, scenario records and ranking. The built frontend is committed in `frontend/dist`; deploying or running the app needs only the existing Python requirements. Node is needed only to rebuild the frontend. This preserves the current Streamlit deployment and Gurobi license behavior without introducing a second API/hosting service before the December 10 deadline.

The screenshots were treated as interaction/layout references: a central court and contextual inspector from CourtSensei; real player identities, roster manipulation and minutes controls from NBA 2K; compact navigation, coordinated dark surfaces and analytical hierarchy from the premium dashboard. No source interface or game assets were copied.

## Actual interactions

- Pointer-based player dragging works on court/bench cards, with a drag ghost and destination zones. Dragging bench→court proposes a next-stint lock; court→bench proposes a next-stint exclusion; dragging into the unavailable zone changes the horizon availability flag. Click controls offer the same operations. None overwrites a solved five.
- Manual five mode supports drag-to-replace/removal, immediate coverage/eligibility/minutes/rest checks, raw preference and entries. Re-optimize forces the proposed next five, retaining existing hard restrictions, and solves the remaining horizon. Infeasible requests return no recommendation and can be undone/revised.
- Player portraits are linked from the official CU roster and have initials fallbacks. Profiles expose actual/plan/benchmark minutes, cap controls, qualifications, availability, actual history, observed counts and the exact weighted coefficient decomposition. Side-by-side coefficient comparisons use common active weights.
- The court, bench, selected player and timeline share stint/selection state. Timeline cells select player and stint; playback, previous/next controls and scrubbing review the computed plan without recording it as actual play. Entry/exit cues and coverage slack update with the selected stint.
- Searchable opponent samples update identity, observed facts and matchup-response weights. Manual policies explicitly make opponent selection contextual. Neutral defense and one-game scope remain visible.
- Strategy generation runs eight independent configurations from the current inputs. Scenarios can be named, duplicated, opened/edited as variants, solved, renamed, deleted and exported with complete inputs/results.
- Six default continuity settings are independently solved; points and allocation cells open their actual rotation. Objective waterfall, player contributions, computed audits, full equations, raw diagnostics and historical evidence remain available.

## Mathematical changes and ranking

The sole new decision restriction is `x[i,0]=0` for a sit-next request. It differs from an availability or full-horizon exclusion. Next-stint enumeration, the horizon-wide model, the greedy benchmark and independent audit all respect it. Original objectives remain unchanged when this list is empty. JSON numeric canonicalization makes `1` and `1.0` identical for solve fingerprints; a revision token and event ID reject stale/duplicate commands.

Ranking first requires certified plans on the same player/time grid, then evaluates every candidate using the reference roster's ratings, weights and entry cost and audits reference feasibility. Changed actual availability/fouls/history, opponent, full-horizon exclusions, horizon/pool or data version make a scenario conditional and unranked. Minute-cap, continuity and scoring-policy changes are inspectable coaching alternatives; reference-infeasible plans are excluded. Raw own-objective values are displayed but are not used to compare different preferences. A consistent reference benchmark supports gain ranking only when it completed a feasible plan.

Alternative sort criteria are common-reference objective, entering players, common-reference raw preference, maximum planned individual workload and improvement over the same reference benchmark. Pareto labels mean no eligible candidate has at least as much reference raw preference and no more entries, with one strict improvement. Tied points can all be non-dominated; this is not a unique best strategy or a mixed-integer shadow price.

## Reproduced numerical evidence

`python v2_experiments.py` computes 16 saved records in `v2_results.json`: unrestricted baseline, eight generated strategies, six independent continuity solves and one manual-five case. Every optimal plan is independently checked.

| Entry penalty | Raw preference | Entries | Own objective | Common score at baseline penalty 1.5 |
|---:|---:|---:|---:|---:|
| 0 | 452.114103 | 13 | 452.114103 | 432.614103 |
| 1.5 | 451.986607 | 11 | 435.486607 | 435.486607 |
| 3 | 449.517981 | 10 | 419.517981 | 434.517981 |
| 5 | 449.517981 | 10 | 399.517981 | 434.517981 |
| 8 | 449.517981 | 10 | 369.517981 | 434.517981 |
| 10 | 449.517981 | 10 | 349.517981 | 434.517981 |

Moving from penalty 0 to 1.5 reduces entries by two at a raw-preference cost of 0.127496. Moving from 1.5 to 3 reduces one more entry, sacrificing 2.468626 raw preference or 0.968626 under baseline penalized scoring. Penalties 3–10 have the same raw value and entrant count in this instance; their own objective differences reflect the cost definition.

Forcing the baseline's first five with Feddersen replacing Neely yields 433.846276, a **1.640331** loss under the same baseline objective, with twelve entrants rather than eleven. This is a next-five restriction, not an eight-minute season/workload claim. The separate eight-minute Neely cap loses 3.777810. Removing Neely yields a feasible own objective 424.038515 but is a changed-availability case and is not ranked against unrestricted choices. These are preference-model results, not predicted points or wins.

## Limits

Sources, rating priors, neutral defensive inputs, one-game opponent samples, additive scores, manual history and approximate two-minute substitution boundaries retain their disclosed limitations. Portraits and optional fonts need network access; initials/system fonts remain usable if they fail. Records are session-scoped and should be exported. Batch solve time grows with the number of models; each model has a 30-second limit. There is no staff validation, learned tactical positioning, chemistry model or live feed. Team identification/review, the required recorded demonstration and Canvas submission remain outstanding.
