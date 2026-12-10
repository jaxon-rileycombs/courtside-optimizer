> Historical record. Use the [current documentation](../README.md) and [latest objective review](../OBJECTIVE_REVIEW.md) for current defaults, tests and submission instructions.

# Final focused coaching enhancement — December 10, 2026

## Release protection

Developed on `codex/research-coaching-final`, based on `63448a0`. The accepted release is protected by tag `courtside-submission-63448a0`. Its ZIP and named five-page memo are retained under the project workspace's `work/checkpoints/63448a0/`. No data refresh or new mathematical model was undertaken. Deployment follows the successful checks below.

## Implemented

- Simultaneous CU and opponent court display, team identity/records and accents. Colorado's solved/manual/benchmark choices retain the existing court and bench interaction targets. Opponent portraits open accepted statistical profiles; four threat cards identify scoring, 3PM, creation and rebounding leaders.
- Opponent five estimated by accepted total season minutes, explicitly labeled. No starts or opponent substitution data is invented; disputed season profiles do not produce a guessed five. Placement and defensive assignments remain illustrative.
- Offensive/defensive Four Factors with exact definitions, missing-data behavior, dates, sample sizes, directional observed comparisons and source attribution. New rates remain presentation-only, distinct from the preserved V3 possession and free-throw definitions.
- Reviewed coaching-purpose controls preview all changed weights or entry penalty, require explicit application to an unsolved proposal and use the existing solve/Strategy workflow. Workload, fouls and closing decisions link to existing settings and planning modes. Lead/comeback choices remain discretionary heuristics.
- Actual MSBC 5680 concept explanations in Model & evidence. Separate fixed-exception, per-minute and increasing-cost workload proposals documented, with bounds, units, reference evaluation and verification requirements; none implemented.
- Requested court slider now covers elapsed 0–40 minutes. Planned intervals show the exact CU five; completed/unplanned/final time is labeled and no CU lineup is fabricated. Actual history is unchanged by inspection. Selecting a timeline stint returns to the planned window. Completed-play recording is disabled outside the displayed plan.

## Targeted checks

| Check | Result and evidence |
|---|---|
| Frozen math/data/results | PASS: 21 files identical to `63448a0`; hashes in `audit/research/preservation.json`. All core solver, policy, checker and scenario-generation files remain unchanged. |
| Preserved 16-minute study | PASS: exported live-preview plan independently checked; objective 438.97613899980036, 80 player-minutes. |
| Full-game actual model | PASS: browser Gurobi OPTIMAL, zero gap, 540 binaries/809 constraints, 200 player-minutes, objective displayed 1092.18 (preserved detailed evidence 1092.177410). |
| New statistics | PASS: every accepted team, both offense and defensive allowances, reconciles with underlying counts; null/zero handling and advantage directions checked. |
| Opponent identity/selection | PASS: CSU and Purdue switched in the preview with matching identity, five and metrics. Every accepted profile's estimate verified against minute leaders; Providence/null profile returns no manufactured five. |
| Profiles | PASS: court selection showed Jase Butler: 12.8 PPG, 5.4 AST, 4.9 REB, 7/29 threes, 10 games and 323 minutes through December 5. |
| Coaching proposals/solve | PASS: Shooting/creation application displayed PROPOSED; explicit Re-optimize returned certified Gurobi result, 461.06, 216 binaries/329 constraints, zero gap. |
| Strategy reuse | PASS: repeat generation retained identical IDs for nine reference options and reported reuse; existing history/pending-input regression tests pass. |
| Full-time slider | PASS: max 40, step 2. In 16-minute plan, minute 38 showed unplanned and no CU five. In 40-minute solve, minute 38 showed H2 2:00–final, five CU and five opposing players. End 40 labeled final; actual elapsed remained 0. |
| Mobile layout | PASS: 390×844 inspection after spacing correction; main workspace client/scroll widths both 340, slider width 320. Court, clock controls, slider and bench no longer overlap. Desktop/default viewport restored. |
| Errors | PASS: no application browser console errors in tested preview flows. Production Vite build passes; existing bundle-size advisory remains. |
| Regression | PASS: 19 targeted Python tests and 18 JavaScript tests; logs in `audit/research/`. Unaffected full audit/data acquisition was reused, not repeated. Existing drag handlers are unchanged; not every native drag gesture was independently reverified in this pass. |
| Memo | PASS: five pages, all three authors, mathematical/data/experiment pages 2–4 unchanged. Opening workflow and managerial/research pages updated and rendered; all pages visually inspected. |

## Research and limitations

See `BASKETBALL_RESEARCH.md` for verified source details and bounded-access exclusions. Oliver/Basketball Reference supplies the new definitions; Conte et al. provides limited descriptive NCAA context; NCAA is the regulatory reference. Substitution/fatigue/RAPM/network sources are distinguished from model assumptions and future work. No paper is claimed to validate the objective coefficients.

No predicted win model, individual defensive assignment, synergy model or workload exception is added. Team samples have different schedules; portraits are linked assets with fallbacks; the opponent five is an estimate and not an eligibility report. Two-minute regulation planning, no overtime, manual actual-play updates, no extra halftime rest and session-scoped experiment history remain. Recording the required team demonstration and academic submission remain the team's responsibility.

## Final user-reported half playback correction

The four-minute H1 gap was the original 16-minute startup horizon. Second half had been gated on actual history. The workstation now opens a full 40-minute regulation plan; both half buttons run complete period previews and can obtain a covering solve from a short/stale plan. No actual history is invented. Browser proof: First half completed at H1 0:00/Halftime, Second half at H2 0:00/Final, both with actual elapsed 0. A fresh solved 16-minute case (438.98) automatically expanded to an OPTIMAL 40-minute plan (1092.18, 200 player-minutes) and began H2 20:00 after Second half was clicked. No console errors. Startup regression verifies 20 stints, 200 player-minutes and actual elapsed 0. Core optimizer and original study inputs are unchanged.

## Final objective/roster review

The subsequent [objective review](../OBJECTIVE_REVIEW.md) is the current acceptance record:59 Python tests,21 frontend tests,35 model cases plus a full14-player solve, and216 enumerated sequences. Startup/reset now use14 players/full40; the nine-player study remains frozen. Whole-plan score scope, foul-out presentation and roster-switch history retention were corrected. The five-page memo clarifies the changed product defaults without changing the original mathematical formulation or experimental results.
