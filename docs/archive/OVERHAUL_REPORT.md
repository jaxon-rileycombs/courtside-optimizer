> Historical record. Use the [current documentation](../README.md) and [latest objective review](../OBJECTIVE_REVIEW.md) for current defaults, tests and submission instructions.

# Historical V1 report

The current V2 workstation is documented in [V2_REPORT.md](V2_REPORT.md). This file records the preceding verified release.

# Courtside overhaul report

The original application already had a working Gurobi binary rotation model, official CU data preparation, exact small-instance verification, carried actual history and reproducible experiments. Its weak points were presentation, contextual rather than named-opponent inputs, missing visual decision support, limited diagnostics, and no interactive saved-scenario comparison.

Preserved: rating definitions and raw source counts, all coverage/eligibility/minutes/rest rules, next-lineup enumeration, actual overrides, historical exposure and original experiments. Four representative CU objectives match saved pre-overhaul fixtures to six decimal places; Balanced remains 440.723333.

Redesigned: five shared-state views, CU gold/charcoal styling, persistent matchup/scenario context, deliberate solves and stale-result gating, selectable actual-lineup court, player profiles, rotation timeline, benchmark allocation charts, scenario saving/exports and a visible mathematical/audit workspace. Court coordinates remain illustrative.

Mathematical changes: equivalent two-constraint binary entry/exit encoding replaces six inequalities, enabling 40-minute regulation planning without changing the original feasible decisions/objective. The independent checker now reconciles entrants and penalized objective and remains active under Python -O. Named-opponent response uses explicit bounded coefficients derived from one verified game per opponent; the response is an uncalibrated coaching-policy hypothesis.

Analytical additions: independently audited minutes-balancing benchmark in the app, baseline plus two live alternatives, exact changed inputs, cap utilization, player-minute deltas, common-reference scoring and reference-feasibility checks. Different weights/penalties are never treated as directly comparable raw objectives.

Executed evidence: 23 automated tests passed in 8.075 seconds; one additional optimized-Python tampering test passed. Six current experiment cases were computed, including expected infeasibility. Chrome workflows were inspected at 1440×1000, 900×900 and 600×900; court covering/clipping and responsive issues were corrected. The five-page memo was generated, rendered and inspected. See VERIFICATION.md for scope.

Representative findings under the default Colorado St. case: optimal objective 435.486607 versus benchmark 404.619806; Neely's eight-minute cap shifts four minutes to Feddersen and costs 3.777810; continuity penalty 8 reduces entrants 11→10 and costs 0.968626 under baseline scoring; regulation planning assigns 200 player-minutes. The changed-opponent case changes coefficients but leaves aggregate allocations unchanged. These are conditional preference-model findings, not predicted basketball effects.

Academic delivery: MODEL.md, DATA.md, experiments, verification, a five-page memo draft, AI-use disclosure, README and a tested 12-minute demonstration script address the written/application requirements. RUBRIC_TRACEABILITY.md maps every criterion and twenty functional requirements to evidence. The team must still review assumptions, add identification, finalize disclosure, make the 10–15-minute recording and submit on Canvas. No recording or external staff/predictive validation is claimed.

Launch with `python -m streamlit run app.py` after installing requirements.txt and confirming Gurobi 13 access; install requirements-data.txt for all tests. Run `python overhaul_experiments.py` to reproduce the current numerical cases. The live link is https://courtside-optimizer.streamlit.app/; docs/DEMO.md follows the actual workflow. Saved scenarios are session-scoped; export before closing.

Published verification: the updated main branch is deployed. A live Gurobi solve returned objective 435.49 with zero certified gap, and the deployed court/rotation view was inspected. The source and memo ZIP accompanies this report; the required team recording remains outstanding.
