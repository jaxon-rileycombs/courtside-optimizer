# Suggested 12-minute live demonstration

Use the live app or `python -m streamlit run app.py`. Start a fresh browser session with CU official statistics, nine candidates, Colorado St., Matchup response, 16 planning minutes, maximum run 3, rest 1, two shooters and continuity 1.5. Availability and caps are hypothetical. Explain preference score-minutes before discussing results. Leave time for actual solver runs; never narrate saved values as a live solve.

| Time | Action and evidence |
|---|---|
| 0:00–1:00 | Command center: identify the coach's allocation decision, 16 game minutes / 80 player-minutes, opponent and December 5 snapshot. |
| 1:00–2:15 | Matchup scouting: compare observed percentages and show how shot mix, steals and offensive rebounding change bounded weights. Explain one-game sample and neutral defense. |
| 2:15–3:45 | Model & verification / Formulation: explain binary player-by-stint choices, normalized score, continuity, five players, coverage, caps, carried run/rest. |
| 3:45–5:15 | Click Run optimization. Return to Command center; identify certified gap and objective near 435.487, compared with 404.620 for the feasible minutes-balancing policy. Explain the 30.867 preference advantage. |
| 5:15–6:45 | Court & rotation: select a planned stint and click a player marker; compare profile coefficient, planned minutes and benchmark. Inspect actual timeline and cap table. Explain illustrative coordinates. |
| 6:45–8:45 | Scenario laboratory: click Run baseline + workload + continuity experiments. Compare Baseline with key-player cap: Neely 12→8 minutes; objective loss about 3.778 under common scoring. Select Continuity penalty 8: entrants 11→10; common-reference loss about 0.969. Own objectives use different penalties and cannot be compared directly. |
| 8:45–9:30 | Model & verification / Current solution audit: show thirteen computed checks, actual model size/runtime/gap and coverage slack. Explain exact enumeration and small-instance regression tests from the repository. |
| 9:30–10:15 | Court & rotation / configuration: lock six players, rerun and show infeasibility/conflict set; remove locks and solve again. Constraints are never silently relaxed. |
| 10:15–11:00 | Optional: record the actual first two-minute stint and explicit confirmation. Show horizon 16→14 and preserved actual minutes; rerun. Clarify this is a hypothetical demo, not a claim those players played. |
| 11:00–12:00 | Explain data/assumption limitations and practical recommendation: review role/shooter requirements and defensive scouting before use. Export the scenario library, show reproducibility commands, identify final team responsibilities. |

A full-game demonstration can set Planning minutes to 40, solve and show 200 player-minutes. Return to a fresh 16-minute baseline before the three experiments. Do not apply a 40-minute remaining horizon after recording actual play unless deliberately modeling a new game state.

The script is prepared and scenario configurations have been executed. The required **10–15-minute recording remains to be made by the team**. Add team identification, check microphone and screen legibility, record actual interaction and submit the file on Canvas with the project package.
