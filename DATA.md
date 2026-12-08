# CU data: useful facts, explicit assumptions

## V4 final scouting context

`data/scouting.json` adds 13 identities, 202 roster records, 199 linked portrait URLs and 62 accepted completed team-season contexts for 2021–22 through 2025–26. Only 45 histories contain full advanced inputs; metric-level and whole-season gaps remain explicit. Current 2026–27 statistics still use the unchanged V3 snapshot. No historical value or opponent individual profile changes model coefficients. Read [the V4 audit](docs/V4_DATA_AUDIT.md) for exact sources, record-only acceptance, full postseason/date checks, misleading ESPN wrappers, image joins and reproducible refresh. `tools/refresh_scouting.py` shares V3 cache/count infrastructure but writes a separate context file. `scouting.py` uses a separate presentation hash and checks compatibility with the frozen current dataset.


## V3 accepted season panel

The December 7 upgrade adds a separate `data/intelligence.json` snapshot: 12 teams including Colorado, 170 team-player rows and 115 team-game records. Each team has 8–11 games; through-dates are Dec 1–6. The [targeted availability audit](docs/V3_DATA_AUDIT.md) lists all URLs, access results, manual/key options, acceptance checks and refresh commands. The [V3 report](docs/V3_REPORT.md) specifies metric units, peer population, shrinkage, event-proxy limitations and numerical responses.

`tools/refresh_intelligence.py` reuses the official table/box-count infrastructure with separate Sidearm and WMT/ESPN adapters. It hashes/caches raw responses, reconciles player and game counts, compares official/ESPN common totals, rejects future dates and conflicting sources, and atomically publishes only accepted profiles. Failed CU/insufficient-coverage refreshes preserve the accepted file. Individual rejected teams use the unchanged V2 fallback. Providence is rejected for 612 official versus 613 ESPN FGA; it never enters the season reference mean. Missing fields are not zero-filled. Runtime performs no external data fetch.

The current panel is for prospective planning as of its cutoff. Do not apply it to a past decision as though later games were known. Future scheduled game scores are not included. Raw source responses can be replayed from the accompanying cache archive; provider corrections require a new dated snapshot and human review. Public access is not a blanket license to redistribute provider logos, photographs or complete page content. The app stores derived counts/provenance and links portraits from the official CU roster.

The remaining sections document the **preserved V2 source and rating baseline**, which continues to supply Colorado's player ratings, historical reconstruction and one-game fallback. V3 does not overwrite those files.


## Included and verified

The app defaults to a saved 2026–27 CU snapshot through **December 5, 2026**, covering nine games and fourteen players with published statistics. It does not refresh silently during use. The default candidate pool contains nine players with at least 60 recorded season minutes; the sidebar can include all fourteen. This cutoff is a modeling policy, not a determination of actual availability.

- [CU season player totals](https://cubuffs.com/sports/mens-basketball/stats/2026-27): stored in `data/cu_player_stats.csv` as integer counts, preserving attempts and exposure.
- [Season roster](https://cubuffs.com/sports/mens-basketball/roster/2026-27): used to match player identities and positions.
- Official individual game box scores and substitution logs, linked in `data/cu_game_audit.json`: used to reconstruct 222 stretches with unchanged five-player lineups. All nine games passed; there are 76 distinct observed lineups.
- Each reconstructed game covers exactly 2,400 elapsed seconds and 12,000 player-seconds, with five distinct players on court. Each player's reconstructed time agrees with rounded box-score minutes within 61 seconds; the current largest discrepancy is reported in the audit. Simultaneous substitutions are applied together; halves reset the clock but retain players until recorded changes are applied. Games with unsupported overtime, missing events, unknown players, invalid five-player counts, or excessive minute discrepancies are excluded rather than repaired by guesswork.

Published player totals reconcile to team points, field goals, attempts, free throws, assists, steals, and blocks. Player minutes total 1,800. Team rebounds and team turnovers are retained as unattributed events; they are not invented as player statistics. Two roster members without published stat rows are omitted: Luke Mirhashemi and Iaroslav Niagu. Missing statistics do not mean zero ability or confirmed unavailability.

The previously viewed cached CU page covered eight games through December 1. Direct retrieval now supplies nine games through December 5; this snapshot does not mix cutoffs. Small individual-minute differences from ESPN are resolved in favor of official CU counts, not averaged across sources.

## Ratings, not outcome predictions

All ratings are preference-model inputs, not trained estimates or predicted points. Every generated rating can be edited by the coach. The transformation is implemented in `cu_data.evidence()`.

Let M be a player's season minutes. For rate statistic X, let mu_X = 40 * sum(player X) / sum(player minutes). The pooled mean uses player-attributed events, excluding unattributed team rebounds. Adjusted X/40 = 40 * (X + 100*mu_X/40) / (M+100). The 100 prior minutes are an explicit shrinkage assumption.

For shooting, q = (3PM + 20*q_team)/(3PA+20), where q_team = sum(3PM)/sum(3PA). Adjusted shooting volume V is adjusted 3PA/40 using the minute formula above. Thus a player with zero three-point attempts is not treated as a proven 0% shooter.

For security, A = (AST + 10*a_team)/(AST+TO+10), where a_team = sum(AST)/sum(AST+TO). This is an assist-versus-turnover proxy; it is affected by role and is not a direct measurement of ball security.

Clamp the following to [1,10] and round to two decimals:

| Preference rating | Explicit conversion |
|---|---|
| Shooting | 1 + 9 * (0.7*q/0.50 + 0.3*V/8) |
| Creation | 1 + 9 * adjusted AST/40 / 7 |
| Security | 1 + 9 * A |
| Rebounding | 1 + 9 * adjusted REB/40 / 12 |
| Perimeter defense | Neutral 5 until coach supplies scouting |
| Interior defense | Neutral 5 until coach supplies scouting |

The anchors 0.50, 8, 7, and 12, mixture weights, and priors are design assumptions, not fitted or externally validated benchmarks. `cu_experiments.py` tests prior-minute strengths of 50, 100, and 200. Do not interpret sensitivity experiments as predictive validation. Since shooter eligibility uses a derived rating threshold of 7, review this hard requirement alongside the rating assumptions.

Initial handler flags require listed guard position, at least 60 minutes, and adjusted AST/40 >=3. Initial interior-role flags use listed F or C positions. These are role hypotheses for coach review, not observed defensive assignments. Availability=1, total-game cap=32, no actual game minutes or fouls, and fully rested are hypothetical starting assumptions. Season minutes are never copied into current-game minutes or treated as prescribed caps.

## How history helps

The app displays observed minutes and number of games for an exact recommended five. An unseen combination is labeled unobserved rather than given fabricated results. History is sorted by minutes together; there is no ranking by tiny-sample net rating and no player-pair chemistry bonus in the objective.

These nine games do not establish what would happen if an unplayed lineup were used. The current optimizer still uses additive preference scores and hard coaching restrictions. Historical minutes provide context, not a causal claim about performance.

## Excluded source

The [CBBD team lineup exporter](https://www.collegebasketballdata.com/exporter/lineups/team), queried for Colorado / season 2027 with no date restriction on December 7, returned 89 lineup rows totaling 23,405 seconds and 706 points, compared with 21,600 game seconds and 676 points in the official nine-game snapshot. Scope and processing differences were not resolved. No CBBD lineup metrics enter the app, ratings, or optimization results. Reconstructed official logs are used instead. No Kaggle action labels or rewards enter the project.

## Reproduce and refresh

The running app needs only `requirements.txt` and the submitted snapshots. For data preparation and the full test suite:

```sh
python -m pip install -r requirements-data.txt
python tools/refresh_cu_data.py --cache-dir work/cu-refresh-YYYY-MM-DD
python -m unittest discover -v
python cu_experiments.py
```

Use a **new cache directory** to retrieve a fresh snapshot. Reusing a cache rebuilds the same saved source material. Record the cutoff and review all audit results; do not silently replace failed checks or turn missing records into zeros. A refresh updates source CSV/JSON, not the memo's prose, so revise written results after rerunning scenarios. `cu_provenance.json` records source retrieval and preparation times. Optional data preparation uses pandas and lxml; neither is called by the optimizer to fetch remote data at runtime.

## Opponent game samples

`data/matchups.json` contains opponent and CU team totals from the same nine official game box scores, including unattributed team rebounds/turnovers. Source links, game IDs and dates accompany every row; retrieval dates are inherited from the corresponding cached official source records in `cu_provenance.json`. `tools/build_matchups.py --cache-dir work/cu-refresh-YYYY-MM-DD` extracts total rows, verifies both scores against game scoring summaries, and reconciles aggregate CU counts with the official season snapshot. Each opponent has one game, not a season-wide profile.

Effective field-goal percentage = 100*(FGM+0.5*3PM)/FGA. Three-point attempt share = 100*3PA/FGA. Offensive rebound percentage = 100*ORB/(ORB+opponent DRB), using team-attributed rebounds; steals per 40 = steals*200/team player-minutes. The same regulation games contain 200 team player-minutes apiece. No possession-based efficiency, national percentile or reliable opponent player interaction is inferred.

The explicit Matchup response coaching rule compares opponent steals, three-point attempt share and offensive rebound percentage with the other eight opponent observations; it clamps each ratio to [0.75,1.50] and maps them to security, perimeter and rebounding weights. Shooting, creation and interior weights remain 1. This uncalibrated rule expresses a response hypothesis and is fully overrideable. Both defense ratings remain neutral until scouted. Other policies use manual weights; under them the selected opponent is contextual.

Refresh order: run the official refresh script, rebuild matchups from that **same** cache and cutoff, inspect both audits, run tests and regenerate all experiments and memo. The runtime data fingerprint detects changed source files but cannot validate unsupported new data by itself. Respect source access/usage terms; public access alone is not an unrestricted license. The included derived counts are attributed to official sources; private scouting and credentials are excluded.

## Player identity assets

`data/player_identity.json` maps published statistical IDs to jersey numbers, listed positions and official roster portrait URLs extracted from the same saved CU roster page. Portraits are linked to CU Athletics/Sidearm image delivery, attributed in the app, and are not used in any coefficient or optimization. Images remain owned by their source; no unrestricted reuse license or endorsement is asserted. If an image is unavailable, the interface displays initials. Team monograms are explicit fallback identifiers rather than invented official logos.
