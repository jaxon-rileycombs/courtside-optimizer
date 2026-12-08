# V3 targeted data availability audit

Audit date: December 7, 2026 (America/Denver). Season: 2026–27; ESPN/CBBD ending-year parameter **2027**. This audit precedes changes to analytical coefficients. HTTP access alone does not establish data validity. Snapshot acceptance requires the reconciliation checks below.

## Decision

Use official university cumulative statistics first, with public ESPN schedules/statistics as independent corroboration. Retain the existing nine-game CU dataset and one-game opponent observations unchanged as the recovery path. No paid source or API key is required for the selected pipeline. Do not substitute archived seasons, treat missing values as zero, or infer individual defense from team defense.

## Observed access

| Source | Tested URL | Result and use |
|---|---|---|
| Colorado | https://cubuffs.com/sports/mens-basketball/stats/2026-27 | 200; team, opponents, individual players, game results and linked boxes/PBP. Nine games; existing CU facts can be independently checked. |
| Colorado State | https://csurams.com/sports/mens-basketball/stats/2026-27 | 200; full cumulative team/player and game-by-game tables. |
| Abilene Christian | https://acusports.com/sports/mens-basketball/stats/2026-27 | 200; full cumulative tables. |
| San Diego | https://usdtoreros.com/sports/mens-basketball/stats/2026-27 | 200; full cumulative tables including opponent game-by-game statistics. |
| Providence | https://friars.com/sports/mens-basketball/stats/2026-27 | 200; full cumulative tables. |
| Portland | https://portlandpilots.com/sports/mens-basketball/stats/2026-27 | 200; full cumulative tables. |
| Grand Canyon | https://gculopes.com/sports/mens-basketball/stats/2026-27 | 200; full cumulative tables. |
| UTEP | https://utepminers.com/sports/mens-basketball/stats/2026-27 | 200; full cumulative tables. |
| Central Arkansas (upcoming) | https://ucasports.com/sports/mens-basketball/stats/2026-27 | 200; full cumulative tables. |
| Cal Poly (upcoming) | https://gopoly.com/sports/mens-basketball/stats/2026-27 | 200; full cumulative tables. |
| San Diego State | https://goaztecs.com/sports/mens-basketball/stats | Current-season heading; client-rendered statistics. Annual URL without `/season/` returned 404. Linked current PDF is a secondary/manual route if automated normalization is unavailable. |
| Stanford | https://gostanford.com/sports/mens-basketball/stats | Current-season heading; client-rendered statistics. Navigation's XML link points to **2025–26**, which must not be imported as 2026–27. |
| Purdue (upcoming) | https://purduesports.com/sports/mens-basketball/stats/season/2026-27 | Current-season heading; client-rendered statistics. Public ESPN can supply a candidate secondary snapshot, subject to independent reconciliation. |
| ESPN Colorado HTML | https://www.espn.com/mens-college-basketball/team/stats/_/id/38/season/2027 | 200; current-season team/player statistics. |
| ESPN public JSON | https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/teams/38/statistics?season=2027 | 200; explicit year 2027, CU nine-game counts match the official headline totals on initial inspection. Undocumented endpoint; best-effort, cached, optional corroboration rather than a guaranteed service contract. |
| ESPN schedule | https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/teams/38/schedule?season=2027 | 200; completed games, scores and upcoming events. UTC timestamps must be converted to the venue/game date before matching official local dates. |
| ESPN public game detail | https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/summary?event=401909765 | Candidate public box/PBP source; independently reconcile scores/counts before accepting. Existing official CU PBP reconstruction remains authoritative. |
| NCAA | https://stats.ncaa.org/ | 403 Forbidden in this environment. Do not attempt to bypass the access restriction. |
| College Basketball Data API | https://api.collegebasketballdata.com/teams | 401 without authentication. [Documentation](https://api.collegebasketballdata.com/authentication) requires a bearer API key. |
| College Basketball Data exports | https://www.collegebasketballdata.com/exporter | 200. Provider advertises free CSV export without a key. Useful optional manual source; do not replace already verified official data merely because a CSV is downloadable. |

## Acceptance gates

1. Check the visible season label and every completed game date against the requested season/cutoff. A season query parameter alone is insufficient. Reject cumulative totals containing games beyond the cutoff rather than subtracting games without individual game logs.
2. Require nonnegative integer counting statistics; makes ≤ attempts, threes ≤ field goals, two-point attempts/makes consistent, points = 2 FGM + 3PM + FTM, rebounds = ORB + DRB.
3. Sum individual players to published team totals for attributable counts. Preserve unattributed team rebounds/turnovers as residuals; never assign them to players. Permit only documented individual-minute rounding.
4. Reconcile game-by-game counts and results to cumulative totals, including team and opponent points, wins/losses, games and overtime minutes.
5. Cross-check ESPN completed-game identities/scores and common counting totals where accessible. Keep conflicts visible; do not silently average sources.
6. Preserve URL, retrieval timestamp, raw SHA-256, parser version, checks and accepted through-date. Publish a staged snapshot atomically only after validation. On failure preserve the last verified snapshot and the unchanged V2 fallback.
7. Current cumulative data is for prospective planning as of the displayed cutoff. It cannot be used to replay a November game as though December statistics were already known.

## Valuable optional data requiring user access

- **NCAA 2026–27 men's Division I team/player season statistics and game boxes**, https://stats.ncaa.org/ . A manual download may offer independent totals and additional official game identifiers. Automated access is blocked here; no action is required to use the selected sources.
- **CBBD 2027 games, team/player game statistics, play-by-play and lineup stints**, https://www.collegebasketballdata.com/exporter . Select season 2027, Colorado and supported opponents, with a cutoff no later than the analysis date. Game/player logs could add recent efficiency trends and reconcile possessions; PBP/stints could expand verified lineup coverage. All require the same reconciliation, especially identical game counts and cutoffs. The previous CU lineup export did not match official coverage and remains excluded.
- **CBBD API for reproducible broader coverage**, https://collegebasketballdata.com/key and https://api.collegebasketballdata.com/data-availability . A free key may reduce maintenance and add possession/advanced metrics, but coverage and limits must be checked. Credentials belong only in server environment variables and are not needed for this upgrade.
- **Individual defensive matchup/tracking or tagged film** is absent from these season boxes. Steals, blocks, defensive rebounds and fouls are event proxies; they do not measure containment, rotations, contests, assignments or complete defensive ability. Coach scouting remains necessary. No proprietary tracking subscription is assumed.

## Limits on advanced measures

Recompute descriptive eFG%, 3PA/FGA, 3P%, 2P%, ORB%, DRB%, turnover rates, free-throw attempt rate and estimated pace/efficiency from reconciled counts. Explicitly label estimated possessions and unadjusted efficiency; they are not opponent-adjusted ratings, possession-level truth, or predictions. National percentiles require a genuine national reference dataset; the supported-opponent panel is not one.

## Completed audit and accepted coverage

The follow-up located the **public WMT statistics embedded in the official athletics pages**: [SDSU](https://wmt.games/sandiegostate/stats/season/627574), [Stanford](https://wmt.games/stanford/stats/season/627309), [Purdue](https://wmt.games/purdueboilermakers/stats/season/627558). These are accessible without credentials. ESPN boxes for every completed game provide individual counts and game histories for those three; the game sums agree with the official WMT published team/opponent counts. No manual PDF download was needed. The stale Stanford navigation link was not used.

The accepted December 7 panel has **12 teams, 170 team-player season rows and 115 team-game records**. These are team-specific records, not 115 unique games or 170 globally unique athletes. It covers Colorado and eight of its nine existing opponents, plus Central Arkansas, Cal Poly and Purdue. Each team has 8–11 completed games. Through-dates vary: Portland Dec 1, Stanford Dec 6, the other accepted teams Dec 5. No future scheduled game was treated as played.

**Providence is quarantined:** the official page/player/game sums report 612 field-goal attempts; ESPN reports 613 for the same ten games. The expanded season profile is excluded from all derived metrics, reference means and weights. Its existing verified Nov 14 CU game remains available, explicitly labeled as a one-game fallback. This is a source conflict, not missingness filled with zero.

The pipeline's atomic unit is the snapshot JSON containing **only accepted profiles**, plus explicit rejected-profile reasons. A team failing validation falls back to the unchanged V2 source where available; an unsuccessful CU refresh or fewer than three accepted profiles preserves the last accepted JSON entirely. A partially accepted panel is permitted so one conflicting source does not block all useful data. The report from every attempt is written separately. This refines the initial all-or-nothing panel plan while retaining per-profile validation gates.

`data/intelligence.json` stores all accepted counts, game results, per-profile checks, 72 source-response provenance records and SHA-256 hashes. Raw responses are stored in a content-addressed cache and can be replayed offline. The original `cu_*`, `matchups.json` and `players.csv` fallback files are unchanged from `courtside-v2-verified`.

### Refresh commands

From the repository root, after installing `requirements-data.txt`:

```sh
python tools/refresh_intelligence.py --cache-dir /path/to/intelligence-cache --as-of 2026-12-07
python tools/refresh_intelligence.py --cache-dir /path/to/intelligence-cache --as-of 2026-12-07 --offline
# To fetch new responses rather than reuse immutable cached responses:
python tools/refresh_intelligence.py --cache-dir /path/to/new-cache --as-of YYYY-MM-DD --refresh
python -m unittest discover -v
python v3_experiments.py
node --test frontend/src/domain.test.js
```

Use a separate cache for each dated refresh, retain it for exact replay, review the `.attempt.json` rejection report and accepted through-dates before committing a new snapshot. Missing offline files or damaged hashes fail explicitly. Cumulative endpoints cannot reconstruct past player totals for an earlier cutoff; the pipeline rejects them when completed games extend past the requested date. Use archived dated snapshots for historical work.

No private API key, paid subscription, Kaggle action label or manually hard-coded source statistic enters the accepted panel. No automated refresh schedule or live feed was enabled. The app consumes a reviewed, frozen snapshot rather than contacting data providers on each user action.

The public CSU–CU ESPN game-detail response also exposes play-by-play at the linked summary endpoint (472 events at audit). That confirms access, not normalized possession/lineup validity. V3 does not infer tactical assignments or train possession effects from those events. The existing nine official CU games, 222 verified stints and their original reconstruction audit remain the only accepted historical lineup evidence.
