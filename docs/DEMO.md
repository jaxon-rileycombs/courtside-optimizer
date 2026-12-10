# Final V4 demonstration workflow — about 12 minutes

## V4 final walkthrough adjustments

Begin with a named opponent brief and logo/record. Select a scoring or creation leader to inspect the opponent profile, then show which current team measures inform the response and which are context only. In Program history, change a metric, select a completed season, toggle Colorado and point out the hollow/dashed partial-current marker. Show the displayed N and an honest gap (CSU 2024–25 scoring margin). Return to Coaching response, run paired solves and open the actual matchup rotation on court. Continue with one V3 drag/manual/scenario/continuity example. Do not spend the recording on all historical metrics: retain the required 10–15-minute duration and explain the same optimization formulation.


## V3 demonstration additions

Use Matchup intelligence to show Colorado State's ten-game profile, the per-source through-date and observation -> response table. Run **Solve balanced vs matchup** and show the actual unchanged total minutes alongside coefficient changes; explain why neutral defense and constraints can preserve an optimum. Select Central Arkansas to demonstrate upcoming planning. Show Providence's explicitly labeled one-game fallback and its 612/613 FGA source conflict in the audit. In a CU player inspector, enter a coach note or explicitly select event proxies, then re-optimize. Explain the event-only limitation. On the Strategy board, run six sensitivity scenarios and inspect minute ranges/next-five counts; discuss ties and why counts are not probabilities. Keep the entire recording within the assignment's 10–15 minutes by shortening the older walkthrough below.


Start a fresh session at the live app. The app computes an actual initial baseline, rather than loading a predetermined result. Defaults: Colorado St. season response, nine official CU candidates, Matchup response, sixteen minutes, run limit 3, rest 1, two shooters and entry penalty 1.5. The hypothetical state is not a report of actual availability. Explain preference score-minutes before interpreting numbers.

| Time | Actual interaction and explanation |
|---|---|
| 0:00–1:00 | Introduce the coach's five-player/stint allocation decision. Point out the central court, candidate bench, objective, status and synchronized bottom timeline. The initial baseline is about 438.976 versus a 407.763 feasible benchmark. |
| 1:00–2:00 | Matchup intelligence: reconciled current-season team observations map to bounded weights; Providence alone uses the labeled one-game fallback. Explain that a 50% three-point attempt share changes perimeter emphasis, but neutral defense cannot distinguish defenders. |
| 2:00–3:15 | Return to Coaching. Click a portrait; inspect planned/actual/benchmark minutes and weighted coefficient. Click a timeline cell and play/pause the rotation. Nothing becomes actual played time. |
| 3:15–4:30 | Drag a bench player onto the court. Show the proposed next-stint lock and previous-snapshot label, then Re-optimize. Drag a player to the bench to propose sitting only the next stint. Undo or revise; click controls provide alternatives. |
| 4:30–5:45 | Manual five: start from the baseline first five; replace Neely with Feddersen. Show immediate checks and submit the five. The reproduced exact case loses about 1.640331 under baseline scoring and has twelve rather than eleven entrants. Equal-score ties can change the initial five; use the actual five currently shown and describe actual results. |
| 5:45–7:30 | Restore an unrestricted baseline. Strategy board: Generate & optimize strategies. Compare common-reference scores, changed assumptions and minute deltas. Sort by fewest entries. Explain why different own objectives are not comparable and why the unavailable-player case is conditional/unranked. Demonstrate duplicate, rename and inspect. |
| 7:30–9:00 | Continuity explorer: run penalties 0, 1.5, 3, 5, 8, 10. These generate actual models. Entries reduce 13→11→10 in the reproduced case. Select the penalty-8 point and inspect its rotation. Explain own objective versus common-reference score; use exact evidence table for raw values. |
| 9:00–10:15 | Model & evidence: show objective waterfall, per-player contributions, thirteen computed checks, actual solver dimensions/gap and full equations. Explain exact enumeration and independent small-instance regression tests. |
| 10:15–11:00 | Infeasibility: request six next-stint locks (use Require next for six distinct players), Re-optimize and inspect the conflict set. Undo/restore a solved reference. No rules are silently relaxed. |
| 11:00–12:00 | Explain observed/derived/assumed data, neutral defense, small early-season opponent samples, approximate two-minute boundaries and lack of predictive/staff validation. Export the scenario library and identify the source, memo and AI disclosure. |

Optional: game settings → explicitly confirm and record actual completed play. Use a hypothetical demonstration disclosure. Confirm ten new player-minutes and a two-minute reduction in remaining horizon; next-stint locks and sit-next requests expire after that recorded stint. The final segment blocks further solves until a new horizon is chosen; Undo restores the pre-recording state.

Local launch: install `requirements.txt` and compatible Gurobi access, then `python -m streamlit run app.py`. The built React frontend is included. Reproduce the current baseline with `python v4_verify.py` and the final audit with `python tools/audit_final.py --output final-audit.json`. The V2 experiment script reproduces archival one-game cases. Team members must review the model, finalize AI disclosure, record 10–15 minutes of actual interaction and submit the files on Canvas. **The recording is not completed.**

## Coaching clarity demonstration

Keep the original 16-minute objective example separate from the new Full game demonstration (1092.177410; 200 player-minutes). Show Full game, first/second-half countdown labels and halftime. Explain that halftime adds no rest in the model and overtime is unsupported. Inspect a workload budget and a strategy purpose/takeaway, then expand the reference formula and original metrics. Previewing never changes actual time; only confirmed completed play does.

## Focused final presentation sequence (retain the 10–15-minute requirement)

1. Coaching: distinguish actual clock from inspected stint. Show CU's interactive five and estimated opponent five, the season-minute selection and context-only boundary. Open an opponent portrait and threat card.
2. Matchup → Team brief: compare Four Factors and switch to Defensive allowances. State sample sizes, dates, the 0.44 turnover denominator and FTM/FGA production definition. These are descriptive; V3's 0.475 possession policy and FTA/FGA measure are unchanged.
3. Coaching response: review a purpose and exact input changes, Apply as unsolved proposal, show the warning, then Re-optimize and inspect actual minutes, entries and rotation. Do not promise a different allocation.
4. Generate strategies and explain common-reference differences; repeat generation to demonstrate reuse. Workload/fouls use existing cap/history/availability controls. Closing play uses remaining/custom windows and next-stint locks. Lead/comeback preferences are manual heuristics.
5. Model & evidence: show the independent audit and actual course concepts. Workload exceptions remain unimplemented proposals. End with limitations and the reproducible submission.

Court slider: demonstrate a 16-minute plan at elapsed minute 38 (no scheduled CU five), then select Full game and Re-optimize. The slider now shows the actual final planned stint at H2 2:00. Actual elapsed time remains zero until explicitly recording play.

Half playback: the initial plan now covers all 40 minutes. Click First half to run H1 20:00 → H1 0:00 (Halftime), then Second half for H2 20:00 → H2 0:00 (Final). These are projected rotations, not recorded game history. The half buttons automatically obtain a covering solve from an old/custom short plan; no manual first-half history is needed to preview H2. The preserved 16-minute study remains available through the custom horizon and saved experiments.

Latest default: all14 candidates, full40-minute plan. The demonstrated default objective is1115.048; the preserved nine-player full40 example is1092.177 and nine-player study16 example438.976. Do not compare these as like-for-like basketball improvements. Show the explicit plan-duration label and limited-sample flags. Pool changes retain recorded play and cannot remove a played/locked player. Reset returns to14 candidates.
