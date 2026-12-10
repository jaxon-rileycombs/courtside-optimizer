> Historical record. Use the [current documentation](../README.md) and [latest objective review](../OBJECTIVE_REVIEW.md) for current defaults, tests and submission instructions.

# V2 verification evidence

Executed with Python 3.12, Gurobi 13.0.3, Streamlit 1.68.0, React 18.3.1, Vite 6.4.1, Node 26.7.0 and npm 11.19.0.

- `python -m unittest discover -v`: **31 tests passed in 9.857 seconds**. The original backend/data regressions and five preserved evidence-interface AppTests remain; eight new workstation tests cover actual next-stint exclusion, event deduplication/revisions, generated candidates and conditional ranking, scenario lifecycle, independent continuity solves, manual feasibility/infeasibility, actual history/error handling, JSON numeric roundtrip identity and custom-component initialization. (Some tests combine related checks.)
- `node --test frontend/src/domain.test.js`: **4 tests passed**. JavaScript matchup coefficients and player contributions reconcile against Python records; manual assessment rejects cardinality/exclusion errors; timeline entry accounting matches audited solver outputs.
- `npm run build`: successful production React build. The checked-in bundle permits Python-only deployment.
- `python v2_experiments.py`: **16 actual optimization records** reproduced, including the manual-five comparison and six continuity settings. Full input snapshots, diagnostics and common-reference boards are saved.

Browser inspection used Chrome at 1440×1000 and native smaller dimensions. Actual tested operations included bench→court locks and their solve, court→bench sit-next and its solve, unavailable-zone dragging, manual drag-to-replace and live checks, playback/pause, synchronized player/stint timeline selection, actual batch generation, ranking by entry count, duplicate/rename/delete, six-point continuity solving and opening a selected point's actual court. Portraits loaded from official CU source URLs. The review caught and fixed native court-button drag handling, click suppression after a drop and numeric roundtrip false staleness. Further actual checks confirmed a manual-five solve (objective 433.85), six-lock infeasibility without relaxed rules, baseline restoration, objective waterfall/audit, same-input benchmark comparison (11 versus 27 entries), searchable opponent change with stale-result gating and a new Abilene solve (440.02), and a cap slider proposal. Layouts were inspected at 1440×1000, 1100×900, 900×900 and 600×900, including the narrow player drawer. After numeric canonicalization, generating strategies correctly left the unchanged baseline marked SOLVED.

Local network permissions initially expired during a continuation; after restoring the sandbox grant, browser QA ran locally. No preview cloud app or extra service was created. The current production app was preserved until the tested V2 release.

These checks verify implementation and consistency, not basketball predictive validity. A 10–15-minute team recording and final Canvas upload are not completed.

## Production release verification

V2 was pushed to `main` and opened at https://courtside-optimizer.streamlit.app/ in Chrome. The custom nested component, real portraits and full workstation loaded. The initial actual solve and a further UI-triggered solve returned **435.49**, **+30.87** versus the same-input benchmark, **11** entries and **0.00%** certified gap (about **0.09 seconds** solver time in the observed run). Live batch generation produced eight additional records and correctly left the unavailable-player case conditional/unranked. Generating unchanged-input cases retained SOLVED status after numeric normalization.

The production benchmark comparison was additionally checked while viewing the benchmark itself: **zero differing stints**, **27 versus 27** entrants and **0.000** objective difference. Restoring Optimized plan returned the actual certified rotation. The live tab was retained for the user and temporary viewport overrides were reset. Tied optimal schedules can differ between local and cloud runs while objective and aggregate allocations reconcile.

The five-page V2 memo was regenerated, rendered and visually inspected. The downloadable source/memo ZIP contains the checked-in React build and excludes node_modules, credentials, Git metadata and license files. The recorded demonstration and Canvas upload remain team actions.
