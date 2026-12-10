> Historical record. Use the [current documentation](../README.md) and [latest objective review](../OBJECTIVE_REVIEW.md) for current defaults, tests and submission instructions.

# Executed verification evidence

Verified December 7, 2026 with Python 3.12, Gurobi 13.0.3, Streamlit 1.68.0 and Plotly 6.9.0. These results describe executed checks, not promised future validation. Runtime is environment-specific.

## Automated suite

`python -m unittest discover -v` ran **23 tests in 8.075 seconds: OK** after the final model/UI changes.

| Module | Tests | What was checked |
|---|---:|---|
| test_backend | 7 | Exact lineup objectives for every original profile, exhaustive seven-player/two-stint rotations, carried history/rest, foul/injury exclusions, impossible locks, invalid weights/history and actual-state accounting. |
| test_cu_data | 4 | Published facts and 676-point / 1,800-minute totals, all nine game time/five-player checks, small-sample shrinkage/neutral defense, exact CU lineup match and reconstruction rejection. |
| test_decision | 7 | Four pre-overhaul CU objective regressions; objective/raw-score/entry/unknown-ID tampering; full regulation with fourteen candidates; genuine rest-policy infeasibility; immutable fingerprints including data version; actual workload/continuity/common-reference changes; opponent facts/weights; invalid and missing inputs. |
| test_app | 5 | Actual solves; navigation and persistent locks; changed-opponent staleness; actual minutes and horizon reduction; six-lock infeasibility; three saved actual experiments and pool reset; two-minute segment completion; zero weights; mocked solver exception withholding previous recommendations. |

`python -O -m unittest -v test_decision.DecisionTests.test_tampering_cannot_pass_audit` also ran **one test: OK**. The independent checker explicitly raises on failed checks, so Python's optimized mode does not disable it.

`git diff --check` passed before publication. No tests mirror CSS styling; visual issues were checked in the actual browser.

## Per-result independent checks

`backend.verification_report` recomputes thirteen checks from plain decisions and inputs, without reading solver constraint objects: horizon, five unique players, known IDs, role/shooter coverage, eligibility/exclusions, next-lineup locks, maximum run, required rest, individual minute bounds, total player-minute accounting, raw objective, entering-player accounting and penalized objective. `check_plan` rejects failures. These checks apply to the particular returned plan; they do not display unconditional green statuses.

The exact next-lineup enumeration and exhaustive tiny rotation are independent optimality checks. Gurobi's OPTIMAL status/gap certifies larger instances within numerical tolerance, conditional on the modeled problem. The benchmark is independently audited for complete feasibility; a failed greedy benchmark does not support an improvement claim. Missing source files/invalid values fail explicitly; unsuccessful solves and license exceptions produce no recommendation.

## Original-result preservation and experiments

All thirteen original tests passed before changes. Original CU runs were saved in `tests/fixtures/pre_overhaul_cu.json`. Four representative profiles preserve their objectives to six decimal places after the equivalent compact transition formulation. Balanced CU remains 440.723333 (raw 457.223333, eleven entrants). Exact tied rotations are not required to match.

`python overhaul_experiments.py` executed six current cases, checking the immediate-lineup enumeration and saving full inputs/results in `overhaul_results.json`. Five certify optimality; the six-lock case is infeasible as expected. The full regulation case allocates 200 player-minutes. See EXPERIMENTS.md for actual numerical tradeoffs and valid common-reference comparisons.

## Browser and document inspection

The local application was launched and operated in Chrome at **1440×1000**, **900×900** and **600×900**. Executed workflows included actual optimization, shared-state navigation, opponent scouting, court marker selection (the Inman profile updated), keyboard stint changes, rotation/allocation inspection, actual three-scenario solves, selection of the continuity comparison, rendered equations and solver diagnostics. The 900-pixel layout stacks analytical panels and uses two metric columns; the 600-pixel layout collapses the sidebar and stacks panels. Tables retain horizontal scrolling where exact values require space.

Browser inspection caught and corrected covered player markers, clipped chart labels, a cramped run button and narrow analytical columns. Automated checks caught and corrected the one-stint slider edge case. One local server was restarted with telemetry disabled/file watching off to avoid sandbox-only home-directory writes; these are testing-environment flags, not different model logic. No manual takeover was required.

The memo was generated from actual saved results, confirmed to contain **five pages**, rendered to page images and visually inspected for legibility, overflow and table alignment. It remains a team-review draft. A recorded demonstration, staff validation, predictive validation and the final Canvas upload have **not** been performed.

## Published release check

The overhaul was pushed to `main` and the public Streamlit deployment was opened in Chrome. The new navigation/scouting interface loaded, an actual live Run optimization completed, and the current recommendation showed objective **435.49**, benchmark advantage **30.87**, **11** entrants and **0.00%** certified gap (about **0.07 seconds** solver time in that cloud run). The deployed court rendered the actual five, profile, historical exposure, timeline and minutes table. Local and cloud schedules can differ among tied optima; their audited objective and aggregate minutes agree. The live app tab was retained as the user-facing result.
