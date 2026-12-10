> Historical record. Use the [current documentation](../README.md) and [latest objective review](../OBJECTIVE_REVIEW.md) for current defaults, tests and submission instructions.

# Final V4 functional and mathematical audit

**Subsequent correction, December 8:** repeated-run and pending-draft workflows exposed gaps in this audit. See [the experiment-history correction](../EXPERIMENT_HISTORY.md) for confirmed causes, implemented changes and the newer 57-test evidence. The original audit below is retained as a dated record, not a claim that those workflow defects never existed.

Audit date: December 7, 2026 (America/Denver; service logs use UTC).
Team: Jaxon Riley Combs, James McKenzie, and Bashar Alallawi.

## Outcome and recoverable checkpoint

The tested preference optimization engine passes the mathematical checks below. Five genuine state/display/documentation defects were corrected. No new basketball model, data-driven matchup ratings, feature workspace, or architectural replacement was introduced. This is a bounded functional audit, not evidence of predictive performance or staff validation.

The original final V4 application is preserved at `courtside-v4-final`; the exact named-memo state immediately before this audit is preserved at `courtside-v4-pre-audit` (`48bd13836fffb1db7fad01e956bf77fa7e88d25c`). Both tags are on GitHub. Core model, decision/comparison functions, V3 policy, historical experiment records and frozen optimization data retain their protected hashes.

Evidence is committed in `docs/audit/`. `tools/audit_final.py` recreates the expanded Gurobi audit. The submission ZIP's `PACKAGE_MANIFEST.json` identifies its exact final Git commit and hashes every included source file. No claim below treats source inspection alone as a successful live interaction.

## 1. Functional integrity

**Coverage:** “Live + automated” means a representative deployed interaction and a backend/frontend regression or independently audited export. Repeated instances of the same component (every player card, every stint cell, every historical point) were checked through shared-component logic/data tests, rather than individually clicking every instance. “Source/automated” explicitly marks controls not separately clicked live during this audit. No decorative control was found masquerading as an optimizer input. The observed defects are listed separately below.

| Feature/control family | Result | Evidence and actual behavior |
|---|---|---|
| All six navigation destinations | PASS, live | Coaching, Matchup, Player, Strategy, Continuity and Model opened their corresponding workspaces. Navigation alone does not solve. |
| Initial session | PASS, live + automated | A new browser session actually solved CSU: 438.976139, 216 variables, 329 constraints, zero gap. |
| Opponent modal, search, selection, close | PASS, live + automated | Providence search/selection changed identity, roster, fallback notice and proposed-state message. All 12 policies were separately solved. |
| Re-optimize and loading/disabled state | PASS, live + automated | Real solves, independently exported inputs and results; repeated click blocked while pending. |
| Working scenario name | PASS, source/automated | Text is included in solve event and immutable named bundle; rename/duplicate operations tested separately live. |
| Six strategy weights and scoring-policy preset | PASS, live + automated | Shooting preset updated all six coefficients; all six sliders could be zeroed; invalid total rejected. |
| Horizon, maximum run, minimum rest, shooter minimum, entry cost | PASS, live + automated | Multi-control edit generated a different model and objective; five required shooters produced real IIS infeasibility. |
| Candidate pools: 9 CU, all 14 CU, fictional | PASS, live + source | Pool counts/identity labels updated; restrictions reset as advertised; no solve until requested. |
| Reset game state and roster | PASS, live + automated | Restored official defaults, preserved saved scenarios, cleared active recommendation. |
| Court portrait and bench card inspection | PASS, live | Correct selected profile, source counts, role flags and contribution decomposition. |
| Player cap and availability controls | PASS, live + automated | Cap 32→4 and Feddersen availability off staged changes; new solve was independently validated. |
| Player comparison button and selector | PASS, live | Hargress versus Neely changed to Hargress versus Malual; corresponding coefficient panels changed. |
| Scouting rating sliders, coach observations | PASS, live + automated | Perimeter rating changed to 9; note entered; provenance marked coach assessment. Notes are metadata, not coefficients. |
| Use event proxies / Restore source ratings | PASS, live + automated | Two defensive ratings changed to 3.755/2.467, then restored to source defaults; observed counts stayed immutable. |
| Actual history and role qualification fields | PASS, source/automated; editor opened live | Inputs trace to actual minutes, streaks, foul eligibility and handler/interior constraints; inconsistent histories rejected. Every numeric field was not manually edited live. |
| Require next / unlock / sit next | PASS, live + automated | Feddersen lock produced a real extra constraint; sit-next drag staged only a next-stint exclusion. Unlock uses the same tested input-edit path; not separately clicked live. |
| Bench→court drag in optimized mode | PASS, live + earlier release regression | Manual/next-lock path and returned actual lock verified. V4 release also independently tested bench→court lock; current audit directly used Require-next and manual replacement. |
| Bench→occupied court slot drag in manual mode | PASS, live + automated | Sanders replaced Hargress; five remained selected; solve added five real lock constraints. |
| Court→bench pointer drag | PASS, live | Hargress “sits next” proposal appeared, previous benchmark was clearly labeled. |
| Unavailable-zone pointer drag | PASS, live | Feddersen became unavailable for horizon; Undo restored eligibility. |
| Manual five mode / cardinality / solve | PASS, live + automated | Manual score and coverage were proposals, never certified results; actual lock solve returned 241.267 under that test setup. |
| Clear manual five / remove / add equivalent buttons | PASS, source/automated | Shared manual array/cardinality logic checked; four-player proposal rejected; not every equivalent button clicked live. |
| Undo staged input changes | PASS, live + automated | Drag and workload changes undone; original solved fingerprint restored. |
| Record actual stint and confirmation gate | PASS after fix, live + automated | Unchecked confirmation refused action. Confirmed hypothetical test added exactly ten player-minutes, carried play/rest and reduced horizon by two minutes. |
| Final segment completion and undo | PASS after fix, live + automated | Complete disabled solve; Undo cleared completion; another certified solve succeeded. |
| Optimized / manual / benchmark modes | PASS, live | Different labels, objectives and lineups; benchmark is feasible, not optimal. |
| Next/previous stint, scrubber, timeline header/cell | PASS, live + frontend tests | Selected time and court remained coordinated. Playback advanced and paused; no actual history was committed. |
| Coverage heatmap / slack cells | PASS, source/automated | Counts recomputed from solved roster, qualifications and per-stint minimum; cells select stint. Not each slack cell clicked live. |
| Rotation comparison selector and difference display | PASS, live + automated | Benchmark minutes, blue court differences and differing-stint count updated; scores use reference inputs. |
| Generate strategies | PASS, live + automated | Ten real saved scenarios added, with conditional cases kept unranked. |
| Reference plan selector | PASS, live + automated | Changing reference made ten corresponding-condition plans eligible; other conditions stayed unranked. |
| All five ranking criteria | PASS, live + automated | Score, entries, raw preference, maximum minutes and benchmark-gain selections changed ranking state. Common objective independently recalculated. |
| Duplicate / rename / delete scenario | PASS, live + automated | Shooting copy created, renamed Audit copy, then removed. Original solve snapshots remained immutable. |
| Inspect saved rotation / direct court handoff | PASS, live + automated | Paired response opened its actual solved five and rotation; backend open action tested. |
| Six sensitivity scenarios | PASS, live + automated | Six certified results, three distinct next fives; frequencies labeled counts, not probabilities. |
| Continuity penalties, sweep, run selector and curves | PASS, live + automated | Actual 0/1.5/8 sweep gave 2/1/0 entries and raw values 241.949/241.493/235.947. Group filtering and each result audited. |
| Continuity frontier point / per-player cells | PASS, source/automated | Chart point and minute cell call the same tested open-scenario event. Individual points/cells were not separately clicked during this audit; prior V4 release QA exercised point-to-court navigation. |
| Team brief, personnel, history and response tabs | PASS, live + frontend tests | Correct panel and team-specific content; no automatic model changes from historical browsing. |
| Opponent leader card, roster search, sorting, individual profile | PASS, live + data tests | Carey Booth 12.9 PPG; Charlie Dortch properly showed unavailable stats. Search and selection exercised; sorting computation tested through source/data rather than each menu option live. |
| Historical metric, season, Colorado toggle and chart values | PASS, live + frontend/data tests | CSU offensive efficiency 110.4 in 2021–22; completed/current separation; missing values omitted, not zero-filled. |
| Scouting response paired solves and court link | PASS, live + automated | Balanced and matchup solved independently; unchanged total minutes explained, not hidden; actual response opened on court. |
| Source/reconciliation and mathematical detail disclosures | PASS, source + automated; representative live | Exact inputs, sources, definitions and independent audit match stored data. Individual source links not all opened live. |
| Full-run and scenario-library exports | PASS, live + independent Python checks | Downloaded real JSON; exact input/result snapshots independently audited. |
| Historical-five export | PASS, source/automated | JSON serialization of accepted historical fives; no backend side effect. Download not separately clicked live. |
| Error handling and Restore reference | PASS, live + automated | Infeasible shooter demand and invalid zero weights never appeared as a new valid recommendation; reference recovery succeeded. |
| Stale snapshot identification | PASS after label fix, live | Proposed strip, prior-solve objective, named previous court and previous-benchmark footer remained visible. |
| Toast dismissal, modal close, disclosure toggles | PASS, representative live + source | Standard local state; do not solve or change mathematical inputs. Not each duplicate close/dismiss icon separately clicked. |

## 2. Optimization responsiveness and actual run evidence

Input path: React stages `draft`; event includes full inputs and a revision ID; `app.py` calls `workstation.action`; `validate_inputs`/`backend.validate` validate; `solve`→`decision.run`→`backend.optimize` builds fresh Gurobi models. Only explicit solve actions optimize. The UI compares draft and solved fingerprints before certification. Duplicate event IDs and stale revision IDs are tested.

| Input | Actual mathematical destination |
|---|---|
| Opponent (Matchup response policy) | Current accepted team counts produce four bounded/shrunk weights; score coefficient `sum(w*a)/sum(w)`. Custom/preset weights deliberately remain when another opponent is selected. |
| Strategic weights / player ratings | Player preference coefficients and objective; shooting crossing 7 also changes shooter qualification. |
| Availability / fouls / full exclusions | `x[i,t]=0` throughout the horizon for unavailable, excluded or five-foul players. |
| Minute cap / actual minutes | `2*sum_t x[i,t] <= cap_i - played_i`. |
| Maximum consecutive play | L+1-stint windows, including carried actual streak, contain a rest stint. |
| Minimum rest | Exit-triggered rest constraints and unfinished carried-rest exclusions. |
| Handler/interior/shooter roles | At least one handler/interior and K shooters in each simultaneous five; flags may overlap. |
| Substitution penalty | Deduct lambda per entering player; pregame initial selection excluded. |
| Planning horizon | Number of stint-indexed binaries, transitions, coverage and time-cap constraints. |
| Manual five / next locks | `x[i,0]=1`; remain proposals until solved. |
| Sit-next | `x[i,0]=0`; later stints remain eligible. |
| Recorded completed play | Advance actual minutes/run/rest; reduce remaining horizon; consume one-stint instructions. |
| Notes, historical selections, opponent player profiles | Context/metadata only; no objective or constraint changes. |

`actual-solves.json` stores 35 complete scenario bundles, including each input, fingerprint, objective, variables/constraints, Gurobi status/gap, selected five per stint, minute totals, entries, benchmark and audit results. Each stored successful immediate-lineup solve also matched exact enumeration. Infeasible cases below were expected and are a pass of failure handling.

| Case | Gurobi result | Objective | Entries | Variables / constraints |
|---|---|---:|---:|---:|
| baseline | OPTIMAL | 438.976139 | 11 | 216 / 329 |
| shooting_priority | OPTIMAL | 536.226000 | 11 | 216 / 329 |
| scouted_defense | OPTIMAL | 460.512929 | 11 | 216 / 329 |
| player_unavailable | OPTIMAL | 427.046723 | 11 | 216 / 337 |
| individual_cap | OPTIMAL | 431.277735 | 11 | 216 / 329 |
| shorter_play_runs | OPTIMAL | 426.885308 | 17 | 216 / 329 |
| longer_rest | OPTIMAL | 442.634746 | 7 | 216 / 392 |
| three_shooters | INFEASIBLE | — | — | 216 / 329 |
| three_shooters_longer_runs | OPTIMAL | 467.297295 | 0 | 216 / 329 |
| handler_qualification | INFEASIBLE | — | — | 216 / 329 |
| interior_qualification | OPTIMAL | 438.755307 | 11 | 216 / 329 |
| high_continuity | OPTIMAL | 372.887374 | 10 | 216 / 329 |
| short_horizon | OPTIMAL | 220.291729 | 5 | 108 / 169 |
| full_regulation | OPTIMAL | 1092.177410 | 31 | 540 / 809 |
| lock_next | OPTIMAL | 438.647989 | 11 | 216 / 330 |
| sit_next | OPTIMAL | 438.976139 | 11 | 216 / 330 |
| fouled_out | INFEASIBLE | — | — | 216 / 337 |
| four_available | INFEASIBLE | — | — | 216 / 369 |
| six_locks | INFEASIBLE | — | — | 216 / 335 |
| conflicting_lock | INFEASIBLE | — | — | 216 / 331 |
| insufficient_capacity | INFEASIBLE | — | — | 216 / 329 |
| opponent_18134 | OPTIMAL | 441.362119 | 11 | 216 / 329 |
| opponent_18135 | OPTIMAL | 441.609946 | 11 | 216 / 329 |
| opponent_18136 | OPTIMAL | 441.855989 | 11 | 216 / 329 |
| opponent_18137 | OPTIMAL | 439.829333 | 11 | 216 / 329 |
| opponent_18138 | OPTIMAL | 439.914388 | 11 | 216 / 329 |
| opponent_18139 | OPTIMAL | 440.759532 | 11 | 216 / 329 |
| opponent_18140 | OPTIMAL | 440.894142 | 11 | 216 / 329 |
| opponent_18141 | OPTIMAL | 441.438387 | 11 | 216 / 329 |
| opponent_18142 | OPTIMAL | 438.976139 | 11 | 216 / 329 |
| opponent_season:uca | OPTIMAL | 440.685998 | 11 | 216 / 329 |
| opponent_season:calpoly | OPTIMAL | 439.949920 | 11 | 216 / 329 |
| opponent_season:purdue | OPTIMAL | 440.170361 | 11 | 216 / 329 |
| recorded_play_replan | OPTIMAL | 382.433370 | 11 | 189 / 289 |
| manual_five | OPTIMAL | 438.277641 | 11 | 216 / 334 |

Unchanged decisions do not imply a disconnected input: e.g. sit-next Hargress and varying matchup weights can preserve total minutes or objective while altering a real next-stint restriction/coefficients. Every comparison uses its actual supplied inputs. No artificial opponent differentiation was introduced.

**Independent live export:** `live-changed-run.json` contains the deployed 8-minute Shooting-policy run, L=4, R=2, K=1, lambda=3: objective 247.040000, 108 binaries, 196 constraints, zero gap. `live-recorded-play-run.json` contains the deployed post-recording/undo run: ten actual player-minutes, empty next-stint locks/exclusions, two future game minutes, objective 56.912162. Both pass the local independent checker. `live-final-scenarios.json` includes the live sensitivity results and deliberate INFEASIBLE result; nonoptimal records have no valid rotation recommendation.

## 3. Data accuracy, freshness and refresh pipeline

Runtime uses a **frozen reviewed snapshot**, not an automatic refresh. CU player facts cover nine games through December 5; the panel is as of December 7 with per-team through-dates. The UI says partial season. Historical 2021–22 through 2025–26 remain completed context; 2026–27 is explicitly partial and excluded from historical means. Thirteen identities, 202 roster identities, 199 portrait URLs, all 170 statistical identities, 62/65 accepted histories and three rejected historical cohorts remain documented.

Source acceptance tests validate team/season, made/attempt relationships, scoring identities, player/team sums, minutes, dates/results, unique game IDs, estimated possessions, historical metrics and missingness. Current policy recomputes the intended equal-team peer mean excluding CU and the selected team, five-game shrinkage, and [0.75,1.50] bounds. Providence remains quarantined at official 612 versus ESPN 613 FGA; its one-game fallback is explicit. No missing counts were fabricated.

The new **real network refresh** fetched public current-season sources using a separate audit cache and output path. It again accepted 12 profiles and rejected Providence for the same FGA conflict. All substantive fields matched the frozen snapshot exactly; only response retrieval metadata changed. Both current and scouting offline pipelines separately reproduced the committed datasets byte-for-byte. `refresh-evidence.json` contains fresh source URLs/timestamps/hashes and the comparison. The frozen accepted application files were not replaced.

How new statistics reach deployment:

1. In an isolated working copy, install `requirements-data.txt`. Use a **new dated cache** and `python tools/refresh_intelligence.py --cache-dir PATH --as-of YYYY-MM-DD --refresh --output PATH/reviewed-intelligence.json`. Reusing a cache without `--refresh` replays old responses. Examine the `.attempt.json` rejection report, accepted dates and coverage.
2. Separately refresh CU ratings/observed fives with `tools/refresh_cu_data.py --cache-dir NEW_PATH` in that isolated copy. It writes that copy's CU data files and reconstructs published games; an old cache does not become current merely by rerunning it. Its fixed 2026–27 URLs, identity/role assumptions and season coverage require review. Updating opponent `intelligence.json` alone does **not** update the separate CU player-rating foundation.
3. Place the accepted current-season file in the isolated copy's `data/intelligence.json`, then run `tools/refresh_scouting.py --cache-dir NEW_PATH --refresh --output PATH/reviewed-scouting.json`. Scouting reads that copy's current file and records its hash. Do not mix current files and scouting files from different snapshots.
4. Reconcile, run tests, preservation/intentional-change review and new experiments; review changes to weights and lineups. Commit only accepted reviewed data and supporting provenance to GitHub main. Streamlit pulls that commit; a fresh/reconnected session consumes its local files. Existing sessions should export their library before refresh/restart.

These are manual release steps, not a scheduled/live data service. Cumulative sources cannot reconstruct earlier player totals once newer games exist; use dated archived caches. A failed panel refresh preserves the last accepted output. The older CU script must be run in isolation because it writes several files directly; it is not an atomic multi-file production updater. This audit did not newly network-refresh all 65 historical cohorts or replace the independent CU foundation; existing caches and tests verified those layers.

Portrait verification covers team/season/athlete-ID or exact normalized-name linkage and observed image loading on tested profiles. It does not independently identify every face in 199 externally hosted images. Linked assets can disappear; initials/monograms are intentional fallbacks. Historical trends and player profiles never enter optimization weights.

## 4. Mathematical correctness and failure modes

- **50 Python tests and 10 frontend tests pass.** Test logs are included. Two new regressions cover next-stint instruction consumption and undo of final completion.
- All successful expanded runs returned Gurobi OPTIMAL with zero gap; independently recomputed raw/penalized objectives, player minutes, entries, role coverage, caps, eligibility, play/rest history and next-stint restrictions matched. The immediate model's raw optimum matched exact feasible-five enumeration.
- An additional fully enumerated three-stint, six-player test checked all **216** lineup sequences against Gurobi. The existing seven-player/two-stint exhaustive regression also passed.
- The same-input CSU result remains **438.976139**, raw **455.476139**, eleven counted entries: raw minus 1.5*11. The audited minutes-balancing benchmark is **407.763269**; gain **31.212870**, approximately **7.65%** in preference score-minutes.
- Full regulation allocates 200 player-minutes. Default 16 minutes allocates 80. Recorded play adds ten player-minutes per confirmed two-minute stint.
- Common-reference scoring independently evaluates each candidate using reference ratings and penalty, and checks reference feasibility; differing game conditions remain conditional/unranked. Unlike objectives are not subtracted as basketball outcomes.
- Actual infeasible solves covered four available players, insufficient capacity, six locks, contradictory lock/exclusion, five-foul eligibility, and incompatible shooter/handler coverage. Returned IIS constraints explain a conflict; rules are never silently relaxed.
- Invalid zero weights were tested live and programmatically. Status-9/uncertified-solve and license exceptions were **injected** in automated tests to verify withholding/error behavior; an actual production license outage or naturally timed-out 30-second solve was not induced.
- Core Gurobi formulation, ranking method and V3 experiment files are unchanged. `v4-preservation.json` records protected-file checks and a fresh baseline solve. Numerical preference optimality is conditional on the modeling assumptions.

## 5. Deployment and professor usability

The real public Streamlit app was exercised in fresh sessions, repeated solves and normal refreshes. The deployed frontend script was checked against the committed Vite artifact. Streamlit Manage app logs identify `jaxon-rileycombs/courtside-optimizer`, branch `main`, entry `app.py`. The startup diagnostic explicitly printed **COURTSIDE RELEASE c1fca10e4274582c7f9ff640cab8b0183b180582**, the tested application-fix commit. Subsequent finalization retains the tested optimizer/frontend and makes revision logging follow repository updates; the final package manifest gives the submission revision. A final post-publication check is recorded in the external release record beside the submission ZIP.

Fresh sessions compute a baseline rather than loading a canned answer. Browser refresh starts a new session/library; client-only draft changes are not durable storage. Export JSON before closing/refreshing. Opening a saved scenario restores its exact inputs. Pending requests block additional submissions; event-ID and revision regressions cover duplicate/stale actions. This is not a multi-user shared planning database.

Desktop 1440x1000 and compact 600x900 layouts were inspected. Court, timeline and navigation remained usable; compact tables/timeline/roster use scrolling, and the inspector opens as a panel. A third-party notification extension overlay was present and is not application UI. No application console error was observed in tested interactions; this is not a guarantee against every browser/provider failure.

A professor can start with the visible objective, open Model & evidence, inspect the independently recomputed checks and exact inputs, compare the same-input benchmark, stage a change, re-optimize, and inspect a labeled infeasible case. The interface clearly calls the court placement illustrative. Play rotation is a preview, not actual completed time. Historical player exposure is context, not a chemistry estimate.

## 6. Defects corrected and submission consistency

| Defect found | Before | Correction and proof |
|---|---|---|
| Next-stint requests persisted after actual play | Completing a stint kept its locks/sit-next constraints for its successor | Clear only next-stint locks/exclusions at commit; preserve full-horizon exclusions. New regression and deployed exported replan confirm. |
| Final completion survived Undo | Actual minutes restored to zero but completed flag stayed true, blocking replanning | Undo stores/restores completion alongside inputs, with compatibility for old in-memory undo entries. Regression and live complete→undo→solve confirm. |
| Stale benchmark footer claimed same inputs | Input edits retained “FEASIBLE BENCHMARK · SAME INPUTS” | Previous benchmark footer now explicitly refers to solved snapshot inputs; live horizon edit confirmed. |
| State-only actions claimed Gurobi was solving | Rename/reset/open/record displayed a solving message | Pending event type now distinguishes actual solve requests from state updates; reset/open tested live. |
| Demonstration instructions retained V2 baseline | Initial objective/benchmark 435.487/404.620 contradicted V4 | Current instructions now give 438.976/407.763, season response/fallback scope and correct named-team status. |

README now reports 50 passing Python tests; the final five-page memo has the same count and all three team names. The mathematical formulation and saved V3 experiment values are unchanged. The demo instructions distinguish archival V2 experiments from the current V4 baseline. The final source ZIP includes audit evidence and the same named memo as Downloads/GitHub. Historical V2/V3 release reports retain their original dated test counts as archival evidence. No recording or Canvas upload is represented as completed.

## 7. Reproduction, remaining limits and independent-test boundaries

From the repository root with Python 3.12 and compatible Gurobi access:

```sh
python -m pip install -r requirements.txt
python -m unittest discover -v
node --test frontend/src/domain.test.js frontend/src/scouting.test.js
python v4_verify.py
python tools/audit_final.py --output final-audit.json
python -m streamlit run app.py
```

Use `requirements-data.txt` and packaged `REPLAY_DATA.txt` for exact offline data replays. Use `requirements-docs.txt` and `python tools/build_memo.py` to regenerate the approved named memo. Node is only required for frontend tests/builds, not application launch.

Remaining limits: small early-season/unadjusted panel; subjective priors and scales; neutral defense unless explicitly scouted; additive preferences without chemistry, causal response or predictive win/points estimates; manual actual game updates; two-minute substitution approximation; no overtime/partial-stint handling; external asset and Gurobi availability; session-scoped state and finite solve limits. No live coach/staff study, predictive validation, accessibility certification, exhaustive browser/device matrix, all-portrait facial verification, every individual duplicated control click, or real license-outage/time-limit test is claimed. The legacy `?view=evidence` route remains covered by its existing Python AppTest suite, not a separate exhaustive deployed legacy-UI click audit.

The audit supplies real numerical and state evidence and identifies its testing boundary. Final human review, a real 10–15-minute recorded demonstration, and Canvas submission remain team actions.
