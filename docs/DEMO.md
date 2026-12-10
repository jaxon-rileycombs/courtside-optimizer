# Final demonstration guide — about 12 minutes

Use the current application and clearly identify the game state as a course demonstration. The required recording is 10–15 minutes. This guide is not a recording or a Canvas submission.

| Time | Show | Explain |
|---|---|---|
| 0:00–2:00 | Opponent brief, roster profile, Four Factors and one program-history metric. | Frozen dates/sample sizes; offensive versus defensive definitions; estimates and history are context, not optimized defensive assignments. |
| 2:00–4:00 | Coaching court, all-14 roster, timeline and First/Second half previews. | Startup covers40 minutes/200 player-minutes. Half preview does not record play or change the full-plan score. Five players have limited observed minutes. |
| 4:00–6:00 | Change one cap, availability choice or next-stint restriction, then Re-optimize. | The edit is a proposal until a real Gurobi solve. Show changed minutes, hard rules, solver status and an honest unchanged decision if that occurs. |
| 6:00–8:00 | Generate strategies, select a reference and inspect an actual allocation difference. Repeat an identical generation once. | Common-reference scoring, compatible conditions, benchmark meaning and identical-run reuse. Different horizons/pools are not like-for-like improvements. |
| 8:00–9:00 | Continuity experiment and its rotation. | Entry penalty is a coaching preference; fewer entries can sacrifice raw preference. Never compare original objectives with different penalties directly. |
| 9:00–10:30 | In the demonstration state, show explicit completed-play recording and undo. | Playback and actual history are separate. Recording updates minutes/run/rest, consumes temporary restrictions and reduces the future window. Undo restores state. Roster switching retains recorded history. |
| 10:30–12:00 | Model & evidence, independent checks, memo and limitations. | Binary simultaneous lineups, normalized preferences, coverage/cap/run/rest constraints and exact transitions. No win model, optimized positions, chemistry or implemented soft workload exception. |

## Numbers and scope

- **Current default:**14 candidates,40 future minutes,200 player-minutes; frozen CSU objective1115.047964.
- **Preserved academic study:**9 candidates,16 minutes,80 player-minutes; objective438.976139 versus benchmark407.763269, a7.65% preference-model gain.
- The horizon and pool differ; these totals are not evidence of better basketball performance.
- The label next to the objective states the entire plan duration. A half-only preview still shows that whole-plan total.

## Keep the demonstration focused

Choose one or two opponent statistics and one clear restriction/strategy trade-off. Do not spend the recording cycling through all sources or historical metrics. Mention sparse player evidence, neutral defensive ratings, uncalibrated priors, two-minute regulation intervals, no overtime or added halftime rest, and session-scoped history.

Review the [current objective/functionality evidence](OBJECTIVE_REVIEW.md), [research boundaries](BASKETBALL_RESEARCH.md), [rubric traceability](RUBRIC_TRACEABILITY.md) and [team submission checklist](../SUBMISSION.md). Export scenarios before closing the session.
