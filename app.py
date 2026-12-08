"""COURTSIDE OPTIMIZER · run with streamlit run app.py."""
import copy,json
from pathlib import Path
import pandas as pd
import streamlit as st
from backend import ATTRS,PROFILES,settings,scores,load_roster,advance,enumerate_lineups,verification_report
from cu_data import load_cu_roster,facts,evidence,historical_lineups,history_for,read_json,DATA
from matchup import samples,scouting_weights,metrics,weight_evidence
from decision import fingerprint,run,comparison,insights,data_version
import visuals as v
from ui import style,header,brief,chart

st.set_page_config(page_title='COURTSIDE OPTIMIZER',page_icon='🏀',layout='wide',initial_sidebar_state='expanded')
style()
ss=st.session_state
@st.cache_data(show_spinner=False)
def catalog(version):
    return dict(matchups=samples(),facts=facts(),evidence=evidence(),history=historical_lineups(),provenance=read_json('cu_provenance.json'))
cat=catalog(data_version());matchups=cat['matchups'];byopp={r['opponent']:r for r in matchups}
if 'saved' not in ss:ss.saved={}
if 'pending_minutes' in ss:
    value=ss.pop('pending_minutes');ss.segment_complete=value==0
    if value:ss.horizon_minutes=value

def reset_roster():
    ss.roster=load_cu_roster(ss.get('include_limited',False)) if ss.source=='CU official statistics' else load_roster()
    for k in ['solution','roster_workload','roster_ratings','roster_history','locks','exclusions','lock_ids','excluded_ids']:
        ss.pop(k,None)
    ss.segment_complete=False

with st.sidebar:
    st.markdown('<div class="brand">COURTSIDE<br><span style="color:#cfb87c">OPTIMIZER</span></div><p class="muted">Basketball operations / decision support</p>',unsafe_allow_html=True)
    page=st.radio('Workspace',['Command center','Matchup scouting','Court & rotation','Scenario laboratory','Model & verification'],label_visibility='collapsed',key='page')
    st.markdown('<div class="rule"></div>',unsafe_allow_html=True)
    opponent=st.selectbox('Opponent sample',list(byopp),index=len(byopp)-1,key='opponent',help='One verified 2026–27 game against CU per opponent. These are retrospective scouting samples, not live opponent season profiles.')
    source=st.selectbox('Roster source',['CU official statistics','Fictional demonstration'],key='source')
    limited=st.checkbox('Include players with fewer than 60 recorded minutes',value=False,key='include_limited') if source=='CU official statistics' else False
    roster_key=(source,limited)
    if ss.get('roster_key')!=roster_key:
        ss.roster_key=roster_key;reset_roster()
    scenario=st.text_input('Working scenario',value='Matchup baseline',max_chars=70,key='scenario_name')
    with st.expander('Strategy & priorities',expanded=True):
        strategy=st.selectbox('Scoring policy',['Matchup response','Balanced','Protect possession','Spacing','Rebounding'],key='strategy')
        presets={'Balanced':dict.fromkeys(ATTRS,1),'Protect possession':dict(zip(ATTRS,(1,2,3,1,1,1))),'Spacing':dict(zip(ATTRS,(3,2,1,1,1,1))),'Rebounding':dict(zip(ATTRS,(1,1,1,1,1,3)))}
        initial=scouting_weights(byopp[opponent]) if strategy=='Matchup response' else presets[strategy]
        custom=st.checkbox('Override attribute weights',key='custom_weights')
        if custom:
            weights={a:st.number_input(a.capitalize(),min_value=0.0,max_value=5.0,value=float(initial[a]),step=.1,key=f'w_{opponent}_{strategy}_{a}') for a in ATTRS}
        else:weights=initial
        st.caption('Preferences change objective coefficients. Coverage, minutes and rest are hard restrictions.')
    with st.expander('Horizon & workload',expanded=False):
        mins=st.number_input('Planning minutes',min_value=2,max_value=40,value=16,step=2,key='horizon_minutes',help='40 regulation minutes require 200 player-minutes. Shorter plans require five times their horizon.',on_change=lambda:ss.update(segment_complete=False))
        maxrun=st.slider('Maximum continuous play (stints)',1,6,3,key='maxrun',help='Each stint is two minutes; 3 means a maximum six-minute playing spell.')
        rest=st.slider('Minimum rest after exit (stints)',1,3,1,key='rest')
        shooters=st.slider('Required shooters per stint',0,5,2,key='shooters',help='A shooter has derived or coach-edited shooting rating ≥7. Review this policy with the rating assumptions.')
        penalty=st.slider('Continuity penalty per entrant',0.0,10.0,1.5,.5,key='penalty',help='Preference score-minutes sacrificed per entering player. Higher values prefer fewer changes.')
    # Widget is always present, so the committed horizon survives navigation.
    mins=ss.get('horizon_minutes',16);maxrun=ss.get('maxrun',3);rest=ss.get('rest',1);shooters=ss.get('shooters',2);penalty=ss.get('penalty',1.5)
    st.button('Reset roster and game state',on_click=reset_roster)

context_area=st.container()
players=ss.roster
names={p['id']:p['name'] for p in players}
# Roster edits occur before construction of the shared immutable solve snapshot.
if page=='Court & rotation':
    st.markdown('<div class="eyebrow">Roster preparation</div>',unsafe_allow_html=True)
    with st.expander('Configure availability, ratings and actual game state',expanded=False):
        tabs=st.tabs(['Availability & workload','Scouting ratings','Actual game history'])
        definitions=[(['available','minutes_cap','handler','big'],'roster_workload'),(list(ATTRS),'roster_ratings'),(['minutes_played','prior_run','prior_rest','fouls'],'roster_history')]
        for tab,(fields,key) in zip(tabs,definitions):
            with tab:
                frame=pd.DataFrame([{k:p[k] for k in ['id','name']+fields} for p in ss.roster])
                edited=st.data_editor(frame,hide_index=True,disabled=['id','name'],key=key,width='stretch',column_config={'available':st.column_config.NumberColumn('Available (0/1)',min_value=0,max_value=1,step=1),'minutes_cap':st.column_config.NumberColumn('Total-game cap (min)',min_value=0,max_value=40,step=1),'handler':'Handler qualified (0/1)','big':'Interior qualified (0/1)'})
                mapping={p['id']:p for p in ss.roster}
                for row in edited.to_dict('records'):
                    for k in fields:
                        val=row[k]
                        if isinstance(val,(int,float)) and float(val).is_integer():val=int(val)
                        mapping[row['id']][k]=val
        st.caption('Roles overlap; there are no optimized positional assignments. Current five have prior_run >0; bench players have prior_rest >0. Run/rest values count completed two-minute stints. Minutes and fouls describe this game, not season totals.')
        selected_locks=st.multiselect('Lock into next lineup only',list(names),format_func=names.get,default=ss.get('lock_ids',[]),key='locks')
        ss.lock_ids=ss['locks']
        selected_exclusions=st.multiselect('Exclude for entire remaining horizon',list(names),format_func=names.get,default=ss.get('excluded_ids',[]),key='exclusions')
        ss.excluded_ids=ss['exclusions']
    players=ss.roster
locks=ss.get('lock_ids',[]);exclusions=ss.get('excluded_ids',[])
# Source changes must not carry IDs from another roster.
locks=[i for i in locks if i in names];exclusions=[i for i in exclusions if i in names]
c=settings(stints=mins//2,max_run=maxrun,min_rest=rest,min_shooters=shooters,continuity=penalty,weights=weights,locks=locks,exclusions=exclusions)
context=dict(opponent_id=byopp[opponent]['id'],opponent=opponent,strategy=strategy,roster=source,include_limited=limited,weight_policy='custom' if custom else strategy)
try:current_id=fingerprint(players,c,context)
except (ValueError,TypeError):current_id=None
bundle=ss.get('solution');fresh=bool(bundle and current_id==bundle.get('fingerprint'));valid=fresh and bundle['result']['status']=='OPTIMAL'
with context_area:
    header(opponent,source,scenario,mins,valid)
if ss.get('segment_complete'):st.info('The planned segment has been recorded. Set a new planning horizon to continue; actual minutes and history are preserved.')
if bundle and not fresh:st.warning('Inputs changed. The last solution is out of date. Run optimization to update every view; saved scenarios remain reproducible snapshots.')
if source=='Fictional demonstration':st.caption('Fictional roster and ratings; opponent facts remain observed historical context. No claim is made that these fictional players represent CU athletes.')
run_col,explain_col=st.columns([1.5,3])
with run_col:
    solve=st.button('Run optimization',type='primary',disabled=bool(ss.get('segment_complete')))
with explain_col:st.caption(f'{len(players)} candidates · {mins} game minutes · {5*mins} required player-minutes · '+('6 derived/scouting attributes' if source=='CU official statistics' else 'Fictional scouting attributes'))
if solve:
    ss.pop('solution',None)
    try:
        with st.status('Building and solving the decision model…',expanded=False) as progress:
            value=run(players,c,context,scenario)
            progress.update(label=f"{value['result']['status']} · {value['elapsed_seconds']:.2f}s including benchmark and verification",state='complete' if value['result']['status']=='OPTIMAL' else 'error')
        ss.solution=value
        st.rerun()
    except Exception as error:
        st.error(f'No recommendation generated: {error}. Review inputs and Gurobi access.')
        ss.solve_error=str(error)
        bundle=None;fresh=False;valid=False
if fresh and not valid:
    st.error('No certified recommendation: '+bundle['result']['status'])
    conflicts=bundle['result'].get('conflicts',[])
    if conflicts:st.write('One conflicting restriction set:',', '.join(conflicts))
    st.caption('No restrictions were relaxed. Review eligibility, locks, role coverage, shooting requirements, minutes, and rest. A conflict set is not a unique or smallest repair.')

sample=byopp[opponent];oppstats=metrics(sample['opponent_stats'],sample['cu']);custats=metrics(sample['cu'],sample['opponent_stats'])

def results_summary():
    if not valid:return
    r=bundle['result'];b=bundle['baseline'];columns=st.columns(4)
    columns[0].metric('Preference objective',f"{r['objective']:.2f}")
    columns[1].metric('Against feasible benchmark',f"{r['objective']-b['objective']:+.2f}" if b['status']=='FEASIBLE' else 'No feasible benchmark')
    columns[2].metric('Entering players',r['entrants'])
    columns[3].metric('Solver / certified gap',f"{r['diagnostics']['solver_seconds']:.2f}s / {100*r['diagnostics']['gap']:.2f}%")
    st.caption('Objective and improvement are preference score-minutes, not predicted scoring or wins. The benchmark uses the same inputs and constraints.')

if page=='Command center':
    left,right=st.columns([1.5,1])
    with left:
        st.subheader('The coaching decision')
        brief('A matchup changes priorities. Constraints determine what is possible.',f"{opponent} attempted {oppstats['three_share']:.1f}% of its field goals from three and recovered {oppstats['offensive_rebound_pct']:.1f}% of available offensive rebounds in the {sample['date']} game against CU. The matchup-response policy converts shot mix, steals and offensive rebounding into bounded attribute weights. One game is a scouting sample, not a stable estimate of team strength.")
        if strategy!='Matchup response':st.caption('You selected a manual policy. Opponent selection is contextual unless you choose Matchup response or edit weights.')
        if valid:
            for text in insights(bundle)[:2]:st.write(text)
        else:st.write('Select a matchup and planning horizon, review player restrictions in Court & rotation, then run the optimizer. Compare a workload or strategy alternative in Scenario laboratory.')
    with right:
        st.subheader('Decision boundary')
        st.markdown(f'**{mins} minutes** to plan · **{5*mins} player-minutes** to allocate\n\n**{len(players)} players** in the candidate pool\n\n**{maxrun*2} minutes** maximum continuous play\n\n**{rest*2} minutes** minimum rest after exit')
        st.caption('CU starts with assumed availability, 32-minute caps, neutral defensive ratings and a rested hypothetical state. Edit these before modeling an actual game.')
    results_summary()
    if valid:
        st.subheader('Where the minutes go')
        chart(v.allocation(players,bundle['result']['minutes'],bundle['baseline'].get('minutes')),'home_allocation')
    st.caption('Independent course project · Not affiliated with or endorsed by CU Athletics · Official CU snapshot through December 5, 2026.')

elif page=='Matchup scouting':
    st.subheader('Observed matchup → explicit scoring policy')
    st.caption(f"Scouting sample: one game on {sample['date']}. CU {sample['cu']['points']} – {sample['opponent_stats']['points']} {opponent}. No national percentiles or season-wide opponent ratings are inferred.")
    chart(v.matchup_chart(custats,oppstats),'matchup_chart')
    st.markdown('**What reaches the optimization**')
    st.dataframe(weight_evidence(sample),hide_index=True,width='stretch')
    st.latex(r'w_a=\min(1.50,\max(0.75,\text{opponent sample measure}/\text{other-opponent sample mean}))')
    st.caption('Security uses steals per 40 minutes; perimeter defense uses three-point attempt share; rebounding uses offensive rebound percentage. Shooting, creation and interior defense stay at 1. These are coach-policy response rules, not estimated causal effects. Other-opponent means use the other eight CU game samples.')
    st.dataframe([{'Attribute':a.capitalize(),'Active weight':round(weights[a],3),'Normalized share':f'{weights[a]/sum(weights.values()):.1%}' if sum(weights.values()) else 'Undefined'} for a in ATTRS],hide_index=True,width='stretch')
    if all(p['perimeter']==5 for p in players):st.info('Perimeter defense is neutral for all current players. A higher perimeter weight cannot distinguish their defensive skill; enter scouting ratings before interpreting it as a defensive matchup advantage.')
    st.caption('Effective field-goal percentage is contextual only. The comparison bars do not themselves enter the solver. Rebounding percentage uses offensive rebounds / (offensive rebounds + opponent defensive rebounds).')
    st.markdown(f"[Official game source]({sample['source']})")

elif page=='Court & rotation':
    results_summary()
    if not valid:st.info('Configure the roster above and run optimization to see a certified lineup and time-indexed rotation.')
    else:
        r=bundle['result']
        if ss.get('court_stint',1)>len(r['lineups']):ss.court_stint=1
        t=st.slider('Inspect planned stint',1,len(r['lineups']),1,key='court_stint') if len(r['lineups'])>1 else 1
        q=r['lineups'][t-1];left,right=st.columns([1.4,1])
        with left:
            st.subheader(f'On court / minute {(t-1)*2}–{t*2}')
            event=chart(v.court(players,q,r['minutes'],scores(players,c)),f'court_{bundle["fingerprint"]}_{t}',on_select='rerun')
            st.caption('Click a player marker or choose a player at right. Court placement is illustrative: the solver chooses simultaneous lineups and minutes, not positions, shot locations, or tactical movement.')
            if source=='CU official statistics':
                h=history_for(q);st.caption(f"This five: {h['minutes']:.2f} observed minutes across {h['games']} games." if h else 'This five is unobserved in the verified sample; treat it as an untested combination.')
        with right:
            chosen=event.selection.points if event and hasattr(event,'selection') else []
            if chosen:
                picked=chosen[0].get('customdata',[None])[0]
                if picked in names and ss.get('last_court_pick')!=picked:ss.inspect_player=picked;ss.last_court_pick=picked
            if ss.get('inspect_player') not in names:ss.inspect_player=q[0]
            pid=st.selectbox('Inspect player',list(names),format_func=names.get,key='inspect_player');p=next(p for p in players if p['id']==pid)
            st.subheader(p['name'])
            b=bundle['baseline'];st.metric('Planned additional minutes',r['minutes'][pid],f"{r['minutes'][pid]-b['minutes'][pid]:+} vs policy" if b['status']=='FEASIBLE' else None)
            st.write(f"Preference coefficient: **{scores(players,c)[pid]:.3f}** · Cap remaining: **{p['minutes_cap']-p['minutes_played']} min**")
            st.write('Handler qualified: '+('yes' if p['handler'] else 'no')+' · Interior qualified: '+('yes' if p['big'] else 'no'))
            st.caption(f"Actual minutes {p['minutes_played']} · Fouls {p['fouls']} · Current play/rest {p['prior_run']}/{p['prior_rest']} stints · Available {'yes' if p['available'] else 'no'}. Next-lineup lock: {'yes' if pid in locks else 'no'}; excluded: {'yes' if pid in exclusions else 'no'}.")
            if source=='CU official statistics':
                fact=next(f for f in cat['facts'] if f['id']==pid);st.caption(f"Observed: {fact['minutes']} season minutes · {fact['three_pm']}/{fact['three_pa']} three-pointers · {fact['assists']} assists / {fact['turnovers']} turnovers. The displayed coefficient is derived, not a performance prediction.")
            st.dataframe([{'Attribute':a.capitalize(),'Rating':p[a],'Weight':round(weights[a],3)} for a in ATTRS],hide_index=True,width='stretch')
        st.subheader('Rotation timeline')
        chart(v.timeline(players,r,c),'rotation_timeline')
        chart(v.allocation(players,r['minutes'],bundle['baseline'].get('minutes')),'rotation_allocation')
        st.dataframe([{'Player':p['name'],'Actual min':p['minutes_played'],'Planned min':r['minutes'][p['id']],'Cap':p['minutes_cap'],'Unused cap':p['minutes_cap']-p['minutes_played']-r['minutes'][p['id']]} for p in players],hide_index=True,width='stretch')
        with st.expander('Immediate next-lineup alternatives'):
            alts=enumerate_lineups(players,c)[:5]
            st.dataframe([{'Five':', '.join(names[i].split()[-1] for i in a['players']),'Immediate preference score':round(a['score'],3),'Gap':round(alts[0]['score']-a['score'],3)} for a in alts],hide_index=True,width='stretch')
            st.caption('Immediate lineup selection ignores future stints and continuity. It can differ from the rotation’s first five.')
        with st.expander('Record actual completed play'):
            actual=st.multiselect('Actual five for a completed two-minute stint',list(names),default=r['lineups'][0],format_func=names.get,key='actual_'+bundle['fingerprint'])
            happened=st.checkbox('This stint actually happened; update minutes and history')
            if st.button('Commit actual completed stint',disabled=not happened):
                if len(actual)!=5:st.error('Choose exactly five actual players.')
                else:
                    ss.roster=advance(players,actual,2);ss.pending_minutes=max(0,mins-2)
                    ss.pop('solution',None)
                    for key in ['roster_workload','roster_ratings','roster_history']:ss.pop(key,None)
                    st.rerun()
        st.download_button('Export this plan and all inputs',json.dumps(bundle,indent=2),'courtside-plan.json','application/json')

elif page=='Scenario laboratory':
    st.subheader('Make the tradeoff explicit')
    st.caption('Save a baseline, change the shared inputs, run again, and save the alternative. Saved scenarios retain their entire roster, configuration, matchup, data version and solver evidence.')
    name=st.text_input('Save current solve as',value=scenario,key='save_name')
    if st.button('Save current scenario',disabled=not fresh):
        ss.saved[name or 'Unnamed scenario']=copy.deepcopy(bundle);st.success('Scenario saved for this session.')
    if st.button('Run baseline + workload + continuity experiments'):
        try:
            with st.spinner('Solving three independent scenarios and their benchmarks…'):
                baseline=run(players,c,context,'Baseline')
                limited_players=copy.deepcopy(players);key=max(players,key=lambda p:scores(players,c)[p['id']])['id']
                target=next(p for p in limited_players if p['id']==key);target['minutes_cap']=min(target['minutes_cap'],target['minutes_played']+8)
                workload=run(limited_players,c,context,'Key player capped at 8 additional minutes')
                continuous=run(players,dict(c,continuity=8),context,'Continuity penalty 8')
                for record in [baseline,workload,continuous]:ss.saved[record['name']]=record
            st.success('Three actual optimization runs completed. Compare their feasibility and decisions below.')
        except Exception as e:st.error('Experiment failed: '+str(e))
    if ss.saved:
        st.dataframe([{'Scenario':n,'Opponent':b['inputs']['context']['opponent'],'Horizon':b['inputs']['config']['stints']*2,'Status':b['result']['status'],'Raw preference':round(b['result']['raw_score_minutes'],3) if b['result']['status']=='OPTIMAL' else None,'Entrants':b['result'].get('entrants'),'Own objective':round(b['result']['objective'],3) if b['result']['status']=='OPTIMAL' else None} for n,b in ss.saved.items()],hide_index=True,width='stretch')
        st.caption('Own-objective values may use different weights or continuity penalties. Use the common-reference comparison below for meaningful scoring.')
        cols=st.columns(2);keys=list(ss.saved)
        ref=cols[0].selectbox('Reference scenario',keys,key='reference_name');candidate=cols[1].selectbox('Candidate scenario',keys,index=min(1,len(keys)-1),key='candidate_name')
        a=ss.saved[ref];b=ss.saved[candidate];comp=comparison(a,b)
        if comp['comparable']:
            st.metric('Candidate − reference under reference scoring',f"{comp['delta']:+.3f} preference score-minutes")
            st.write('Candidate feasible under reference restrictions: **'+('yes' if comp['candidate_feasible_under_reference'] else 'no')+'**')
            if not comp['candidate_feasible_under_reference']:st.warning('The candidate violates at least one reference restriction. The common score is descriptive; do not claim dominance or equivalent feasibility.')
            chart(v.deltas(a['inputs']['players'],comp['minutes_delta']),'scenario_deltas')
            rows=[]
            for record in [a,b]:
                cfg=record['inputs']['config'];result=record['result'];ps=record['inputs']['players']
                rows.append({'Scenario':record['name'],'Raw preference':round(result['raw_score_minutes'],3),'Entrants':result['entrants'],'Penalty per entrant':cfg['continuity'],'Fully used minute caps':sum(p['minutes_played']+result['minutes'][p['id']]==p['minutes_cap'] for p in ps),'Required player-minutes':cfg['stints']*cfg['duration']*5})
            st.dataframe(rows,hide_index=True,width='stretch')
            st.caption('Each row uses its own inputs. A binding cap is reported as utilization, not a marginal-value estimate. The comparison above rescores both allocations under reference inputs.')
            with st.expander('Exactly what changed',expanded=True):
                for change in comp['changes']:st.write(change)
                if not comp['changes']:st.write('No model inputs differ.')
        else:st.info(comp['reason'])
        st.download_button('Export reproducible scenario library',json.dumps(ss.saved,indent=2),'courtside-experiments.json','application/json')
        st.caption('Scenarios are stored in this browser session. Export before closing or reloading; there is no account database.')
    else:brief('Start with an actual baseline solve.','Use Run optimization, then save the current scenario. The experiment button also solves a baseline and two alternatives from the current inputs; no saved numerical result is hard-coded.')

elif page=='Model & verification':
    tabs=st.tabs(['Formulation','Current solution audit','Data evidence'])
    with tabs[0]:
        st.subheader('One mixed-integer model. Explicit decisions.')
        st.write('A coach assigns five players to each upcoming two-minute stint. Binary x selects on-court players; binary e and l encode entry and exit. Player positions and tactical movement are not decision variables.')
        st.latex(r's_i=\frac{\sum_a w_a r_{ia}}{\sum_a w_a},\qquad\max\ d\sum_{i,t}s_i x_{it}-\lambda\sum_{i,t}e_{it}')
        st.caption('Ratings and coaching weights determine preference value. The continuity penalty trades that value against entering players; the pregame initial selection is excluded.')
        st.latex(r'\sum_i x_{it}=5;\quad\sum_i h_i x_{it}\ge1;\quad\sum_i b_i x_{it}\ge1;\quad\sum_i q_i x_{it}\ge K')
        st.caption('Every stint covers five players, at least one qualified handler and interior player, and the required number of shooters. Role qualifications overlap.')
        st.latex(r'd\sum_t x_{it}\le M_i-m_i;\quad e_{it}-l_{it}=x_{it}-x_{i,t-1};\quad e_{it}+l_{it}\le1')
        st.caption('Actual minutes plus planned minutes cannot exceed the cap. Exact binary transitions encode who enters and leaves.')
        st.latex(r'\sum_{k=t-L}^{t}x_{ik}\le L;\qquad x_{ik}\le1-l_{it}\quad(k=t,\ldots,t+R-1)')
        st.caption('Any L+1-stint window must contain rest. After an exit, the player stays off for R stints, counting the exit stint. Windows include carried actual play/rest history. Availability and exclusions fix assignments to zero; locks fix the next assignment to one.')
        st.write('**Sets:** candidate players i, future stints t, six attributes a. **Inputs:** ratings r, weights w, caps M, actual minutes m, role flags h/b/q, duration d, shooter minimum K, continuous-run limit L, rest R, continuity λ. Gurobi solves the binary linear model with zero target gap and a 30-second limit. Non-optimal results are withheld.')
        st.info('Shadow prices and reduced-cost interpretations are not presented for this integer model. Sensitivity uses independently solved scenarios. Optimality applies to the preference model, not real-world basketball outcomes.')
        st.markdown('[Full formulation](https://github.com/jaxon-rileycombs/courtside-optimizer/blob/main/MODEL.md) · [Data transformations](https://github.com/jaxon-rileycombs/courtside-optimizer/blob/main/DATA.md)')
    with tabs[1]:
        if valid:
            r=bundle['result'];st.dataframe(r['verification'],hide_index=True,width='stretch')
            st.json(r['diagnostics'])
            st.dataframe([{'Stint':t+1,'Handler slack':sum(p['handler'] for p in players if p['id'] in q)-1,'Interior slack':sum(p['big'] for p in players if p['id'] in q)-1,'Shooter slack':sum(p['shooting']>=7 for p in players if p['id'] in q)-c['min_shooters']} for t,q in enumerate(r['lineups'])],hide_index=True,width='stretch')
            st.caption('Slacks are counts above coverage minimums. Zero is binding in this plan; it does not establish a marginal value.')
        else:st.info('Run the current configuration to inspect its independent audit. No always-green verification indicators are shown.')
    with tabs[2]:
        meta=cat['provenance'];st.write(f"Official snapshot: {meta['games']} games through {meta['through_date']}; retrieved {meta['retrieved_at_utc']}. Data version: {data_version()}.")
        st.markdown(f"[Season statistics]({meta['source']}) · [Roster]({meta['roster_source']})")
        st.write('Observed counts stay separate from derived preference ratings and coaching assumptions. Four ratings use disclosed pooling/shrinkage. Both defensive ratings start neutral. The initial handler/interior flags, available status, caps and rest rules are coach-review assumptions. Two roster players have no published statistical rows and are omitted rather than assigned zero ability.')
        st.dataframe(pd.DataFrame(cat['evidence'])[['name','games','minutes','three_pm','three_pa','adjusted_three_pct','adjusted_assists_per40','adjusted_rebounds_per40','sample']],hide_index=True,width='stretch',column_config={'name':'Player','minutes':'Season minutes','three_pm':'Three-point makes','three_pa':'Three-point attempts','adjusted_three_pct':'Adjusted three-point %','adjusted_assists_per40':'Adjusted assists / 40 min','adjusted_rebounds_per40':'Adjusted rebounds / 40 min'})
        st.caption('Adjusted values use 20 prior three-point attempts and 100 prior minutes blended with pooled CU rates; the prior strengths and 1–10 conversions are assumptions. See Data transformations for every formula.')
        with st.expander('All observed five-player combinations'):
            st.dataframe([{'Five':q['lineup'],'Observed minutes':q['minutes'],'Games':q['games']} for q in cat['history']],hide_index=True,width='stretch')
            st.caption('76 combinations sorted by minutes together, not performance. Unseen combinations are untested in this sample.')
        st.dataframe(read_json('cu_game_audit.json'),column_order=['game_id','status','stints','max_minutes_error_seconds','source'],hide_index=True,width='stretch')
        st.caption('Nine official game logs reconcile 40 game minutes and five players throughout, within 61 seconds of each rounded player-minute total. This is a reconstruction consistency check, not independent video validation. The un-reconciled CBBD export and unexplained Kaggle action labels are excluded.')
        st.download_button('Download official player totals',(DATA/'cu_player_stats.csv').read_text(),'cu-player-stats.csv','text/csv')
        st.download_button('Download verified historical stints',(DATA/'cu_verified_stints.json').read_text(),'cu-verified-stints.json','application/json')
