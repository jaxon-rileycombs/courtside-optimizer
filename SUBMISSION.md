# Submission plan and team handoff

## Track B deliverables

Due on Canvas Thursday, December 10, 2026. Submit one package with app, source, data, dependencies, README, a 3–5-page technical memo, a 10–15-minute screen recording, and a brief AI-use statement. A repository link supplements but does not replace uploaded files.

The source guidelines conflict on course weight (20% on page 1; 15% on page 6). Confirm with the instructor. This discrepancy does not change the listed deliverables.

## Current status

The app now defaults to CU official statistics: 14 stat-listed players, nine in the default candidate pool, nine reconciled game logs, and 76 observed lineups. Data run through December 5, 2026. Thirteen automated tests pass. Read DATA.md and use cu_experiments.py for current CU results; experiments.py remains the fictional baseline. Both defensive ratings are unmeasured scouting inputs initialized to neutral 5. No Kaggle model is used.

Implemented: editable fictional roster; explicit opponent-response weights; next-lineup locks and full-horizon exclusions; exact next-lineup benchmark; Gurobi rotation planning; carried actual minutes and play/rest history; manual overrides; feasibility audits; scenario script; local launch instructions.

A five-page technical memo draft is included as technical-memo.pdf, with editable text in technical-memo.txt. The current suite contains thirteen passing backend, data, reconstruction, and app interaction tests.

The team must review the chosen rating anchors and modeling assumptions, understand the mathematical formulation, run the app on its presentation computer with Gurobi access, add team/course identification to the memo, make the final recording, and upload the required files. No claim is made that staff reviewed the model or that fictional ratings represent CU athletes.

## Suggested 12-minute demonstration

- 0:00–1:00: Decision problem and intended coach; fictional-data disclosure.
- 1:00–3:00: Six rating dimensions, role requirements, weighted objective, minutes and rest constraints.
- 3:00–5:00: Solve Balanced. Explain solver status, next-lineup alternatives, rotation, and minutes totals.
- 5:00–7:00: Change to pressure-defense and interior-response profiles; solve each live. Explain changed priorities and lineups. Do not compare differently weighted objectives as percentages of basketball improvement.
- 7:00–8:30: Increase continuity penalty; show preference-versus-substitution tradeoff under the same weights.
- 8:30–9:30: Mark a player unavailable, reoptimize, and inspect the replacement.
- 9:30–10:15: Lock six players, show infeasibility and conflict names, then remove the conflict.
- 10:15–11:00: Record an actual two-minute stint, reduce remaining horizon, and replan with carried history.
- 11:00–12:00: Explain independent verification, limitations, and managerial recommendations.

Record actual interface operation, including changed inputs and newly computed results. A narrated slideshow alone does not satisfy the app-demo requirement.

## Draft AI-use statement

OpenAI Codex assisted with mathematical specification, fictional-data design, Python/Gurobi and Streamlit implementation, documentation, and scenario analysis. Generated code was checked against exact lineup enumeration, an exhaustive small rotation instance, explicit business-rule audits, and infeasibility and state-update tests. The team is responsible for reviewing assumptions, checking results, and interpreting the findings. Add any other AI tools used and describe the team's own review truthfully before submission.

## Team workflow

Use issues to divide responsibilities: model/data review; app walkthrough and testing; scenario interpretation; memo editing; demo and final packaging. Every teammate should understand the objective, main constraints, verification approach, and limitations. Add collaborators through GitHub Settings; private repository links require access.
