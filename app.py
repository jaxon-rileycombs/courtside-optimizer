"""Run with: streamlit run app.py"""
import json
import pandas as pd
import streamlit as st
from backend import ATTRS, PROFILES, load_roster, settings, scores, enumerate_lineups, optimize, advance
from cu_data import load_cu_roster, history_for, read_json
from cu_views import show_evidence

st.set_page_config(page_title='CourtSide Optimizer', page_icon='🏀', layout='wide')
st.title('CourtSide Optimizer')
st.caption('Explainable basketball lineup and rotation planning')
st.info('Scouting scores express coaching preferences. They are not predicted points or win probabilities. Independent project; not affiliated with or endorsed by CU Athletics.')
mode=st.sidebar.selectbox('Roster source',['CU official statistics','Fictional demonstration'])
cu_mode=mode=='CU official statistics'
include_limited=st.sidebar.checkbox('Include players with fewer than 60 recorded minutes',value=False) if cu_mode else False
roster_key=(mode,include_limited)
def initial_roster():
    return load_cu_roster(include_limited=include_limited) if cu_mode else load_roster()
if st.session_state.get('roster_mode') != roster_key:
    st.session_state.roster_mode=roster_key
    st.session_state.roster=initial_roster()
    for key in ['solution','roster_editor','locks','exclusions']:
        st.session_state.pop(key,None)
if cu_mode:
    show_evidence()
    st.caption('Candidate pool: '+('all 14 players with recorded statistics.' if include_limited else 'nine players with at least 60 recorded minutes. Use the sidebar to include limited-sample players.'))
    st.info('Planning assumptions: everyone available, fully rested, no current-game minutes or fouls, 32-minute caps. Edit these before modeling a real game. Defensive ratings start at neutral 5 and require scouting input.')
else:
    st.caption('All players and ratings in this mode are fictional.')
with st.sidebar:
    st.header('Prepare matchup')
    profile = st.selectbox('Opponent / strategic response', list(PROFILES))
    st.caption('Profiles are explicit strategy assumptions; adjust them below to test another response.')
    weights = {a: st.slider(a.capitalize()+' weight', 0, 5, PROFILES[profile][j], key=f'{profile}_{a}') for j,a in enumerate(ATTRS)}
    st.header('Planning horizon')
    n = st.slider('Remaining stints', 1, 12, 8)
    st.caption('Each stint is two minutes. Enter history in completed two-minute stints. Replan at a legal substitution opportunity.')
    max_run = st.slider('Maximum consecutive playing stints', 1, 6, 3)
    min_rest = st.slider('Minimum bench stints after exit', 1, 3, 1)
    shooters = st.slider('Minimum shooters (rating ≥7)', 0, 5, 2)
    penalty = st.slider('Continuity penalty per entering player', 0.0, 10.0, 1.5, .5)
    st.caption('One qualified ball handler and one interior player are required in every stint.')
    if st.button('Reset roster and game state'):
        st.session_state.roster = initial_roster()
        for key in ['solution','roster_editor','locks','exclusions']:
            st.session_state.pop(key,None)
        st.rerun()
st.subheader('Manage roster and actual game state')
st.caption('Edit 1–10 ratings, 0/1 availability and role qualifications, total-game minutes caps, actual minutes played, and fouls. Five fouls excludes a player. Current five: prior_run > 0. Others: prior_rest > 0. Pregame: all prior_run=0. Use the same two-minute grid for history and planning.')
frame = st.data_editor(pd.DataFrame(st.session_state.roster), hide_index=True, disabled=['id','name'], key='roster_editor', width='stretch')
players = frame.to_dict('records')
# Pandas supplies ordinary numeric scalars after to_dict; coerce integral numeric fields explicitly.
for p in players:
    for k in (*ATTRS,'handler','big','available','minutes_cap','minutes_played','prior_run','prior_rest','fouls'):
        if isinstance(p[k], (int,float)) and float(p[k]).is_integer():
            p[k] = int(p[k])
names = {p['id']:p['name'] for p in players}
locks = st.multiselect('Lock into next lineup only', list(names), format_func=names.get,key='locks')
exclusions = st.multiselect('Exclude for entire remaining horizon', list(names), format_func=names.get,key='exclusions')
c = settings(stints=n, max_run=max_run, min_rest=min_rest, min_shooters=shooters,
             continuity=penalty, weights=weights, locks=locks, exclusions=exclusions)
if st.button('Optimize lineup and rotation', type='primary'):
    st.session_state.pop('solution',None)
    try:
        alternatives = enumerate_lineups(players,c)
        one = optimize(players,c,single=True)
        rotation = optimize(players,c)
        st.session_state.solution = dict(players=players,config=c,alternatives=alternatives,single=one,rotation=rotation,roster_source=mode,provenance=read_json('cu_provenance.json') if cu_mode else {'type':'fictional'})
    except Exception as e:
        st.error(f'Could not solve: {e}. Check inputs and your Gurobi license. No recommendation was generated.')
sol = st.session_state.get('solution')
if sol:
    if sol['players'] != players or sol['config'] != c:
        st.warning('Inputs changed. Optimize again before using or exporting recommendations.')
    else:
        st.subheader('Compare next-lineup alternatives')
        st.write('Solver status:',sol['single']['status'])
        if sol['alternatives']:
            table=[]
            best=sol['alternatives'][0]['score']
            for a in sol['alternatives'][:5]:
                chosen=[p for p in players if p['id'] in a['players']]
                row={'Lineup':', '.join(names[i] for i in a['players']), 'Preference score':round(a['score'],3), 'Gap to best':round(best-a['score'],3)}
                row.update({a:round(sum(p[a] for p in chosen)/5,2) for a in ATTRS})
                if cu_mode:
                    h=history_for(a['players'])
                    row['Observed minutes']=h['minutes'] if h else 'Not observed in sample'
                    row['Observed games']=h['games'] if h else 0
                table.append(row)
            st.dataframe(table,hide_index=True,width='stretch',column_config={'Lineup':st.column_config.TextColumn(width='medium'),'Preference score':st.column_config.NumberColumn(width='small'),'Gap to best':st.column_config.NumberColumn(width='small')})
            st.caption('Score is the sum of weighted player ratings (5–50). Attribute columns are lineup means. Alternatives satisfy next-stint minutes, rest, roles, locks, and availability. Rotation planning can choose a different next five to preserve future feasibility.')
        else:
            st.warning('No feasible next lineup.')
        r=sol['rotation']
        st.subheader('Remaining rotation')
        st.write('Solver status:',r['status'])
        if cu_mode and r['status']=='OPTIMAL':
            h=history_for(r['lineups'][0])
            st.caption(f"First planned five: {h['minutes']} observed minutes across {h['games']} games." if h else 'First planned five has not been observed in the verified sample. Treat it as an untested combination.')
        if r['status']=='OPTIMAL':
            cols=st.columns(3)
            cols[0].metric('Preference score-minutes',f"{r['raw_score_minutes']:.2f}")
            cols[1].metric('Entering players',r['entrants'])
            cols[2].metric('Penalized objective',f"{r['objective']:.2f}")
            rows=[]
            prev={p['id'] for p in players if p['prior_run']}
            for t,q in enumerate(r['lineups']):
                rows.append({'Stint':t+1,'Minutes from now':f'{2*t}–{2*t+2}', 'On court':', '.join(names[i] for i in q), 'Enter':', '.join(names[i] for i in sorted(set(q)-prev)), 'Exit':', '.join(names[i] for i in sorted(prev-set(q)))})
                prev=set(q)
            st.dataframe(rows,hide_index=True,width='stretch')
            st.dataframe([{'Player':names[p['id']], 'Actual minutes':p['minutes_played'],'Planned additional':r['minutes'][p['id']], 'Projected total':p['minutes_played']+r['minutes'][p['id']], 'Cap':p['minutes_cap']} for p in players],hide_index=True,width='stretch')
            st.caption('Every returned plan passed an independent business-rule audit. Substitutions balance preference scores, coverage, minutes, rest, and continuity; these are model-based explanations, not causal basketball claims.')
            st.download_button('Download inputs and result',json.dumps(sol,indent=2),'courtside-plan.json','application/json')
            st.subheader('Record actual play and replan')
            actual=st.multiselect('Actual five for the completed two-minute stint (override as needed)',list(names),default=r['lineups'][0],format_func=names.get)
            confirm=st.checkbox('This stint actually happened; update minutes and history')
            if st.button('Commit actual completed stint',disabled=not confirm):
                if len(actual)!=5:
                    st.error('Choose exactly five actual players.')
                else:
                    st.session_state.roster=advance(players,actual,2)
                    st.session_state.pop('solution',None)
                    st.session_state.pop('roster_editor',None)
                    st.rerun()
        else:
            st.error('No rotation recommendation. Resolve conflicting restrictions and optimize again.')
            st.write(r.get('conflicts',r.get('message','Unsuccessful solve')))
            st.caption('Conflict names identify one irreducible inconsistent subset, not necessarily every conflict or the smallest repair. Try reducing locks or shooter minimums, checking minutes, or relaxing rest rules only when appropriate.')
