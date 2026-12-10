# Basketball research, display definitions and course connections

Reviewed December 10, 2026. Development preserves release `63448a0`, tag `courtside-submission-63448a0` and its submission package. The accepted December 7 data cutoff, source hashes and experimental files are unchanged. This enhancement changes presentation and coach-selected proposals, not the optimization formulation or default response policy.

## Head-to-head display

Colorado's current solved/benchmark/manual five uses the existing court controls. Opponent portraits, names, jersey numbers and positions reuse the verified team-season identity joins. The displayed opponent estimate consists of the five highest accepted total season minutes, with stable identity tie-breaking. There are no accepted starts counts, so it is never labeled confirmed or most-frequent starters. Providence's disputed season totals remain excluded: no estimated five is manufactured from its roster. The estimate is not a report of current eligibility. Opponent players remain constant while inspecting CU stints and are context, not optimized individual contributions, positions, assignments or substitutions. Threat leaders require 60 season minutes; 3PM/game measures observed production, not shooting talent adjusted for attempts.

## Four Factors: separate from the frozen V3 policy

All new display rates are percentages and use accepted aggregate counts. Each team uses its own observed schedule and through-date, not fabricated direct-matchup data.

| Display | Exact formula | Offensive direction | Defensive view |
|---|---|---|---|
| eFG | 100(FGM+0.5·3PM)/FGA | Higher | Same formula for aggregate opponents; lower allowed |
| TOV | 100·TO/(FGA+0.44·FTA+TO) | Lower | Aggregate opponents; higher forced |
| ORB | 100·ORB/(ORB+opposing DRB) | Higher | Aggregate opponents' ORB share; lower allowed |
| FT production | 100·FTM/FGA | Higher | Aggregate opponents' production; lower allowed |

Zero denominators and absent accepted profiles display unavailable. “Observed advantage” indicates direction in these unadjusted rates, never a causal or predicted matchup edge. The UI treats differences under 0.05 percentage points as similar because it displays one decimal.

V3's existing turnover percentage remains TO divided by the paired estimate 0.5·sum(FGA−ORB+TO+0.475·FTA). Existing FTA/FGA describes free-throw attempt generation; new FTM/FGA describes production. Neither new definition replaces a historical experiment or default coefficient. Oliver's approximate factor weights are not transferred to player-rating weights.

## Research review

| Source | Verified relevance and use | Limits |
|---|---|---|
| [Official NCAA men's playing rules](https://www.ncaa.org/championships/playing-rules/mens-basketball-playing-rules/) | Official current rule-book entry point, including 2026–27 resources. Regulatory source, distinct from coaching choices. | The app's two-minute grid and rest bounds are modeling assumptions, not a complete rules engine. |
| [Dean Oliver / Basketball Reference, Four Factors](https://www.basketball-reference.com/about/factors.html) | Verified definitions: eFG, TOV/(FGA+0.44FTA+TOV), rebounding shares and FTM/FGA. Used as the display framework. | Team factors do not calibrate this application's individual objective coefficients. |
| [Conte et al. (2018), *Investigating the game-related statistics and tactical profile in NCAA division I men's basketball games*, Biology of Sport 35(2), 137–143](https://pmc.ncbi.nlm.nih.gov/articles/PMC6234313/), DOI 10.5114/biolsport.2018.71602 | Twenty close games (1–9 points) from 2013/14. Descriptive winning/losing contrasts motivate looking at shooting and free throws. | Small observational sample; its definitions and tactical findings do not establish causal effects or validate our weights. |
| [Gómez et al. (2017), *Exploring the effects of substituting basketball players in high-level teams*, J Sports Sci 35(3), 247–254](https://pubmed.ncbi.nlm.nih.gov/26986448/), DOI 10.1080/02640414.2016.1161217 | Abstract verified: 1,118 substitutions in 21 Spanish professional games; context varies. Supports discussing substitution context. | Not NCAA calibration, a causal substitution benefit, or justification for λ=1.5/8. |
| [Pernigoni et al. (2024), *Match-related fatigue in basketball: A systematic review*, J Sports Sci 42(18), 1727–1758](https://pubmed.ncbi.nlm.nih.gov/39374409/), DOI 10.1080/02640414.2024.2409555 | Verified PubMed metadata and abstract; 44 included studies. Motivates future evidence-based workload research. | Does not provide player-specific minute caps, injury probabilities or a validated fatigue objective for this roster. |
| [Grassetti et al. (2021), *An extended regularized adjusted plus-minus analysis for lineup management in basketball using play-by-play data*, IMA J Management Mathematics 32(4), 385–409](https://doi.org/10.1093/imaman/dpaa022) | Publisher issue listing verifies title/author/year/pages. Future research pointer only. | Full article not reviewed here; no findings or RAPM implementation claimed. |
| [*Exploring the relationship between basketball rotation and competitive performance using substitution network analysis*, PMID 36895098](https://pubmed.ncbi.nlm.nih.gov/36895098/) | Title verified from PubMed index; the full record was temporarily blocked. | No detailed findings, coefficient validation or implemented network method claimed. |
| [Requested rotation DOI 10.1080/24748668.2014.11868746](https://doi.org/10.1080/24748668.2014.11868746) | Publisher page inaccessible in this bounded review. | Bibliographic details/relevance not sufficiently verified; not used as evidence for an application claim. |

No source directly validates our rating transformations, neutral defense, peer-response shrinkage, entry penalties or rest limits. Those remain explicit project/coach assumptions. Lead protection and comeback are discretionary preference choices, not learned policies. Historical trends remain context.

## Coaching strategy review

The review/apply panel reuses existing ratings, weights and entry penalties. Applying writes an unsolved proposal; Re-optimize performs the actual solve. Its labels show all changed weights or penalty. Manual restrictions and game history stay intact. Existing Strategy ranking and deduplication are preserved.

| Basketball purpose | Supported controls and evidence |
|---|---|
| Balanced matchup | Existing documented team response, or six equal weights |
| Perimeter / glass / possession / shooting | Explicit coach-selected six-weight vectors; neutral defense limitation disclosed |
| Workload / foul trouble | Existing caps, actual fouls, availability and sit-next controls; no foul-risk estimates |
| Closing lineup | Existing remaining/custom window and optional next-stint locks; no new closing-state predictor |
| Continuity | Existing entry penalty; review actual entries and common-reference loss |
| Lead / comeback | Review security/shooting/continuity preferences manually; not automatically prescribed |

Existing Strategy presets remain exactly unchanged. The new single-proposal perimeter configuration is the existing `Perimeter shooting` defensive-response profile from backend.PROFILES, explicitly previewed as weights 1,1,1,3,1,1; the scenario library's existing Perimeter protection experiment still multiplies its current perimeter weight by 1.5. These are different disclosed preference experiments, not renamed equivalents. No distinct rotation is forced.

## Course material

The attached MSBC 5680 practice solutions are review material, not a replacement grading rubric. Actual connections: binary integer selections, linear objective/constraints, eligibility implications, capacity upper bounds and entry/exit linking. Penalty preferences are represented, but soft workload exceptions are not. The integer feasible set is nonconvex even though the algebra is linear. There is no implemented binary-continuous linking, either/or Big-M disjunction, flow model, column/row generation, piecewise workload function, QP/QCQP or NLP. Immediate-lineup enumeration is not column generation. [Workload extension alternatives](WORKLOAD_EXTENSIONS.md) document fixed exceptions, per-minute excess and increasing marginal penalties for separate approval.
