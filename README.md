# COURTSIDE OPTIMIZER

**[Open the live app](https://courtside-optimizer.streamlit.app/)** · Colorado Basketball Decision Intelligence

An explainable lineup and rotation decision-support platform for a collegiate coach or basketball operations analyst. Choose an opponent sample, review player restrictions, run a real Gurobi model, and compare what-if decisions. MSBC 5680, Fall 2026, Track B.

The objective is a **weighted coaching preference score**, not predicted points or win probability. Official CU facts, derived ratings, and hypothetical game-state assumptions are identified separately. Independent project; not affiliated with or endorsed by CU Athletics.

## The strategy workstation

V2 is a custom React application served by Streamlit, with Python/Gurobi remaining authoritative. The verified V1 is recoverable at tag `courtside-v1-verified`; its evidence interface remains in `legacy_app.py` and at `?view=evidence` as a separate sandbox. The React build is committed: running/deploying does not require Node or a second API service.

1. **Coaching workspace:** a real initial baseline is solved once when the session opens. Drag a bench player onto the court to propose a next-stint lock; drag court→bench to propose sitting that stint; drag into the unavailable zone to restrict the horizon. Click controls do the same. Proposed changes never overwrite a solved five. Click Re-optimize for a new certified recommendation.
2. **Manual five:** drag a bench player onto an existing player to replace them, or remove/add players. See immediate coverage/eligibility/workload/rest checks. Re-optimize forces the proposed next five while retaining hard restrictions, then solves the remaining rotation. Court slots are illustrative, not optimized positions.
3. **Rotation control:** playback, previous/next buttons and scrubbing review the computed sequence. Clicking a timeline cell selects both player and stint. Bench, entry/exit cues, inspector and coverage slack update together. Playback never records actual minutes.
4. **Player management:** official CU portraits, caps, availability, role flags, observed counts, actual history, editable ratings and coefficient decomposition. Compare two players under the same weights. Images use official roster links with initials fallbacks.
5. **Matchup intelligence:** search nine verified opponent samples and inspect observation → priority → coefficient. A changed opponent requires a new solve; manual policies make opponent selection contextual.
6. **Strategy board:** generate eight actual candidate solves, name/duplicate/open/edit/rename/delete scenarios, and rank compatible plans using common-reference scoring, entries, raw preference, workload or a consistent benchmark. Changed game conditions are conditional and unranked. Pareto labels expose raw-preference/entry tradeoffs.
7. **Continuity explorer:** independently solve a set of entry penalties. Select a curve point or allocation cell to open its actual court/rotation. Raw preference, entries, costs, own objectives and exact inputs remain inspectable.
8. **Model & evidence:** objective waterfall, player contributions, actual independent checks, rendered full equations, diagnostics, source facts and historical reconstruction evidence.

The compact shell shares matchup, draft inputs, scenario and solver status. Input fingerprints canonicalize JSON numbers, so 1 and 1.0 do not create false changes. Revision tokens reject stale events and IDs deduplicate repeats. Data facts are cached by content; solver results are never substituted from a cache. Saved scenarios retain complete immutable inputs, data/model versions and actual solver evidence. Export the session library before closing.

Actual completed play is a separate explicit confirmation in game settings. It records the actual five, increments minutes/streaks and reduces the planning horizon. At the segment's end, select a new horizon before continuing. Availability and caps are hypothetical until reviewed.

## Model and data

Binary player-by-stint decisions choose exactly five players in every two-minute interval. Restrictions enforce availability/foul-out, overlapping handler and interior qualifications, a shooter minimum, actual-plus-planned minutes caps, maximum continuous play, minimum rest and carried actual history. Exact entry/exit variables support a continuity preference. Planning horizons range from 2 to 40 regulation minutes; a full game requires exactly **200 player-minutes**. Only certified optimal, independently audited results become recommendations.

The default saved official CU snapshot covers nine games through **December 5, 2026**: fourteen published player rows, nine default candidates with at least 60 recorded minutes, 222 reconstructed stints and 76 observed lineups. Four derived ratings use disclosed shrinkage and conversion assumptions. Both defensive ratings start neutral. Availability, caps, role flags and the rested initial game state require coach review. Fictional data remain available for controlled demonstrations.

The matchup-response rule adjusts security, perimeter and rebounding weights using opponent steals, three-point attempt share and offensive rebounding relative to the other eight samples, bounded to [0.75,1.50]. It is an explicit coaching-policy hypothesis, not an estimated causal effect. Other manual scoring policies make opponent selection contextual. Neutral perimeter ratings cannot distinguish individual defensive quality.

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
python v2_experiments.py
python overhaul_experiments.py
python cu_experiments.py
python experiments.py
```

The combined suite has **31 passing Python tests** plus **4 frontend reconciliation tests**: exact lineup comparisons, a seven-player/two-stint exhaustive rotation, pre-overhaul objective regressions, independent objective/entry audits, input failures, infeasibility, full regulation accounting, real scenario changes and Streamlit state/error interactions. See [V2 verification evidence](docs/V2_VERIFICATION.md) for executed checks and browser coverage. `v2_results.json` contains sixteen reproduced workstation/continuity/manual records; `overhaul_results.json` preserves earlier cases. CU and fictional scripts preserve earlier experiments. Runtime and tied optimal lineups can vary.

## Frontend development

```sh
cd frontend
npm ci
npm run build
node --test src/domain.test.js
```

Commit both source/lockfile and the generated `frontend/dist` after rebuilding. Vite uses relative asset paths for the component route. React 18.3.1 / Vite 6.4.1 were verified with Node 26.7.0. Optional Google fonts and official roster portraits have local font/initials fallbacks.

## Documentation and handoff

- [V2 architecture, interactions and numerical findings](docs/V2_REPORT.md) · [V2 test evidence](docs/V2_VERIFICATION.md)
- [Model and units](MODEL.md) · [Sources and transformations](DATA.md)
- [Numerical experiments](docs/EXPERIMENTS.md) · [Verification](docs/VERIFICATION.md)
- [Repository audit and preserved results](docs/REPOSITORY_AUDIT.md)
- [Assignment traceability](docs/RUBRIC_TRACEABILITY.md) · [12-minute demo walkthrough](docs/DEMO.md)
- [Five-page memo draft](technical-memo.pdf) · [Editable memo text](technical-memo.txt)
- [AI-use disclosure](AI_USE.md) · [Submission checklist](SUBMISSION.md)

`frontend/src/` contains the custom interface; `workstation.py` validates events, solves scenarios and produces defensible ranking boards; `backend.py` contains the optimization and independent checker; `decision.py` orchestrates snapshots, solves and comparable evaluation; `matchup.py` implements the explicit opponent policy; `visuals.py` and `ui.py` hold reusable presentation; `cu_data.py` and `tools/` prepare source evidence. Runtime performs no remote data retrieval. Optional fonts have local fallbacks; no player imagery is required.

The remaining limits are material: nine-game observational coverage, uncalibrated rating anchors/priors and opponent response, neutral defense until scouted, additive scores without chemistry or outcome prediction, manual game history and approximate two-minute substitution boundaries. No staff validation, possession-level counterfactual evidence or live feed is claimed. Overtime and partial two-minute endings are outside scope.

Team members should review and understand the model, add their identification to the memo, record a 10–15-minute live demonstration and submit the package. A recording has **not** been created. Add collaborators through GitHub settings; the private source repository requires access. The live app remains shareable.
