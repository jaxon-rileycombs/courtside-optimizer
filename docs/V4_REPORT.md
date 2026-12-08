# V4 final opponent intelligence release

## Delivered experience and protected baseline

V4 completes opponent preparation inside the existing React/Streamlit workstation. The recoverable V3 checkpoint is `courtside-v3-verified` at `0169994`. The Gurobi formulation, independent checker, current-season data, V3 matchup response, scenario ranking, continuity experiments, defensive assumptions and all V3 results are preserved. `backend.py`, `decision.py`, `intelligence.py`, `matchup.py` and the protected data/experiment files are byte-identical to the checkpoint; `tests/fixtures/v3_preserved_manifest.json` and `v4_verify.py` enforce this.

The product now has four opponent scouting sections:

- **Team brief:** named team, logo, independently supported current record, Colorado comparison, observed personnel leaders and clear labels distinguishing policy measures from context.
- **Personnel:** searchable/sortable roster, published portraits with initials fallbacks, selected player profiles, observed shooting/scoring/creation/rebounding counts and source attribution. No opponent player is assigned a fabricated tactical matchup or defensive ability rating.
- **Program history:** eleven selectable measures over five completed seasons (2021–22 through 2025–26) plus the distinctly marked partial 2026–27 season. Toggle Colorado, select a season/chart point, inspect exact values/sources and compare current values with the equal-season historical mean. Missing observations break the line and are excluded from the mean.
- **Coaching response:** preserved V3 coefficient decomposition and actual paired solves, plus a direct link opening the returned matchup rotation on the court. Historical information and individual opponent profiles never modify model coefficients. The three direct current team measures (3PA share and its complement, ORB%, forced TO%) continue to map to four bounded V3 weights. Manual priorities retain their existing behavior.

The existing court, manual five, pointer dragging, player controls, scenario laboratory, continuity explorer and evidence interface remain intact. The optimization model remains version 3.0; V4 is a presentation/data-context release. Presentation data has a separate cache signature, so inspecting history does not invalidate or alter a solved model.

## Accepted data coverage

`data/scouting.json` has **13 program identities, 202 team-scoped roster identities and 199 published portrait URLs**. These are roster records, not claims that 202 players have season statistics or that 199 images are permanently available. Every one of the 170 V3 team-player statistical identities is represented. Unique exact normalized names within the same team/season or ESPN athlete IDs support the joins; unsafe matches use a separate stat identity with initials, never a guessed face. Roster members without an accepted statistical row display unavailable statistics, not zeros.

The historical refresh accepts **62 of 65** requested completed team-seasons: 45 full-statistics seasons with advanced measures, 12 with verified shooting/record/scoring context but missing possession inputs, three with only record/scoring context after detailed counts fail, and two with verified record only. Three entire team-seasons remain unavailable. The [source audit](V4_DATA_AUDIT.md) gives per-program coverage, exact URLs, failure reasons and refresh commands.

The partial 2026–27 metrics reuse the frozen V3 snapshot, not newly substituted statistics. Providence's V3 season FGA conflict remains quarantined. Its current record is independently supported by the completed-game schedule, its roster identity is available, its accepted completed-season history can be viewed, and its existing one-game coaching policy remains unchanged.

## Historical validation and definitions

Official archive headings and calendar bounds establish the requested season. Official counting identities and game-by-game sums are checked wherever detailed counts are accepted. ESPN regular-season and postseason schedules are combined by unique event ID; completed event dates, season metadata, total scores and records corroborate the official archive. ESPN's wrapper `season` can misleadingly remain 2027; the pipeline requires the requested historical year plus each event's actual season/calendar and independent official evidence instead of trusting that header or the URL alone.

Dates in historical sources may differ by one calendar day for travel/UTC conversion. A match requires unique identical final scores and a date difference of at most one day; these offsets are retained explicitly, not silently rewritten. Nonplayed administrative 2–0 results create cohort conflicts in three archives; those seasons are withheld rather than guessing a normalization rule.

All advanced formulas match the existing V3 definitions: paired estimated possessions use `FGA − ORB + TO + 0.475*FTA`; efficiency is points per 100 estimated possessions, pace uses exact published player-minutes (including overtime), eFG is `(FGM+0.5*3PM)/FGA`, and rebounding/turnover fractions use the same denominators. They are unadjusted observations, not possession-level truth, schedule-adjusted ratings or predictive outcomes. Missing ORB/DRB/minutes prevent corresponding calculations. No zeros or interpolated historical values are fabricated.

The historical mean weights each available completed season equally and displays its actual N. Current partial-season values are never included in that mean. Deltas in percentage measures are percentage points. Changes in roster, coaches, conferences, schedule strength and sample size limit interpretation. Historic program style does not establish current player continuity.

## Verification

- **48 Python tests pass**, including all prior 40 tests and eight V4 tests for protected-file/input preservation, an actual unchanged baseline solve, historical formulas and coverage, granular missingness, roster/stat joins, misleading season wrappers, unsafe image/match rejection, separated data versions and atomic failure preservation.
- **10 frontend tests pass**, retaining all five V3 reconciliation tests plus five tests for completed/current separation, correct means with gaps and real zeros, roster joins, minimum-minute personnel qualification and immutable model inputs during historical inspection.
- `python v4_verify.py` certifies the unchanged same-input CSU result **438.976139**, eleven entrants, benchmark **407.763269**, 216 variables and 329 constraints. This is the same preference model and result as V3, not an improvement in predicted basketball performance. Tied optimum ordering can vary.
- `python tools/refresh_scouting.py ... --offline` reproduces the accepted JSON byte-for-byte: SHA-256 `ea3ae56ccbc3570ec4e81532cdc904768b1b8553d747e4f660e6d6ad9e3dad10`.
- Browser checks exercise the team brief and real portrait assets, leader-to-profile navigation, historical metric/season selection, Colorado toggle, explicit missing scoring margin, paired solves and court handoff, and Providence roster/history/fallback. Native, 1440×1000 and 600×900 layouts are inspected; wide charts/tables scroll on compact screens.

## Final scope and limitations

No architecture replacement, win model, new defensive matchup inference, added optimization variables or historical weight multiplier is introduced. No extra live-feed or recurring refresh service is enabled. ESPN's public endpoints are best-effort and may change. Some archived provider fields conflict or omit inputs; coverage is explicit. Linked logos/portraits may disappear and require network access; fallback identities remain usable. API metadata supports identity, not ownership or endorsement by those teams.

The final ZIP contains source, compiled frontend, all preserved experiment files, the updated five-page memo, protected-file and package manifests, accepted snapshots and raw source caches for offline replay. Team identification, human review, the required 10–15-minute demonstration and Canvas submission remain team responsibilities. This release is the final targeted development iteration.

The final local browser pass also verified pointer bench-to-court dragging of Feddersen, the resulting real next-stint lock solve (OPTIMAL with the extra constraint), an actual six-point continuity sweep and frontier-point navigation back to the certified court. Portrait/monogram fallback layering and compact-screen roster-to-profile navigation were polished during review. Historical controls left the baseline solved state unchanged; data/weight identity is separately enforced by regression tests.

## Final production and package confirmation

The deployed app at https://courtside-optimizer.streamlit.app/ was checked after a normal runtime restart loaded the new presentation catalog. It displays actual opponent logos/records, the joined Carey Booth profile (12.9 observed PPG), historical metric/season controls and the explicitly missing CSU 2024–25 scoring margin. Historical browsing retained SOLVED status. The live paired solve and direct court link returned the unchanged **438.98** objective, **+31.21** versus benchmark, **0.00%** gap, 216 variables and 329 constraints. The final team-brief tab was retained for the user.

The extracted final source/data package passed all source-file manifest hashes. Both packaged refresh scripts replayed their own included raw caches without network access and reproduced the current-season and scouting JSON files byte-for-byte with the documented hashes. The final archive includes 72 V3 and 238 V4 raw-response provenance records, the compiled application, all preserved experiments and the visually reviewed five-page memo. No credentials, license files, Git metadata, node_modules or pre-existing duplicate working files are included. Local verification service was stopped after the live release check.
