> Historical record. Use the [current documentation](../README.md) and [latest objective review](../OBJECTIVE_REVIEW.md) for current defaults, tests and submission instructions.

# Pre-overhaul audit

Audited the Python entry point, Gurobi backend, data transformations, refresh/reconstruction pipeline, fictional and CU experiments, tests, README, data notes, mathematical documentation, five-page memo and generator, and the supplied MSBC 5680 Track B guidelines. The working tree was clean. The existing Streamlit deployment uses app.py from main with Python 3.12.

## Actual capabilities preserved

- Binary five-player selection and time-indexed two-minute rotations, actual optimization via Gurobi 13.
- Availability, foul-out, minutes caps, overlapping handler/interior roles, shooter minimum, next-lineup locks, exclusions, continuous-play windows, exit/rest transitions, and carried actual history.
- Exact lineup enumeration, independent streak simulation, small-instance exhaustive rotation comparison, infeasibility/IIS and unsuccessful-status handling.
- Four derived preference ratings from official CU counts; neutral defensive inputs; sample-size pool toggle; fourteen published players, nine default candidates.
- Nine reconciled official game logs, 222 stints, 76 observed lineups. Historical exposure is context, never a chemistry estimate.
- Audited minutes-balancing benchmark and reproducible CU/fictional scenario scripts.

## Flow

Official snapshots -> identity/count checks and substitution reconstruction -> source CSV/JSON -> disclosed shrinkage/scales -> player ratings -> six strategic weights -> Gurobi binary decisions -> independent audit -> Streamlit tables/JSON. Saved facts are local; no network is needed to launch. The existing UI has shared session state and detects changed roster/configuration, but no durable scenario library or multi-view navigation. There is no solver-result cache.

## Gaps and corrections

- Opponent profile names are manually assigned weight presets, not actual opponent selection or data-derived matchup coefficients.
- No basketball court, rotation timeline, allocation chart, model equations, common-reference scenario comparison, or in-app benchmark.
- Independent audit checks raw score and feasibility but does not reconcile entrants/penalized objective; Python assertions could be disabled with -O.
- Solver runtime, model size, gap, and configuration identity are not surfaced.
- Horizon capped at 24 minutes, with no full regulation option; expanded horizon requires compact equivalent transition constraints to fit the size-limited cloud license.
- State/data distinctions and coach assumptions are disclosed but buried among tables; headers/long lineup rows make the useful information hard to scan.
- Technical memo and source scripts exist; final team identification, recording, and Canvas submission remain human deliverables.

## Baseline evidence

All thirteen original tests passed before changes. Full pre-change CU results are preserved in tests/fixtures/pre_overhaul_cu.json. Balanced CU objective 440.723333, raw score-minutes 457.223333, eleven entrants. Fictional Balanced objective 506.5, raw score-minutes 526.0, thirteen entrants. Regression checks compare objective values and business rules rather than exact tied lineups.

## Design decisions

Retain the solver and rating definitions. Extend regulation planning and improve audits transparently. Use the nine official opponent game samples for a small, explicit scouting-to-weight policy with visible equations, coverage and limitations; do not claim season-wide opponent strength. Keep actual court placement illustrative. Compare saved solutions under a common reference objective and re-audit feasibility under the reference restrictions. No predicted wins, fabricated defense ratings, dual prices for a mixed-integer model, live feeds, learned chemistry, or extra LLM dependency.
