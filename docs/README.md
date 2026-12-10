# Documentation

Start with the [project README](../README.md), [live app](https://courtside-optimizer.streamlit.app/) and [submission checklist](../SUBMISSION.md). Current product defaults are **14 candidates / 40 regulation minutes**; the original nine-player study remains reproducible.

## Current reference

| Document | Purpose |
|---|---|
| [Objective and functionality review](OBJECTIVE_REVIEW.md) | Current arithmetic, tests, fixes and improvement priorities. |
| [Demonstration guide](DEMO.md) | The team's 10–15-minute demonstration. |
| [Five-page memo](../technical-memo.pdf) | Academic narrative and named deliverable. |
| [Mathematical formulation](../MODEL.md) | Exact variables, constraints and objective; study versus product defaults are distinguished in the memo. |
| [Data and transformations](../DATA.md) | Frozen counts, rating conversions and exclusions. |
| [Basketball research](BASKETBALL_RESEARCH.md) | Four Factors, source review, heuristics and boundaries. |
| [Experiment history](EXPERIMENT_HISTORY.md) | Organization, deduplication, comparison and recovery. |
| [Rubric traceability](RUBRIC_TRACEABILITY.md) | Track B requirements. |
| [AI use](../AI_USE.md) | Assistance and team responsibility. |
| [Unimplemented workload alternatives](WORKLOAD_EXTENSIONS.md) | Proposals only; no production formulation changes. |

## Data-method references

These stable paths are cited by the model and source documentation. They explain methodological layers, rather than superseding current startup instructions.

- [Season-data availability and access audit](V3_DATA_AUDIT.md)
- [Current-season methodology and preserved experiments](V3_REPORT.md)
- [Historical/identity coverage and refresh audit](V4_DATA_AUDIT.md)
- [Opponent scouting and historical context methodology](V4_REPORT.md)

## Verification evidence

[Current review JSON](audit/objective/review.json) · [59-test Python log](audit/objective/python-tests.log) · [21-test frontend log](audit/objective/frontend-tests.log).

Other folders under `audit/` preserve dated numerical and browser evidence. Counts in older logs describe their original runs.

## History and recovery

[Archived development reports](archive/README.md) are separate from current instructions. Checkpoint tags preserve verified versions; the latest GitHub release is the submission entry point. Cleanup retains application source, compiled build, data, fixtures, numerical outputs and Git history.
