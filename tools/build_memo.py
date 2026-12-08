"""Build the final five-page Track B memo from preserved actual V3 experiments."""
from pathlib import Path
import json
from xml.sax.saxutils import escape
import reportlab
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Table,TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
ROOT=Path(__file__).resolve().parents[1]
FONT_DIR=Path(reportlab.__file__).parent/'fonts'
pdfmetrics.registerFont(TTFont('MemoSans',str(FONT_DIR/'Vera.ttf')))
pdfmetrics.registerFont(TTFont('MemoSansBold',str(FONT_DIR/'VeraBd.ttf')))
new=json.loads((ROOT/'v3_results.json').read_text())['records']
sections=[('1. Managerial decision and product',
  [('Purpose and intended user',
    'COURTSIDE OPTIMIZER supports a collegiate coach or basketball operations analyst choosing the next five '
    'players and planning substitutions against a selected opponent. It is a Track B decision-support application '
    'for MSBC 5680, Fall 2026. The coach controls availability, role qualifications, scouting priorities, minutes '
    'limits and actual play/rest history. Gurobi solves the resulting mixed-integer linear model; every '
    'recommendation is independently audited.'),
   ('Decision outputs',
    'The application chooses simultaneous five-player lineups in consecutive two-minute stints and sums their '
    'individual minute allocations. The default 16-minute horizon requires 80 player-minutes; a 40-minute '
    'regulation plan requires 200. An exact next-lineup model offers immediate alternatives, while the rotation '
    'model accounts for future run/rest and scarce minutes. A coach may override a recommendation and explicitly '
    'record actual completed play before replanning.'),
   ('Court-centered workflow',
    'A custom React workstation is served by Streamlit while Python remains authoritative for model inputs, '
    'solver results, audits and ranking. A compact navigation rail opens coaching, matchup, player, strategy, '
    'continuity and evidence workspaces. The initial baseline is actually solved once per session. Bench-to-court '
    'dragging proposes a next-stint lock; court-to-bench dragging proposes a next-stint exclusion. '
    'Unavailable-zone dragging changes horizon eligibility. Click controls provide equivalent actions. Proposals '
    'never overwrite a solved five: the user explicitly reoptimizes. Event IDs and revision tokens reject '
    'duplicate or stale operations.'),
   ('Final opponent scouting experience',
    'V4 completes opponent preparation inside the existing workstation: named team logos/records, observed '
    'personnel leaders, searchable roster portraits and interactive individual profiles, Colorado comparisons, '
    'five completed-season trend charts and a clearly marked partial current season. Tabs distinguish the team '
    'brief, personnel, program history and coaching response. Current policy measures are labeled; historical '
    'data and opponent player profiles remain context only. Paired actual solves link directly to the returned '
    'Colorado court/rotation. V3 drag controls, scenarios, continuity analysis and all other capabilities remain '
    'intact.'),
   ('Interpretation',
    'The objective measures a weighted coaching preference, not predicted points, scoring margin or win '
    'probability. Mathematical optimality is conditional on disclosed assumptions. This independent course '
    'project is not affiliated with or endorsed by CU Athletics. The included five-page memo is a team-review '
    'draft: team identification, final human review, the required recording and Canvas submission remain '
    'outstanding.')]),
 ('2. Verified sources and scouting assumptions',
  [('Frozen current-season foundation',
    'The V3 December 7 snapshot is unchanged: 12 teams including CU, 170 team-player rows and 115 team-game '
    'records. CU player facts cover nine games through December 5 (676 points, 1,800 player-minutes, fourteen '
    'stat-listed players); nine default candidates have at least 60 minutes. The original 222 verified historical '
    'stints remain. Providence season counts still conflict at 612 official versus 613 ESPN FGA and are '
    'quarantined; its verified one-game response remains the fallback. V4 current record/roster identity does not '
    'substitute disputed season statistics.'),
   ('Identity and historical coverage',
    'V4 adds 13 program identities, 202 team-scoped roster identities and 199 published portrait URLs. '
    'Same-team/season exact normalized names or ESPN athlete IDs safely join all 170 statistical identities; '
    'unmatched statistical identities use initials and roster-only players have unavailable counts. The 2021-22 '
    'through 2025-26 audit accepts 62 of 65 team-seasons: 45 full advanced histories, twelve '
    'record/scoring/shooting histories with missing possession inputs, three record/scoring-only and two '
    'record-only. Three season cohorts disagree and remain unavailable. No gap is zero-filled or interpolated.'),
   ('Reconciliation and comparative limits',
    'Official archive season headings, count identities, game sums and ESPN regular-plus-postseason dates/scores '
    'establish completed-season context. ESPN wrappers can misleadingly retain the current year; requested-year '
    'and actual event/calendar evidence plus official corroboration are required. Source-level conflicts exclude '
    'affected fields. Interactive charts distinguish completed and partial seasons, permit a Colorado comparison, '
    'show exact sources and use the equal-season mean of available completed observations with explicit N. '
    'Current 2026-27 values never enter that historical mean. Rosters, coaches, conferences and schedules can '
    'change; history adds no optimization weight.'),
   ('Descriptive metrics and unchanged response',
    'Paired estimated possessions P are the mean of team/opponents FGA-ORB+TO+0.475*FTA. Unadjusted '
    'offense/defense = points scored/allowed per 100 P; pace = 200*P/team player-minutes including overtime. '
    'eFG=(FGM+0.5*3PM)/FGA; ORB%=ORB/(ORB+opponent DRB), with analogous DRB%; TO rates use P. Current 3PA share '
    'and its two-point complement, forced TO% and ORB% map to perimeter, interior, security and rebounding '
    'weights: clamp(1+n/(n+5)*(observation/reference-1),0.75,1.50). The reference is the equal-team mean of ten '
    'other accepted opponents, excluding CU/self. Five prior games, bounds and mappings are coaching assumptions, '
    'not learned effects. Shooting/creation stay 1; manual priorities override as before.'),
   ('Ratings, defense and assets',
    'The four original derived ratings remain unchanged. Count rates use 100 prior minutes at pooled CU rates, '
    'three-point accuracy 20 prior attempts, and security 10 prior AST/TO events; formulas/anchors are in '
    'DATA.md. Defense stays neutral at 5 unless coached. Optional event preferences are '
    'perimeter=clip(1+9*STL40/4) and interior=clip(1+9*(0.7*BLK40/4+0.3*DRB40/10)), bounds 1-10, with the same '
    'count shrinkage. These event scalings omit containment, rotations, contests and assignments. Roster assets '
    'are linked from ESPN with text fallbacks and attribution. No opponent individual defensive rating or '
    'tactical matchup is invented.')]),
 ('3. Mathematical formulation and implementation',
  [('Sets, parameters and variables',
    'Let i index candidate players, t=0,...,T-1 future stints and a six attributes. Each stint has d=2 minutes; T '
    'ranges from 1 to 20. Fixed inputs include ratings r_ia, nonnegative weights w_a with positive sum, '
    'availability, role flags, shooter minimum K, total-game cap M_i, actual minutes m_i, continuous-run limit L, '
    'minimum rest R and continuity cost lambda. Binary x_it selects a player; binary e_it/l_it encode entry/exit. '
    'Actual prior_run defines the current assignment x_i,-1; pregame all current assignments are zero.'),
   ('Objective and units',
    'Define s_i=sum_a(w_a*r_ia)/sum_a(w_a). Maximize d*sum_it(s_i*x_it)-lambda*sum_it(e_it), in preference '
    'score-minutes. At pregame, initial selections are excluded from the entry sum; in-game changes from the '
    'current five count. Defaults are T=8, L=3, R=1, K=2 and lambda=1.5. The separate immediate-lineup solve '
    'maximizes raw preference without continuity, so its first five may differ from the horizon-wide plan.'),
   ('Coverage and resources',
    'For every stint, sum_i x_it=5; handler and interior-qualified counts are each >=1; sum_i shooter_i*x_it>=K, '
    'where shooting>=7 defines qualification. Roles overlap. Unavailable, excluded or fouled-out players have '
    'x_it=0 throughout. Locks enforce x_i0=1; sit-next requests enforce x_i0=0 only in the upcoming stint. A '
    'manual five adds five next-stint locks, retaining existing restrictions. Each player obeys d*sum_t '
    'x_it<=M_i-m_i. Total allocated player-minutes equals 5*d*T. The original model is preserved when the new '
    'next-stint exclusion list is empty.'),
   ('Exact transitions and carried history',
    'Binary constraints e_it-l_it=x_it-x_i,t-1 and e_it+l_it<=1 exactly distinguish entry, exit and unchanged '
    'status. They replace six equivalent inequalities, reducing model size without changing its feasible set or '
    'objective. Every L+1-stint window contains at most L playing assignments, including carried actual streaks. '
    'After exit at t, x_ik<=1-l_it for k=t,...,min(T-1,t+R-1). If prior bench rest is b<R, the first R-b future '
    'stints are off. Actual history is updated only after explicit completed-play confirmation; the remaining '
    'horizon then decreases by two minutes.'),
   ('Solver and failure handling',
    'Local and deployed versions use the same Gurobi 13 formulation, one thread, a 30-second limit and zero '
    'target relative gap. Only OPTIMAL results passing all independent checks are shown as recommendations. '
    'Infeasibility returns one named irreducible inconsistent subsystem, not a unique or smallest repair. Invalid '
    'inputs, unsuccessful statuses and license failures return no recommendation. Runtime, gap, bound and model '
    'dimensions are exported. Integer-model sensitivity uses new scenario solves; no dual-price interpretation is '
    'claimed.')]),
 ('4. Verification and numerical experiments',
  [('Executed preservation and tests',
    'Forty-eight Python tests and ten frontend tests pass, including all V3 regressions and new '
    'historical/calendar/missingness/identity checks. A protected-file hash fixture verifies byte-identical V3 '
    'optimizer, checker, weight policy, current data and saved experiment files. v4_verify.py confirms identical '
    'current inputs and optimization data identity, runs an actual same-objective baseline and audits it. '
    'Historical inspection changes only local presentation state. Both data pipelines replay cached responses '
    'offline; V4 reproduces identical JSON. Browser checks cover profiles, chart controls/gaps, paired '
    'solves/court handoff, Providence fallback and representative desktop/compact layouts.'),
   ('Unchanged baseline and fair comparisons',
    'V4 preserves the actual V3 CSU result 438.976139, versus 407.763269 for the same-input minutes-balancing '
    'benchmark; eleven entrants, 216 variables and 329 constraints. The preserved V2 one-game CSU objective is '
    '435.486607. Those objectives use different weights, so their numeric difference is not improvement. Under '
    'fixed V2 scoring the returned V3 plan has zero loss and unchanged total minutes. All twelve saved opponent '
    'response cases return the same aggregate minutes as balanced references with default neutral defense. Tied '
    'schedules may differ. New historical context deliberately does not force differentiated outcomes.'),
   ('Scenario results',
    'All rows below come from actual runs in v3_results.json. Own objectives have scenario-specific '
    'weights/ratings and are not directly ranked. Common-reference comparison re-evaluates each plan under one '
    'reference and checks its feasibility.'),
   ('Optional-proxy experiment',
    'Explicitly opting all nine players into the disclosed event preferences in the CSU case gives Sanders 4 '
    'rather than 10 minutes, Holland 12 rather than 10, and Feddersen 4 rather than 0. It loses 0.220832 under '
    'the neutral-defense common reference. This demonstrates sensitivity to assumptions, not improved basketball '
    'outcomes. The app allows a coach to opt in one player at a time or supply film-based ratings. Role flags, '
    'constraints and the four original derived ratings remain unchanged.'),
   ('Sensitivity and ties',
    'Six CSU scenarios vary one factor at a time: baseline; four matchup weights times 0.85 and 1.15; the highest '
    'current coefficient player: two defense ratings plus/minus 1; all minute caps minus 2. All six solve '
    'optimally with identical aggregate minutes and three returned next fives. Inman, Dickeson and Malual appear '
    'in all six next fives. Counts describe one returned optimum per scenario, not probabilities or unique '
    'optimality. The cap stress is nonbinding here. No minimax objective, stochastic distribution or '
    'comprehensive uncertainty guarantee is asserted.')]),
 ('5. Managerial recommendations and reproducibility',
  [('Managerial use',
    'Prepare for a specific named opponent: inspect its record, observed personnel and current tendencies '
    'relative to CU, then review five-year program context without confusing it with the current roster. '
    'Distinguish policy inputs from descriptive evidence. Review availability, actual history and workload, run '
    'the current response and inspect the actual feasible rotation. Compare alternatives under a fixed reference. '
    'No change is a valid decision; equal defensive assumptions cannot identify a stronger defender. Preserve '
    'coach overrides and discuss the restrictions driving the result.'),
   ('Material limitations',
    'Current opponent samples contain 8-11 games and CU player facts nine; historical coverage varies by field. '
    'Three completed-season cohorts and disputed current Providence counts remain excluded. Archive/ESPN '
    'agreement is corroboration, not proof against shared upstream errors. Program trends are not national or '
    'schedule-adjusted ratings, current player continuity or causal tactical effects. The model remains additive '
    'preferences without chemistry or win prediction. Event proxies are optional; actual updates are manual and '
    'two-minute boundaries approximate substitution opportunities. Linked assets may disappear. No '
    'staff/predictive validation, live feed, overtime planning or partial-stint model is claimed.'),
   ('Reproducible data and recovery',
    'Install requirements-data.txt. Run tools/refresh_intelligence.py with --cache-dir CACHE --as-of 2026-12-07 '
    'for V3 facts, and tools/refresh_scouting.py with its separate cache for V4 context; add --offline to replay '
    'immutable URL/time/hash responses. The final ZIP includes both caches and a package manifest. Inspect gaps '
    'and dates before any future refresh. Failed/insufficient refreshes preserve accepted files. V4 checks '
    'compatibility with the frozen current-data hash and uses a separate presentation signature. Runtime does not '
    'fetch statistics. V3 is recoverable at courtside-v3-verified; V1/V2 recovery tags are retained.'),
   ('Launch, checks and final package',
    'Use Python 3.12 with requirements.txt and compatible Gurobi access, then python -m streamlit run app.py. The '
    'compiled React component is included; Node is needed only to rebuild with npm ci and npm run build. Run '
    'python -m unittest discover -v; python v4_verify.py; and node --test frontend/src/domain.test.js '
    'frontend/src/scouting.test.js. All 33 V3 scenario bundles and older experiments remain unchanged with full '
    'inputs, versions and diagnostics. The final source/data/memo ZIP and README link the shareable live '
    'deployment. This is the final targeted development iteration.'),
   ('Academic and AI status',
    'This five-page memo and source package are team-review drafts. The team must add identification, review '
    'assumptions and AI disclosure, record 10-15 minutes of actual app use and submit on Canvas by December 10, '
    '2026. The recording is not completed. OpenAI Codex assisted with source audit, data preparation, '
    'formulations, code, tests, interface and writing. No LLM runs inside the coaching app; the team remains '
    'responsible for understanding and accurately presenting results.'),
   ('Primary references',
    'Exact official archive, WMT and ESPN identity/schedule URLs, retrieval times and hashes: '
    'data/intelligence.json and data/scouting.json; audit: docs/V4_DATA_AUDIT.md. CU: '
    'https://cubuffs.com/sports/mens-basketball/stats/2026-27. CSU archive: '
    'https://csurams.com/sports/mens-basketball/stats/2025-26. ESPN roster: '
    'https://www.espn.com/mens-college-basketball/team/roster/_/id/36. Gurobi: '
    'https://docs.gurobi.com/projects/optimizer/en/current/reference/python/model.html. Assignment: supplied MSBC '
    '5680 Fall 2026 Team Project Guidelines, Track B. Detailed final methods/limits: docs/V4_REPORT.md.')])]

styles=getSampleStyleSheet()
for style in styles.byName.values():style.fontName='MemoSans'
for key in ['Title','Heading1','Heading2']:styles[key].fontName='MemoSansBold'
styles['Normal'].fontName='MemoSans';styles['Normal'].fontSize=9.0;styles['Normal'].leading=11.8;styles['Normal'].spaceAfter=7
styles['Title'].fontSize=20;styles['Title'].textColor=colors.HexColor('#373226');styles['Title'].spaceAfter=8
styles['Heading1'].fontSize=15;styles['Heading1'].leading=19;styles['Heading1'].spaceAfter=14
styles['Heading2'].fontSize=10;styles['Heading2'].spaceAfter=4
story=[];text=[]
for idx,(title,items) in enumerate(sections):
    if idx:story.append(PageBreak())
    story.append(Paragraph('COURTSIDE OPTIMIZER | Technical Memo',styles['Title']))
    story.append(Paragraph(escape(title),styles['Heading1']));text.append(title+'\n')
    for h,t in items:
        story.append(Paragraph(escape(h),styles['Heading2']));story.append(Paragraph(escape(t),styles['Normal']));text.append(h+'\n'+t+'\n')
        if idx==3 and h=='Scenario results':
            table=[['Scenario','Raw preference','Entrants','Own objective']]
            for key,label in [('v2-recovery','V2 CSU recovery'),('v3-csu','V3 CSU season'),('response-season:uca','Central Arkansas'),('optional-event-proxies','Optional event proxies')]:
                result=new[key]['result'];row=[label,f"{result['raw_score_minutes']:.3f}",str(result['entrants']),f"{result['objective']:.3f}"];table.append(row);text.append(' | '.join(row))
            tbl=Table(table,colWidths=[150,115,70,115]);tbl.setStyle(TableStyle([('FONTNAME',(0,0),(-1,-1),'MemoSans'),('BACKGROUND',(0,0),(-1,0),colors.HexColor('#373226')),('TEXTCOLOR',(0,0),(-1,0),colors.white),('FONTSIZE',(0,0),(-1,-1),8.8),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#f3f0e8'),colors.white])]))
            story.extend([tbl,Spacer(1,9)])
def footer(c,doc):
    c.setFont('MemoSans',8);c.setFillColor(colors.HexColor('#59656b'));c.drawString(56,30,'MSBC 5680 | V4 final | Dec 7, 2026 | Team-review draft');c.drawRightString(556,30,str(doc.page))
SimpleDocTemplate(str(ROOT/'technical-memo.pdf'),pagesize=(612,792),leftMargin=56,rightMargin=56,topMargin=40,bottomMargin=48).build(story,onFirstPage=footer,onLaterPages=footer)
(ROOT/'technical-memo.txt').write_text('COURTSIDE OPTIMIZER - Technical Memo\nTeam-review draft\n\n'+'\n'.join(text))
