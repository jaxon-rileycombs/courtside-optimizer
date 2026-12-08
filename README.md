# CourtSide Optimizer

**[Open the live app](https://courtside-optimizer.streamlit.app/)** · Try the fictional roster, adjust coaching priorities, and compute new lineups and rotations in your browser.

An explainable basketball lineup and rotation decision-support app for MSBC 5680, Track B.

A coach can edit scouting ratings, choose an opponent-response profile, adjust minutes and rest restrictions, lock or exclude players, compare feasible five-player lineups, and solve a remaining-game rotation using Gurobi. After a completed stint, the coach can record the actual five and replan with updated minutes and play/rest history.

**All included players and ratings are fictional.** Preference scores are not predicted points or win probabilities. Independent project inspired by basketball coaching decisions; not affiliated with or endorsed by CU Athletics.

## Run locally

Python 3.12 was used for verification. In a terminal inside this folder:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Windows: activate with `.venv\Scripts\activate` instead. Gurobi must have a valid license compatible with version 13. The included model is small; license availability still depends on your environment. No license files or credentials are included. If Gurobi fails to initialize, the app displays an error and produces no recommendation.

## Reproduce and verify

```sh
python -m unittest -v test_backend.py test_app.py
python experiments.py
```

`results.json` contains actual solver results, complete scenario inputs, and next-lineup comparisons. Run experiments again after changing inputs. Equal-score ties may produce a different optimal rotation.

## How to use it

1. Select an opponent/strategy profile and inspect the six weights. A large opponent can motivate either interior defense or spacing; both profiles are available as coaching hypotheses.
2. Edit the roster. `prior_run > 0` marks a player currently on court. Exactly five players must be current, or zero for pregame. For bench players, set `prior_run=0` and `prior_rest>0`.
3. Set remaining two-minute stints, minutes caps, rest, coverage, next-lineup locks, exclusions, and continuity preference.
4. Click **Optimize lineup and rotation**. Inspect solver status, alternatives, rotation, and projected minutes. Changed inputs invalidate old recommendations until you optimize again.
5. To replan after actual play, select the actual five, explicitly confirm the stint happened, and commit it. The app updates actual history, never automatically treating a planned future stint as played. Reduce the remaining horizon yourself and reoptimize.

The next-lineup comparison optimizes immediate scouting score; the rotation optimizes the whole remaining horizon with a continuity penalty. Their first lineups can differ.

## Project files

- `backend.py`: input validation, lineup enumeration, Gurobi MILP, independent feasibility audit, actual-history updates.
- `app.py`: editable Streamlit interface and JSON export.
- `data/players.csv`: fictional ten-player example, with a midgame actual state.
- `MODEL.md`: formulation, units, rating definitions, and limitations.
- `experiments.py` / `results.json`: baseline and alternative scenarios.
- `test_backend.py`: independent exact comparisons and business-rule tests.
- `technical-memo.pdf` / `technical-memo.txt`: five-page technical memo draft and editable text.
- `test_app.py`: optimize, actual-state update, and infeasible-input integration checks.
- `SUBMISSION.md`: deliverables, remaining team actions, AI-use statement, and demonstration outline.

## Scope and collaboration

This is a course prototype with manual updates on a fixed two-minute grid. It does not reconstruct possessions, predict outcomes, ingest live data, or claim staff validation. Role coverage uses player qualifications, not five mutually exclusive positions. Fouls automatically affect eligibility only at five; other foul management is a coach decision.

Team workflow: clone the repository, create a feature branch, commit your work, and open a pull request. Discuss changes to model assumptions before changing constraints. The repository owner can grant team access in **Settings → Collaborators → Add people**. Do not commit private scouting, medical information, credentials, or Gurobi license files.

## References

- Course project guidelines supplied by the team (December 10, 2026 deadline).
- [Gurobi Python model reference](https://docs.gurobi.com/projects/optimizer/en/current/reference/python/model.html).
- [Streamlit data editor](https://docs.streamlit.io/develop/api-reference/data/st.data_editor).
- [Streamlit AppTest](https://docs.streamlit.io/develop/api-reference/app-testing/st.testing.v1.apptest).
