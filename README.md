# COURTSIDE OPTIMIZER

**[Open the live app](https://courtside-optimizer.streamlit.app/)** · Colorado Basketball Decision Intelligence

An explainable lineup and rotation decision-support platform for a collegiate coach or basketball operations analyst. Choose an opponent sample, review player restrictions, run a real Gurobi model, and compare what-if decisions. MSBC 5680, Fall 2026, Track B.

The objective is a **weighted coaching preference score**, not predicted points or win probability. Official CU facts, derived ratings, and hypothetical game-state assumptions are identified separately. Independent project; not affiliated with or endorsed by CU Athletics.

## V4 final opponent scouting

V4 completes the existing opponent workspace with team logos/records, searchable roster portraits and interactive player profiles, observed personnel leaders, Colorado comparisons, five-season trend charts and direct links from paired coaching solves to the actual rotation. The current V3 policy and Gurobi formulation remain unchanged; V3 is recoverable at `courtside-v3-verified`.

Historical context covers 62 of 65 requested completed team-seasons across the 13 supported programs. Forty-five have full advanced metrics; the others retain only verified fields. Current 2026–27 values are clearly partial, and missing values are never zero-filled or interpolated. **Historical data and opponent player profiles do not enter model coefficients.** [V4 source audit and refresh instructions](docs/V4_DATA_AUDIT.md) · [V4 final report](docs/V4_REPORT.md).

## The strategy workstation

V4 extends the custom React application served by Streamlit, with Python/Gurobi remaining authoritative. The verified V1 is recoverable at tag `courtside-v1-verified`; its evidence interface remains in `legacy_app.py` and at `?view=evidence` as a separate sandbox. The React build is committed: running/deploying does not require Node or a second API service.

1. **Coaching workspace:** a real initial baseline is solved once when the session opens. Drag a bench player onto the court to propose a next-stint lock; drag court→bench to propose sitting that stint; drag into the unavailable zone to restrict the horizon. Click controls do the same. Proposed changes never overwrite a solved five. Click Re-optimize for a new certified recommendation.
2. **Manual five:** drag a bench player onto an existing player to replace them, or remove/add players. See immediate coverage/eligibility/workload/rest checks. Re-optimize forces the proposed next five while retaining hard restrictions, then solves the remaining rotation. Court slots are illustrative, not optimized positions.
3. **Rotation control:** playback, previous/next buttons and scrubbing review the computed sequence. Clicking a timeline cell selects both player and stint. Bench, entry/exit cues, inspector and coverage slack update together. Playback never records actual minutes.
4. **Player management:** official CU portraits, caps, availability, role flags, observed counts, actual history, editable ratings and coefficient decomposition. Compare two players under the same weights. Images use official roster links with initials fallbacks.
5. **Matchup intelligence:** review eleven verified opponent season profiles plus Providence’s labeled one-game fallback, recent games and personnel; inspect observation → priority → coefficient → paired optimized minutes. A changed opponent requires a new solve; manual policies make opponent selection contextual.
6. **Strategy board:** generate ten actual candidate solves, name/duplicate/open/edit/rename/delete scenarios, and rank compatible plans using common-reference scoring, entries, raw preference, workload or a consistent benchmark. Changed game conditions are conditional and unranked. Pareto labels expose raw-preference/entry tradeoffs.
7. **Continuity explorer:** independently solve a set of entry penalties. Select a curve point or allocation cell to open its actual court/rotation. Raw preference, entries, costs, own objectives and exact inputs remain inspectable.
8. **Model & evidence:** objective waterfall, player contributions, actual independent checks, rendered full equations, diagnostics, source facts and historical reconstruction evidence.

The compact shell shares matchup, draft inputs, scenario and solver status. Input fingerprints canonicalize JSON numbers, so 1 and 1.0 do not create false changes. Revision tokens reject stale events and IDs deduplicate repeats. Data facts are cached by content; completed identical experiments are explicitly reused with a notice; changed inputs trigger new solves. Saved scenarios retain complete immutable inputs, data/model versions and actual solver evidence. Export the session library before closing.

Actual completed play is a separate explicit confirmation in game settings. It records the actual five, increments minutes/streaks and reduces the planning horizon. At the segment's end, select a new horizon before continuing. Availability and caps are hypothetical until reviewed.

## Model and data

Binary player-by-stint decisions choose exactly five players in every two-minute interval. Restrictions enforce availability/foul-out, overlapping handler and interior qualifications, a shooter minimum, actual-plus-planned minutes caps, maximum continuous play, minimum rest and carried actual history. Exact entry/exit variables support a continuity preference. Planning horizons range from 2 to 40 regulation minutes; a full game requires exactly **200 player-minutes**. Only certified optimal, independently audited results become recommendations.

The default saved official CU snapshot covers nine games through **December 5, 2026**: fourteen published player rows, nine default candidates with at least 60 recorded minutes, 222 reconstructed stints and 76 observed lineups. Four derived ratings use disclosed shrinkage and conversion assumptions. Both defensive ratings start neutral. Availability, caps, role flags and the rested initial game state require coach review. Fictional data remain available for controlled demonstrations.

The season response uses three-point/two-point shot shares, forced turnover rate and offensive rebound share relative to the other accepted opponents. Weights shrink toward 1 using five prior games and remain within [0.75,1.50]. This is a disclosed coaching policy, not a learned tactical effect. The new snapshot contains 12 teams (including CU), 170 team-player rows and 115 team-game records as of December 7. It includes the next three opponents: Central Arkansas, Cal Poly and Purdue. Providence remains on the V2 fallback because its sources disagree. See [the data availability audit](docs/V3_DATA_AUDIT.md) for exact URLs, cutoffs and credential/manual-download options.

The scouting editor adds source labels, coach notes and an optional shrunk defensive-event preference. Neutral defense remains the default. Strategy-board sensitivity runs six actual scenarios and reports minute ranges and next-five counts; these counts are not probabilities and may reflect tied optima. The default experiments honestly show unchanged aggregate minutes across season-weight changes. [V3 report and limitations](docs/V3_REPORT.md).

## Launch locally

Python 3.12 was used for verification.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

On Windows use `.venv\Scripts\activate`. Use a valid Gurobi license compatible with version 13. The tested largest pool/horizon stays within the size-limited license dimensions; license availability still depends on the environment. No credentials or license files are included. Initialization failures produce an error and no recommendation. Streamlit Community Cloud runs `app.py` from `main`, using Python 3.12 and `requirements.txt`; deployment contains the same Gurobi formulation as local development.

## Reproduce and test

```sh
python -m pip install -r requirements-data.txt
python -m unittest discover -v
python v4_verify.py
python v3_experiments.py
python v2_experiments.py
python overhaul_experiments.py
python cu_experiments.py
python experiments.py
```

The combined suite has **57 passing Python tests** plus **10 frontend reconciliation tests**: exact lineup comparisons, a seven-player/two-stint exhaustive rotation, pre-overhaul objective regressions, independent objective/entry audits, input failures, infeasibility, full regulation accounting, real scenario changes and Streamlit state/error interactions. See [V4 preservation and verification](docs/V4_REPORT.md), [V3 findings](docs/V3_REPORT.md) and [V2 verification evidence](docs/V2_VERIFICATION.md) for executed checks and browser coverage. `v3_results.json` contains 33 new actual scenario bundles; `v2_results.json` contains sixteen reproduced workstation/continuity/manual records; `overhaul_results.json` preserves earlier cases. CU and fictional scripts preserve earlier experiments. Runtime and tied optimal lineups can vary.

## Frontend development

```sh
cd frontend
npm ci
npm run build
node --test src/domain.test.js src/scouting.test.js
```

Commit both source/lockfile and the generated `frontend/dist` after rebuilding. Vite uses relative asset paths for the component route. React 18.3.1 / Vite 6.4.1 were verified with Node 26.7.0. Optional Google fonts and official roster portraits have local font/initials fallbacks.

## Documentation and handoff

- [V4 final report](docs/V4_REPORT.md) · [V4 historical/identity audit](docs/V4_DATA_AUDIT.md)
- [V3 data availability audit](docs/V3_DATA_AUDIT.md) · [V3 methods and numerical findings](docs/V3_REPORT.md)
- [V2 architecture, interactions and numerical findings](docs/V2_REPORT.md) · [V2 test evidence](docs/V2_VERIFICATION.md)
- [Model and units](MODEL.md) · [Sources and transformations](DATA.md)
- [Numerical experiments](docs/EXPERIMENTS.md) · [Verification](docs/VERIFICATION.md)
- [Repository audit and preserved results](docs/REPOSITORY_AUDIT.md)
- [Assignment traceability](docs/RUBRIC_TRACEABILITY.md) · [12-minute demo walkthrough](docs/DEMO.md)
- [Final five-page memo](technical-memo.pdf) · [Searchable memo text](technical-memo.txt)
- [AI-use disclosure](AI_USE.md) · [Submission checklist](SUBMISSION.md)

`frontend/src/` contains the custom interface; `workstation.py` validates events, solves scenarios and produces defensible ranking boards; `backend.py` contains the optimization and independent checker; `decision.py` orchestrates snapshots, solves and comparable evaluation; `intelligence.py` implements season measures, the explicit response and sensitivity; `matchup.py` preserves the V2 fallback; `visuals.py` and `ui.py` hold reusable presentation; `cu_data.py` and `tools/` prepare source evidence. Runtime performs no remote data retrieval. Optional fonts have local fallbacks; no player imagery is required.

The final iteration is complete. Historical context and linked assets have explicit gaps and provider dependence; they do not add predictive validity. The remaining limits are material: eight-to-eleven-game opponent coverage and nine-game CU player coverage, uncalibrated rating anchors/priors and opponent response, neutral defense until scouted or explicitly replaced by limited event proxies, additive scores without chemistry or outcome prediction, manual game history and approximate two-minute substitution boundaries. No staff validation, possession-level counterfactual evidence or live feed is claimed. Overtime and partial two-minute endings are outside scope.

Team members should review and understand the model, record a 10–15-minute live demonstration and submit the package. A recording has **not** been created. Add collaborators through GitHub settings; the private source repository requires access. The live app remains shareable.

The final memo names Jaxon Riley Combs, James McKenzie, and Bashar Alallawi. Its approved five-page layout is `tools/memo-layout.pdf`; regenerate the named PDF and searchable text with `python tools/build_memo.py` after installing `requirements-docs.txt`. The text export is for reference; edit the layout source for prose or equation revisions.

[Final functional and mathematical audit](docs/FINAL_AUDIT.md) documents the live control checks, five corrected defects, 35 saved Gurobi scenarios, refresh evidence and independent-test boundaries. Reproduce it with `python tools/audit_final.py --output final-audit.json`. The pre-audit release remains recoverable at `courtside-v4-pre-audit`.

## Organized experiment history

Strategy now shows the latest coaching-strategy batch. Identical repeated experiments reuse their existing results; changed inputs remain in categorized history. Remove/clear history with last-removal recovery, or explicitly select plans for cross-experiment comparison. Reference/history changes preserve unsaved coaching edits. See [workflow and verification](docs/EXPERIMENT_HISTORY.md). History is session-scoped; export before refreshing.

## Coaching clock and interpretation

Use Full game for 40 regulation minutes or First half for 20; the original 16-minute default remains reproducible. Actual half countdown, elapsed/remaining regulation and preview intervals are separate. Confirmed play advances actual history; playback does not. Halftime has no additional modeled recovery; overtime is unsupported. Strategy cards explain purposes and measured trade-offs before mathematical details. See [targeted refinement evidence](docs/COACHING_REFINEMENT.md).

## Research-informed coaching presentation

The Coaching court shows CU's five beside an explicitly estimated opponent five from accepted season-minute leaders. Opponent profiles and threat cards are scouting context; positions, defensive assignments and substitutions are not optimized. No starts field is accepted, and disputed season profiles never produce invented starters.

Matchup intelligence adds offensive and defensive Four Factors with exact definitions, denominators, dates and sources. New turnover and free-throw production rates remain separate from frozen V3 optimization metrics. Review a coaching purpose, inspect proposed weights or entry penalty, apply it, then Re-optimize. Existing controls and Strategy rankings remain authoritative.

Read [research and course boundaries](docs/BASKETBALL_RESEARCH.md) and [proposed workload alternatives](docs/WORKLOAD_EXTENSIONS.md). No mathematical extension is active. Accepted release `63448a0` is preserved as `courtside-submission-63448a0`; its ZIP and memo are retained in the workspace checkpoint folder.

The workstation now opens a complete 40-minute regulation solve. First half and Second half play their full 20-minute periods, with explicit halftime/final completion labels. Second half can preview the projected H2 sequence before actual H1 history is entered. Short or stale plans are re-solved over remaining regulation using the current proposed inputs before playback. Actual game history remains separate. The original 16-minute academic study and saved results are preserved.

The product now defaults to all 14 published Colorado players on startup and reset. The original nine-player, 16-minute academic study remains unchanged. The objective label states its full planning horizon; half buttons preview that plan rather than calculate independent half scores. Five low-minute players carry limited-evidence flags. Foul-outs are excluded from the available bench. Roster-pool changes preserve shared player history, assessments, caps and restrictions, and cannot discard recorded players or next-stint locks. See [the final objective and functionality review](docs/OBJECTIVE_REVIEW.md).
