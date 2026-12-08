# V4 source availability and historical validation audit

Audit cutoff: **December 7, 2026, America/Denver**. V3 current counts are frozen unchanged. Completed-season context covers **2021–22 through 2025–26**. The current **2026–27** season is always labeled partial. V4 data is presentation context and never enters the optimization policy.

## Accepted coverage

13 program identities, 202 team-scoped roster identities, 199 published portrait URLs and 170 represented V3 statistical identities are included. Image links are provider-published assets; availability is not guaranteed. Two statistical identities without a safe external roster join use separate initials identities. Roster-only players are shown with unavailable counts, not zero production. Logos/portraits link to ESPN and have visible text fallbacks.

62 of 65 completed team-seasons have some accepted context. Of these, 45 have full advanced metrics, 12 have record/scoring/shooting context with missing possession/rebounding inputs, three have record/scoring only after detailed count rejection, and two have record only. Three seasons are excluded entirely. Missing metrics stay null and missing series segments are not interpolated.

| Program | Record coverage / 5 | Scoring margin / 5 | Full advanced metrics / 5 | Official 2025–26 archive |
|---|---:|---:|---:|---|
| Colorado | 5 | 5 | 5 | [Official archive](https://cubuffs.com/sports/mens-basketball/stats/2025-26) |
| Abilene Christian | 4 | 3 | 3 | [Official archive](https://acusports.com/sports/mens-basketball/stats/2025-26) |
| San Diego St. | 5 | 5 | 0 | [Official archive](https://goaztecs.com/sports/mens-basketball/stats/season/2025-26) |
| San Diego | 5 | 5 | 5 | [Official archive](https://usdtoreros.com/sports/mens-basketball/stats/2025-26) |
| Providence | 5 | 5 | 5 | [Official archive](https://friars.com/sports/mens-basketball/stats/2025-26) |
| Portland | 5 | 5 | 5 | [Official archive](https://portlandpilots.com/sports/mens-basketball/stats/2025-26) |
| Stanford | 5 | 5 | 0 | [Official archive](https://gostanford.com/sports/mens-basketball/stats/season/2025-26) |
| Grand Canyon | 3 | 3 | 3 | [Official archive](https://gculopes.com/sports/mens-basketball/stats/2025-26) |
| UTEP | 5 | 5 | 5 | [Official archive](https://utepminers.com/sports/mens-basketball/stats/2025-26) |
| Colorado St. | 5 | 4 | 4 | [Official archive](https://csurams.com/sports/mens-basketball/stats/2025-26) |
| Central Arkansas | 5 | 5 | 5 | [Official archive](https://ucasports.com/sports/mens-basketball/stats/2025-26) |
| Cal Poly | 5 | 5 | 5 | [Official archive](https://gopoly.com/sports/mens-basketball/stats/2025-26) |
| Purdue | 5 | 5 | 0 | [Official archive](https://purduesports.com/sports/mens-basketball/stats/season/2025-26) |

Each accepted row stores its actual official archive URL, ESPN regular/postseason corroboration URLs, validation checks, coverage reasons and any UTC/local-date offsets. The full snapshot includes **238 raw-response provenance records** with retrieval times and SHA-256. Cached responses are included in the reproducible package; no paid account or key is needed.

## Acquisition and validation

- **Official Sidearm archives:** season headings, nonnegative integer counts, made/attempted bounds, two-point arithmetic, `PTS = 2*FGM + 3PM + FTM`, rebound identities, game counts and all own-team game-by-game count sums are checked. Opponent scoring sums also reconcile. The unchanged V3 counting validators and immutable raw cache are reused.
- **Official embedded WMT archives:** explicit season labels, published record/scoring/shooting totals and independent full ESPN game-score sums are checked. The accessible team tables do not provide historical ORB/DRB and exact minutes; no possession, pace, rebounding or turnover percentages are inferred from them. Failed shooting arithmetic excludes those fields.
- **ESPN archive metadata:** the top-level wrapper often claims current 2027 even when the response contains correctly dated requested historical games. The pipeline requires `requestedSeason.year`, each completed event's actual season and calendar, and official corroboration. A season URL/header by itself is never enough.
- **Postseason:** regular season and postseason schedules are fetched separately, unioned by event ID, and duplicate conflicts rejected. This prevents silently truncating NCAA/NIT/CBI coverage. A date match allows at most one calendar day for UTC/venue conversion, requires unique identical final scores, and records each offset explicitly.
- **Granular acceptance:** when detailed statistics fail, a season may retain only the record and/or scoring independently corroborated across official sources and the complete ESPN schedule. Rejected shooting counts are never patched. If scoring totals conflict, scoring margin remains null even when the record can be verified. No historical statistics replace the V3 current snapshot.
- **Roster joins:** current ESPN season/team membership and unique athlete IDs are checked. Same-team/season exact normalized names or matching ESPN athlete IDs join to accepted V3 counts. Ambiguous or unmatched identities do not receive guessed portraits. Portrait URLs are restricted to published HTTPS ESPN asset hosts. On-image failure the app shows initials/monograms. Linked physical/experience information is descriptive identity, not an inferred role or matchup.

## Entirely excluded team-seasons

- **acu 2022-23:** Official/ESPN full-season game count conflict; basic context: Official basic record mismatch.
- **gcu 2021-22:** Official/ESPN full-season game count conflict; basic context: Official basic record mismatch.
- **gcu 2022-23:** Official/ESPN full-season game count conflict; basic context: Official basic record mismatch.

These three schedules contain ESPN `STATUS_FORFEIT` 2–0 entries beyond the official statistical game cohort (one in each Grand Canyon season and two in Abilene Christian 2022–23). The pipeline does not guess whether to normalize program win percentage to administrative or played-game records; the conflicting seasons remain unavailable.

## Limited-context seasons

- **acu 2021-22 — VERIFIED RECORD ONLY:** Detailed counts excluded: Official game sum mismatch points; official/ESPN scoring totals also disagree, so scoring margin is unavailable.
- **sdsu 2024-25 — VERIFIED BASIC CONTEXT:** Detailed counts excluded: Embedded count identity failed
- **sdsu 2025-26 — VERIFIED BASIC CONTEXT:** Detailed counts excluded: Embedded count identity failed
- **csu 2024-25 — VERIFIED RECORD ONLY:** Detailed counts excluded: Official result/points conflict; official/ESPN scoring totals also disagree, so scoring margin is unavailable.
- **purdue 2023-24 — VERIFIED BASIC CONTEXT:** Detailed counts excluded: Embedded count identity failed

Examples include an official CSU 2024–25 game row whose PTS cell differs from its score and source totals; the record is accepted, but scoring/advanced measures are unavailable. No cosmetic adjustment is made. Full-statistics acceptance is based on consistency, not an assumption that every published website number is correct.

The separate V3 Providence 2026–27 612-versus-613 FGA conflict is still excluded. V4 adds only verified current record/roster identity and completed-season context for Providence; its labeled one-game response remains the optimization fallback.

## Reproduction

From the repository root after installing `requirements-data.txt`:

```sh
python tools/refresh_scouting.py --cache-dir /path/to/scouting-refresh-cache
python tools/refresh_scouting.py --cache-dir /path/to/scouting-refresh-cache --offline
python -m unittest discover -v
node --test frontend/src/domain.test.js frontend/src/scouting.test.js
python v4_verify.py
```

Use a new dated cache or `--refresh` to request new public responses, then inspect all rejection reasons and snapshot dates before committing. This final submission freezes V3 current statistics at December 7; refreshing current data later requires a separately validated V3 refresh and then rebuilding V4 presentation data against that accepted source. `scouting.py` checks the current-data hash and falls back safely if the datasets no longer match. No recurring/live refresh is enabled.

The final package contains separate `data-refresh-cache/` (V3) and `scouting-refresh-cache/` (V4) directories. Both refresh commands replay offline. The V4 snapshot reproduces byte-for-byte with SHA-256 `ea3ae56ccbc3570ec4e81532cdc904768b1b8553d747e4f660e6d6ad9e3dad10`. Raw caches make source audit reproducible even if endpoints later change; linked portraits/logos still require network access or fall back to initials.

## Interpretation limits

Historical means use equal season weights and display the actual number of nonmissing completed seasons. Current partial values are excluded from that mean. Deltas in percentage measures are percentage points. No national reference, schedule-strength adjustment, causal tactical effect, win prediction, inferred opponent defensive ability or roster continuity is claimed. Event statistics, personnel profiles and archived tendencies are preparation context; only the preserved V3 current team response affects the default coefficients.
