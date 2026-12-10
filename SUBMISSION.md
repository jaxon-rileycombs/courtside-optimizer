# Final submission and team handoff

**MSBC 5680 · Fall 2026 · Track B**

**Jaxon Riley Combs · James McKenzie · Bashar Alallawi**

## Use these materials

- **[Final release and download package](https://github.com/jaxon-rileycombs/courtside-optimizer/releases/latest):** source, compiled frontend, frozen data, raw replay caches, dependencies, documentation and commit/file-hash manifest.
- **[Five-page technical memo](technical-memo.pdf):** named final memo; [searchable text](technical-memo.txt) is provided for reference.
- **[Live application](https://courtside-optimizer.streamlit.app/):** all-14/full-regulation startup; the original nine-player study remains available.
- **[Demonstration guide](docs/DEMO.md)**, **[AI-use disclosure](AI_USE.md)** and **[rubric traceability](docs/RUBRIC_TRACEABILITY.md)**.
- **[Current verification and objective review](docs/OBJECTIVE_REVIEW.md):** 59 Python tests, 21 frontend tests, model checks and disclosed limits.

Use the latest release, not an older checkpoint tag or archived draft report. Older numerical experiments are intentionally included as reproducibility evidence.

## Before submitting

1. Review the model, ratings, neutral defense, roles, caps and common-reference comparisons. Explain why scores depend on horizon and candidate pool.
2. Review the named memo and AI-use statement against the team's actual work. No external staff or predictive validation is claimed.
3. Open the app or launch locally with Python 3.12 and compatible Gurobi access. Export useful session scenarios before refreshing.
4. Record **10–15 minutes of actual application use**, following the demonstration guide. Show a real re-solve, alternatives, verification and limitations. **A recording has not been created.**
5. Upload the source/data package, memo, recording and required disclosure on Canvas. **Canvas submission has not been performed.** The private GitHub link supplements the package and requires access.

The assignment deadline is Thursday, December 10, 2026. The supplied guidelines disagree on overall course weight; the original rubric remains authoritative and that discrepancy requires instructor clarification.

## Rebuild the deliverables

The ZIP includes `REPLAY_DATA.txt` for exact offline dataset reconstruction. Check the package manifest when rebuilding.

Regenerate the memo and searchable text with `python tools/build_memo.py` after installing `requirements-docs.txt`. The builder and approved layout preserve the formulation and original experiment evidence while documenting current product defaults.

`tools/package_submission.py` packages tracked source files plus verified raw caches. Its `--v3-cache`, `--scouting-cache` and `--output` arguments identify those local locations. Credentials and licenses are excluded.

Keep private scouting, medical details, credentials and Gurobi licenses out of GitHub. Repository visibility and collaborator permissions are separate from the shareable live app.
