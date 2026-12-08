# CU data: useful facts, explicit assumptions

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
