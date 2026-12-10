# Courtside Optimizer

**[Open the live app](https://courtside-optimizer.streamlit.app/)** · **[Final submission download](https://github.com/jaxon-rileycombs/courtside-optimizer/releases/latest)** · **[Five-page memo](technical-memo.pdf)** · **[Documentation](docs/README.md)**

A basketball strategy workstation for Colorado lineup and rotation planning. Scout an opponent, set coaching priorities and player restrictions, solve with Gurobi, and inspect the resulting five, workload and substitutions.

**MSBC 5680 · Fall 2026 · Track B**

**Team:** Jaxon Riley Combs, James McKenzie and Bashar Alallawi.

Independent academic project; not affiliated with or endorsed by CU Athletics. Scores express coaching preferences, not predicted points or win probability.

## Current application

| Workspace | What it does |
|---|---|
| Coaching | Head-to-head court, interactive Colorado five, full-game timeline, complete half previews and actual-play recording/undo. |
| Matchup | Opponent identity and personnel, Four Factors, current tendencies and five completed seasons of context. |
| Player | Portraits, observed statistics, editable assessments, availability, foul-outs, roles and workload limits. |
| Strategy | Actual optimization scenarios, common-reference ranking, categorized history and identical-run reuse. |
| Continuity | Independently solved entry-penalty experiments and allocation trade-offs. |
| Model & evidence | Formulation, objective decomposition, feasibility checks, solver diagnostics and sources. |

New sessions and reset use **all 14 published Colorado players** and a **40-minute regulation plan**. The original nine-player study filter remains available. Five players have limited observed minutes; their ratings, roles and hypothetical caps require coaching review.

First half and Second half preview portions of the full plan. Playback never advances actual game history. Roster changes preserve history and coaching inputs; recorded players and next-stint locks cannot be silently removed.

## Read the score correctly

The objective adds player preference value across the **entire planning horizon**, then subtracts counted-entry penalties. A full game allocates **200 player-minutes**.

| Frozen CSU example | Objective |
|---|---:|
| Original study: 9 candidates, 16 minutes | 438.976139 |
| Current default: 14 candidates, 40 minutes | 1115.047964 |

These have different decision inputs and are not like-for-like performance improvements. Half playback does not produce a half-only objective. [Exact arithmetic and final functionality review](docs/OBJECTIVE_REVIEW.md).

## Run locally

**Reviewers:** use **Code → Download ZIP** on GitHub (or `git clone`), unzip, and run the commands below from the project folder. The welcome card explains the app; click **Enter the workstation** to start. A Gurobi 13 license is needed (academic licenses work); `pip install` provides `gurobipy`.

Python 3.12 and compatible Gurobi 13 access are required. The compiled React frontend is included; Node is unnecessary for normal use.

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

On Windows, activate with `.venv\Scripts\activate`. No license files or credentials are included.

## Verification and reproducibility

The latest verification passed **59 Python tests**, **21 frontend tests**, **35 rotation audit cases**, an additional all-14 full-game solve, and an exhaustive **216-sequence** comparison. The model, frozen data and original study results remain preserved.

```sh
python -m pip install -r requirements-data.txt
python -m unittest discover -v
node --test frontend/src/*.test.js
python tools/audit_final.py --output final-audit.json
```

The [final release](https://github.com/jaxon-rileycombs/courtside-optimizer/releases/latest) contains the source/data ZIP and named memo. Its package manifest identifies the exact commit and hashes every included source file; raw caches support offline replay.

The accepted data cutoff is **December 7, 2026**, with CU's nine-game player snapshot through December 5. Normal use performs no data refresh. Opponent five-player estimates, program history and individual opponent profiles are scouting context; their placement and defensive assignments are not optimized. [Sources and transformations](DATA.md) · [Research definitions and boundaries](docs/BASKETBALL_RESEARCH.md).

## Repository guide

| Location | Purpose |
|---|---|
| `app.py`, `workstation.py` | Streamlit host, coaching state and scenario orchestration. |
| `backend.py`, `decision.py` | Gurobi model, independent checks and comparable evaluation. |
| `frontend/src/`, `frontend/dist/` | Custom interface and deployment-ready build. |
| `data/`, `tools/` | Frozen datasets, provenance, refresh and packaging tools. |
| `test_*.py`, `tests/` | Verification and preserved fixtures. |
| Experiment scripts and result JSON files | Original and subsequent reproducible academic experiments. |
| `docs/`, `docs/archive/` | Current reference and separated historical reports. |

For frontend work, run `npm ci` and `npm run build` inside `frontend/`; commit source, lockfile and rebuilt `dist` together. The legacy evidence sandbox remains at `?view=evidence` for reproducibility.

## Team handoff

Follow the [submission checklist](SUBMISSION.md) and [demonstration guide](docs/DEMO.md). The named five-page memo and [AI-use disclosure](AI_USE.md) are included. The required 10–15-minute recording and Canvas upload remain team actions; neither has been performed by this repository.

The repository remains private; teammates need collaborator access. The live app is shareable. Historical checkpoint tags and [archived reports](docs/archive/README.md) preserve earlier work; use the latest release for submission.

Existing limits include manual game updates, two-minute regulation intervals, no overtime or added halftime recovery, session-scoped history, uncalibrated scouting preferences and no predictive/staff validation.
