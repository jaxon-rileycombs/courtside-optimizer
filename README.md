# COURTSIDE OPTIMIZER

**[Open the live app](https://courtside-optimizer.streamlit.app/)** · Colorado Basketball Decision Intelligence

An explainable lineup and rotation decision-support platform for a collegiate coach or basketball operations analyst. Choose an opponent sample, review player restrictions, run a real Gurobi model, and compare what-if decisions. MSBC 5680, Fall 2026, Track B.

The objective is a **weighted coaching preference score**, not predicted points or win probability. Official CU facts, derived ratings, and hypothetical game-state assumptions are identified separately. Independent project; not affiliated with or endorsed by CU Athletics.

## The decision workflow

1. **Command center:** choose the shared opponent, scoring policy and planning horizon. See the decision boundary and a concise, source-based matchup briefing. Click **Run optimization**.
2. **Matchup scouting:** inspect same-game comparisons and the exact observed-measure-to-weight mapping. The nine opponents each have one verified game against CU; these are retrospective scouting samples, not live season profiles.
3. **Court & rotation:** configure availability, caps, qualifications, editable ratings, actual play/rest history, next-lineup locks and exclusions. Inspect the simultaneous five for any planned stint, select a player, and review the rotation timeline, minutes allocation and exact cap utilization. Court coordinates are illustrative.
4. **Scenario laboratory:** save an actual solve, change inputs and solve again. Or run the baseline, eight-minute key-player cap, and continuity-penalty experiments together. Compare player-minute changes and both allocations under the **reference scenario's objective and restrictions**. Export complete JSON snapshots.
5. **Model & verification:** inspect rendered equations, current independent audit, solver runtime/gap/model size, coverage slack, observed source counts and historical reconstruction checks.

Changed model inputs hide old recommendations until a new run. Navigation preserves the shared roster and restrictions. Saved scenarios retain full immutable input snapshots; they remain in the browser session and should be exported before closing. No solver-result cache is used. Saved fact transformations are cached by content version.

To record actual play, explicitly confirm a completed two-minute stint and its actual five. The app updates minutes and streak history and reduces the remaining planning horizon by two minutes. At the end of the segment, further solves wait for a newly specified horizon. Future recommendations are never recorded automatically as actual play.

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
python overhaul_experiments.py
python cu_experiments.py
python experiments.py
```

The overhaul suite has **23 passing tests**: exact lineup comparisons, a seven-player/two-stint exhaustive rotation, pre-overhaul objective regressions, independent objective/entry audits, input failures, infeasibility, full regulation accounting, real scenario changes and Streamlit state/error interactions. See [verification evidence](docs/VERIFICATION.md) for executed checks and browser coverage. `overhaul_results.json` contains full current scenario inputs and computed results. CU and fictional scripts preserve earlier experiments. Runtime and tied optimal lineups can vary.

## Documentation and handoff

- [Model and units](MODEL.md) · [Sources and transformations](DATA.md)
- [Numerical experiments](docs/EXPERIMENTS.md) · [Verification](docs/VERIFICATION.md)
- [Repository audit and preserved results](docs/REPOSITORY_AUDIT.md)
- [Assignment traceability](docs/RUBRIC_TRACEABILITY.md) · [12-minute demo walkthrough](docs/DEMO.md)
- [Five-page memo draft](technical-memo.pdf) · [Editable memo text](technical-memo.txt)
- [AI-use disclosure](AI_USE.md) · [Submission checklist](SUBMISSION.md)

`backend.py` contains the optimization and independent checker; `decision.py` orchestrates snapshots, solves and comparable evaluation; `matchup.py` implements the explicit opponent policy; `visuals.py` and `ui.py` hold reusable presentation; `cu_data.py` and `tools/` prepare source evidence. Runtime performs no remote data retrieval. Optional fonts have local fallbacks; no player imagery is required.

The remaining limits are material: nine-game observational coverage, uncalibrated rating anchors/priors and opponent response, neutral defense until scouted, additive scores without chemistry or outcome prediction, manual game history and approximate two-minute substitution boundaries. No staff validation, possession-level counterfactual evidence or live feed is claimed. Overtime and partial two-minute endings are outside scope.

Team members should review and understand the model, add their identification to the memo, record a 10–15-minute live demonstration and submit the package. A recording has **not** been created. Add collaborators through GitHub settings; the private source repository requires access. The live app remains shareable.
