> Historical record. Use the [current documentation](../README.md) and [latest objective review](../OBJECTIVE_REVIEW.md) for current defaults, tests and submission instructions.

# Executed numerical experiments

## V3 experiments

Run `python v3_experiments.py`. The 33 saved actual bundles in `v3_results.json` cover V2 recovery, current CSU season response, twelve balanced/response pairs, an explicit all-player event-proxy experiment, and six sensitivity cases. [V3 methods and executed findings](../V3_REPORT.md) distinguish changed coefficient units from common-reference performance. Default season changes preserve aggregate minutes; optional proxy assumptions move Sanders from 10 to 4, Holland 10 to 12 and Feddersen 0 to 4. This is sensitivity to assumptions, not a validated improvement in basketball outcomes. The V2 experiments below are preserved as historical regression evidence.


Run `python overhaul_experiments.py` to regenerate `overhaul_results.json`. Each record contains exact players, weights, restrictions, opponent context, content/model versions, actual Gurobi outputs and benchmark. These are newly computed illustrative planning cases, not observed CU rotations or basketball outcome predictions. Equal-score schedules may differ.

The default baseline uses Colorado St.'s December 5 sample, Matchup response, nine CU candidates, hypothetical rested availability, 32-minute caps, 16 minutes in eight two-minute stints, run limit 3, rest 1, two shooters and entrant penalty 1.5.

| Case | Status | Raw preference score-minutes | Entrants | Own penalized objective |
|---|---|---:|---:|---:|
| Baseline | OPTIMAL | 451.986607 | 11 | 435.486607 |
| Neely capped at 8 additional minutes | OPTIMAL | 448.208797 | 11 | 431.708797 |
| Continuity penalty 8 | OPTIMAL | 449.517981 | 10 | 369.517981 |
| Opponent sample changed to Abilene Christian | OPTIMAL | 456.519286 | 11 | 440.019286 |
| Full regulation, 40 minutes | OPTIMAL | 1129.929295 | 31 | 1083.429295 |
| Six next-lineup locks | INFEASIBLE | — | — | — |

The feasible minutes-balancing benchmark scores 404.619806 under the baseline objective. The optimized plan gains **30.866801** preference score-minutes using identical constraints and scoring. This measures preference improvement, not points or wins.

The workload scenario reduces Neely's allocation from 12 to 8 minutes and increases Feddersen's from 0 to 4; other aggregate allocations remain the same. Its common-reference loss is **3.777810**, and it remains feasible under baseline restrictions. The scenario illustrates the cost of a deliberately tighter workload limit; the original 32-minute cap was not binding in a 16-minute horizon.

Increasing continuity penalty from 1.5 to 8 reduces entrants from 11 to 10. The new plan's raw preference falls by 2.468626. Evaluating both under the baseline penalty gives a **0.968626** loss: 2.468626 raw preference sacrificed, partly offset by 1.5 for one fewer entrant. Its own objective 369.517981 includes the changed penalty and should not be subtracted from the baseline value to claim comparable performance loss.

Changing to Abilene Christian changes coefficients, but this particular optimum has **0.000000** loss under baseline scoring and the same aggregate minutes. Opponent-specific coefficients do not guarantee changed decisions; tied or stable optimal allocations are meaningful outcomes. There is no claim that the one-game response rule predicts an opponent effect.

Full regulation assigns exactly **200 player-minutes**. Its objective is not directly comparable with a 16-minute horizon. Six locks conflict with the five-player equality and produce no recommendation. A separate test with all fourteen players and minimum rest 3 also reports genuine infeasibility under default coverage; it is not treated as a software failure.

The original manual Balanced CU objective remains **440.723333**; four representative original profiles match preserved pre-overhaul fixtures to six decimal places. The original fictional cases remain reproducible with `python experiments.py`. A separate `cu_experiments.py` preserves handler/shooter-policy and rating-prior sensitivity cases. Their distinct weight definitions must be accounted for when comparing objectives.

Observed local complete-run times for the six new cases ranged roughly 0.009–0.264 seconds, including single-lineup solve, benchmark and auditing; the full regulation case took 0.264 seconds. Hardware/cloud load changes runtime. The solver always has a 30-second limit per model, and no delay is added for presentation.
