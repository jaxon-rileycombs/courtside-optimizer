> Historical record. Use the [current documentation](../README.md) and [latest objective review](../OBJECTIVE_REVIEW.md) for current defaults, tests and submission instructions.

# Coaching clarity refinement — December 8, 2026

Recoverable accepted checkpoint: `courtside-v4-accepted`, commit 9b905cd. No new data, predictive model, changed Gurobi formulation or automatic halftime-rest allowance.

## Findings and changes

The old 00:00–02:00 clock represented a segment offset, not a half countdown. Full regulation was available only through a horizon slider. Player budgets used shorthand, and strategy cards led with unexplained original/common-reference quantities.

The coaching ribbon now distinguishes actual elapsed/remaining regulation, the future planning window and inspected interval. Full game (40), first half (remaining portion of H1), second half (requires completed first-half history), remaining game and custom settings retain the two-minute grid. The verified 16-minute default remains unchanged. Blue/gold timeline marks distinguish actual completed intervals and future window, with halftime at elapsed 20 and a selected-interval outline. Court playback uses half countdowns and does not commit actual history.

Confirmed play advances the actual clock two minutes, carries minutes/run/rest, consumes temporary restrictions and reduces the planning horizon. Undo restores its inputs including clock. Once an explicit game clock is present, future windows cannot exceed remaining regulation. Legacy scenarios without that field retain their original reproducibility. Manual player-history corrections remain coach inputs; planning presets derive elapsed time from total actual player-minutes / five when an explicit clock is absent. Incomplete or off-grid manual history cannot select a full/half/remaining preset until reconciled.

Halftime supplies no extra modeled rest: workload constraints treat intervals continuously across the boundary. This is disclosed in the app. Overtime remains unsupported; no five-minute period is rounded to fit the two-minute grid.

Player profiles show historical min/game as context, actual, planned, cap, before/after budgets, run/rest limits and an actual/planned bar. Proposed restrictions are explicitly identified; a stale allocation exceeding a reduced cap is flagged rather than implied feasible.

Strategy cards now lead with purpose and deterministic numerical takeaways, then Comparable strategy score. Differences, responsible positive-denominator percentages, benchmark interpretation, candidate-versus-reference minutes and exact formulas use disclosed original/reference assumptions. Original technical metrics are expandable. Neutral or tied allocations are described honestly, including identical totals with different stint sequences. Conditional cases show their own objective rather than a mislabeled reference-rescored number. Pareto is described as a candidate-set trade-off, not basketball superiority.

## Actual numerical evidence

`audit/coaching/demonstrations.json` contains fresh actual solves: 40 minutes = 200 player-minutes, objective 1092.177410; 20 minutes = 100, objective 549.226213; original 16 minutes = 80, objective 438.976139. Default roster and caps support all three without relaxing constraints. These different-horizon objectives are not ranked against each other. A full-game Hargress cap alternative is separately evaluated under the full-game reference and independently checked by the existing solver audit.

Targeted regression: 19 Python tests covering game planning plus existing workstation/history flows; 13 JavaScript tests including clock/preset, budget, percentage, takeaway and existing numerical/scouting checks. Existing source acquisition/audits were reused, not repeated. Local browser verified a 40-minute OPTIMAL solve (540 binaries, 809 constraints, zero gap) and actual full-game strategy interpretations, with no console error. The previously verified core model and data files remain unchanged.

Example: “Max min 30” becomes “Most minutes by one player,” with explicit planned minutes and budgets. “Own objective” is “Original optimization score,” while the exact comparable calculation shows reference raw value minus counted entries times the reference penalty. The reference selector still preserves pending edits and experiment batches still deduplicate.

## December 10 full-regulation court scrubber

The court slider spans elapsed 0–40 minutes on the two-minute grid, including halftime and final. Gold marks the displayed solve's future window, blue completed time and gray unplanned time. Outside that solve's window no Colorado lineup or role coverage is fabricated; completed time does not reconstruct a historical five. Returning to a planned stint restores the actual selected plan. Full-game solving makes all 20 intervals inspectable. Preview never commits play or changes minutes, and completed-play recording is disabled for an unscheduled preview.

## Complete half playback

The original 16-minute startup ended its preview with four minutes of H1 unplanned; the old Second half planning preset also required actual H1 history. The product now opens a full 40-minute solve. First half previews stints 1–10 and ends at H1 0:00; Second half previews stints 11–20 and ends at H2 0:00, without claiming projected H1 minutes actually occurred. If the available solve does not cover the requested period, a full remaining-regulation solve runs first with the current draft restrictions. Infeasible/failed solves never start an old preview. Actual recorded minutes still drive caps and play/rest history; the mathematical formulation and original 16-minute study fixtures remain unchanged.
