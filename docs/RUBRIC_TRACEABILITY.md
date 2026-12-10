# MSBC 5680 Track B traceability

## V4 final opponent enhancement

| Requirement | V4 final evidence |
|---|---|
| Managerial relevance | Named opponent brief, interactive personnel, Colorado comparisons and historical trends |
| Decisions linked to evidence | Current policy measures labeled; paired actual solves link directly to the court/rotation |
| Optimization rigor preserved | Unchanged V3 engine/policy/data hashes and 438.976139 regression; no historical weight multiplier |
| Verifiable/reproducible data | V4 audit, 238 raw-response provenance records, field-level gaps and offline cache replay |
| Validation | 48 Python and 10 frontend tests, responsive browser checks, `v4_verify.py` |
| Final deliverables | Updated five-page memo and reproducible source/data package; V3 recovery tag |

The original Track B rubric remains authoritative. Human review, recording and Canvas submission are not replaced by added context.


## V3 traceability supplement

| Requirement | Concrete V3 evidence |
|---|---|
| Meaningful managerial decision | Season evidence -> coaching priorities -> coefficients -> paired actual rotation solves in Matchup intelligence |
| Reliable real data | `docs/V3_DATA_AUDIT.md`, `data/intelligence.json`, content-addressed raw cache, `tools/refresh_intelligence.py` |
| Optimization rigor | Same MILP, exact benchmark and independent audits; original objective regressions remain passing |
| Managerial alternatives/sensitivity | Ten strategy candidates, common-reference ranking, six independent sensitivity scenarios, `v3_results.json` |
| Honest data assumptions | Small-sample policy, declared peer panel, Providence quarantine, neutral defense default, optional labeled event proxies |
| Reproducible validation | 40 Python + 5 frontend tests; offline replay; `v3_experiments.py`; browser verification in V3 report |
| Written explanation | Updated five-page memo, `DATA.md`, `MODEL.md`, V3 audit/report |
| Remaining team submission work | Add team identification, review AI use, record 10–15-minute demonstration and submit on Canvas |


The supplied ProjectGuidelines_F2026_TwoTracks PDF is the assignment authority. Course weight conflicts in the PDF (20% / 15%) require instructor clarification; this does not change project deliverables. Implementation evidence below supports requirements; it is not a prediction of the grade.

| Criterion | Weight | Location and demonstration | Verification / remaining work |
|---|---:|---|---|
| Motivation / managerial relevance | 10% | Coaching workspace, MODEL.md and memo page 1: coach selects five and allocates limited minutes for a matchup. | Actual role/minutes tradeoffs demonstrated; coach/staff usefulness not externally validated. |
| Mathematical formulation / decisions | 25% | Model & evidence / Formulation, MODEL.md; binary assignment/entry/exit, normalized preference, coverage, caps, carried run/rest. | Exact lineup and exhaustive small-rotation comparisons; regression fixtures. |
| Implementation / correctness | 20% | backend.py, decision.py, per-solve audit, diagnostics, infeasibility output. | 31 Python and four frontend tests, browser workflows; only certified audited optimal recommendations. |
| Experiments / managerial insights | 20% | Strategy board and Continuity explorer, overhaul_results.json, docs/archive/EXPERIMENTS.md and memo page 4. | Actual baseline + workload + continuity + opponent + full-game + infeasible runs; common-reference scoring and feasibility. |
| Memo / application usability | 10% | Six-workspace custom React app, technical-memo.pdf (five pages), README and docs/DEMO.md. | Browser and smaller-width inspection; memo rendered/inspected. Team names are included; final human review remains required. |
| Recorded demonstration | 10% | docs/DEMO.md gives a tested 12-minute workflow. | **Recording not completed. Team must record and submit 10–15 minutes of actual app use.** |
| Reproducibility / responsible AI | 5% | Source/data, pinned runtime dependencies, refresh scripts, complete scenario inputs, README, AI_USE.md. | Local launches/tests/reproduction executed. Team must review disclosure and final package. |

## Twenty functional requirements

| # | Requirement | Implementation and verifiable evidence |
|---:|---|---|
| 1 | Meaningful decision | Choose simultaneous five and stint rotations; Coaching workspace. |
| 2 | Decision maker | Collegiate coach / basketball operations analyst; README/memo. |
| 3 | Substantive optimization | Gurobi binary linear model with linked temporal constraints; backend.optimize. |
| 4 | Defined variables | x/e/l binary player-by-stint choices; rendered formulation and MODEL.md. |
| 5 | Justified objective | Disclosed normalized preference and continuity cost, with outcome limitations. |
| 6 | Meaningful restrictions | Five, roles, shooters, eligibility, minutes, locks, run/rest and actual history. |
| 7 | Sources / assumptions | Data evidence, DATA.md, cu_provenance.json and individual official game links. |
| 8 | Working backend | Actual Gurobi solves; result status/gap/runtime/model dimensions. |
| 9 | Adjustable inputs | Shared matchup/policy/horizon/workload plus editable roster and history. |
| 10 | Reoptimization | Deliberate Run optimization; full input fingerprint invalidates old results; AppTest. |
| 11 | Understandable decisions | Selectable real lineup, timeline, profiles, minutes and deterministic insights. |
| 12 | Objective values | Summary metrics, raw and penalized recomputation, exported result. |
| 13 | Status / failures | Certified-only gating, conflict set, invalid inputs and solver exception test. |
| 14 | Correctness verification | Thirteen per-plan checks; exact benchmarks; 31 Python plus four frontend tests. |
| 15 | Two alternatives | Actual workload cap and continuity runs beyond baseline; more reproducible cases. |
| 16 | Interpret changes | Exact changed inputs, allocation deltas, common-reference value/feasibility. |
| 17 | Benchmark | Same-input independently audited minutes-balancing rule; exact immediate-lineup enumeration. |
| 18 | Managerial implications | Deterministic benchmark/allocation/cap insights; experiments and memo. |
| 19 | Honest limitations | Source sample, subjective ratings, neutral defense, no outcome prediction/staff validation. |
| 20 | Reproducibility | Source, snapshots, dependency files, launch/test/reproduction scripts, exports. |

## Deliverables

Source, saved public-data counts, README, formulation, reproducible experiments, AI-use draft and final five-page memo are included. The memo includes team names and needs final human review. The recorded demonstration and Canvas upload are outstanding. Private GitHub links alone do not replace the required uploaded package. No external coaching validation, predictive validation or completion of the recording is claimed.

V2 evidence: [architecture/interactions/ranking/results](archive/V2_REPORT.md), [executed verification](archive/V2_VERIFICATION.md), `v2_results.json` and `frontend/src/`. Direct manipulation creates actual next-stint restrictions; the manual five and continuity explorer are independently solved. Changed game conditions remain unranked. The recorded demonstration is still outstanding.
