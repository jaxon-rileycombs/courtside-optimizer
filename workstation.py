"""Authoritative workstation actions. React proposes inputs; Python validates and solves."""
import copy,json,hashlib
from datetime import datetime,timezone
from pathlib import Path
from backend import ATTRS,settings,scores,load_roster,validate,lineup_ok,advance,verification_report,enumerate_lineups
from cu_data import load_cu_roster,facts,evidence,read_json,historical_lineups
from matchup import samples,scouting_weights,weight_evidence,metrics
from decision import run,fingerprint,comparison,evaluate,data_version,MODEL_VERSION
from intelligence import library,defensive_proxies,robustness_cases,stability
from scouting import scouting_catalog
from experiment_history import migrate,groups,remove,signature,TITLES

POLICIES={'Balanced':(1,1,1,1,1,1),'Shooting':(3,2,1,1,1,1),'Ball security':(1,2,3,1,1,1),'Rebounding':(1,1,1,1,1,3)}
def catalog():
    matchups,intelligence=library(samples())
    return dict(rosters={'default':load_cu_roster(),'all':load_cu_roster(True),'fictional':load_roster()},matchups=matchups,intelligence=intelligence,scouting=scouting_catalog(),defensive_proxies=defensive_proxies(facts()),identities=read_json('player_identity.json'),facts=facts(),ratings=evidence(),history=historical_lineups(),provenance=read_json('cu_provenance.json'),game_audit=read_json('cu_game_audit.json'))
def initial_inputs():
    matchups,_=library(samples());sample=next(s for s in matchups if s['id']=='18142')
    return dict(players=load_cu_roster(),config=settings(weights=sample.get('season_weights') or scouting_weights(sample)),context=dict(opponent_id=sample['id'],opponent=sample['opponent'],strategy='Matchup response',roster='CU official statistics',include_limited=False,weight_policy='Matchup response'))
def validate_inputs(inputs):
    validate(inputs['players'],inputs['config'])
    c=inputs['config']
    if c['duration']!=2 or c['stints']*2>40:raise ValueError('Use two-minute stints within a 40-minute planning horizon.')
    if 'game_elapsed' in inputs['context'] and inputs['context']['game_elapsed']+c['stints']*2>40:raise ValueError('Planning window exceeds remaining regulation time.')
    if len(inputs['players'])>14:raise ValueError('This workstation supports up to fourteen candidate players.')
    return inputs

def lineup_assessment(inputs,q):
    p=inputs['players'];c=inputs['config'];ids={x['id'] for x in p};selected=set(q);byid={x['id']:x for x in p};rows=[byid[i] for i in selected if i in ids]
    checks=[dict(check='Five unique players',passed=len(q)==len(selected)==5 and selected<=ids,detail=f'{len(selected)} selected')]
    for label,key,needed in [('Handler','handler',1),('Interior','big',1),('Shooters','shooting',c['min_shooters'])]:
        count=sum((x[key]>=7 if key=='shooting' else x[key]) for x in rows)
        checks.append(dict(check=label,passed=count>=needed,detail=f'{count} / {needed}',slack=count-needed))
    checks.extend([dict(check='Eligibility',passed=all(x['available'] and x['fouls']<5 and x['id'] not in c['exclusions'] for x in rows),detail='Availability, foul-out and horizon exclusions'),dict(check='Remaining minutes',passed=all(x['minutes_cap']-x['minutes_played']>=2 for x in rows),detail='At least two minutes of capacity'),dict(check='Play / rest history',passed=all(x['prior_run']<c['max_run'] and (x['prior_run']>0 or x['prior_rest']>=c['min_rest']) for x in rows),detail='Immediate carried history'),dict(check='Next-stint restrictions',passed=set(c['locks'])<=selected and not(selected&set(c.get('next_exclusions',[]))),detail='Existing locks and next-stint exclusions')])
    coeff=scores(p,c);previous={x['id'] for x in p if x['prior_run']};entries=len(selected-previous) if previous else 0
    return dict(checks=checks,feasible=all(x['passed'] for x in checks),raw=2*sum(coeff.get(i,0) for i in selected),entries=entries,penalized=2*sum(coeff.get(i,0) for i in selected)-c['continuity']*entries)

def conditions(bundle):
    i=bundle['inputs'];c=i['config'];ctx=i['context']
    return json.dumps(dict(players=sorted([{k:p[k] for k in ['id','available','minutes_played','prior_run','prior_rest','fouls']} for p in i['players']],key=lambda p:p['id']),horizon=[c['stints'],c['duration']],excluded=sorted(c['exclusions']),opponent=ctx.get('opponent_id'),data=bundle.get('data_version')),sort_keys=True)

def ranking(reference,records,criterion='score',candidate_ids=None):
    rows=[];ref=records.get(reference)
    if not ref:return rows
    benchmark=ref['baseline'];rc=ref['inputs']['config']
    for key,b in records.items():
        if candidate_ids is not None and key not in candidate_ids:continue
        r=b['result'];row=dict(id=key,name=b['name'],status=r['status'],rank=None,conditional=conditions(b)!=conditions(ref),comparable=False,reason='',changes=[])
        comp=comparison(ref,b);row['comparison']=comp
        if comp['comparable']:
            row.update(common_score=comp['candidate_value'],common_raw=evaluate(r['lineups'],ref['inputs']['players'],rc)['raw_score_minutes'],common_delta=comp['delta'],changes=comp['changes'],reference_feasible=comp['candidate_feasible_under_reference'])
            row['comparable']=comp['candidate_feasible_under_reference'] and not row['conditional']
            row['reason']='Different game conditions: inspect as a conditional decision.' if row['conditional'] else ('Violates reference restrictions; excluded from ranking.' if not row['reference_feasible'] else 'Same game conditions; audited under reference scoring and restrictions.')
        else:row['reason']=comp['reason']
        if r['status']=='OPTIMAL':
            row.update(objective=r['objective'],raw=r['raw_score_minutes'],entries=r['entrants'],penalty=b['inputs']['config']['continuity']*r['entrants'],max_minutes=max(r['minutes'].values()),minutes=r['minutes'],caps_used=sum(r['minutes'][p['id']]+p['minutes_played']==p['minutes_cap'] for p in b['inputs']['players']))
            if row['comparable'] and benchmark['status']=='FEASIBLE':row['benchmark_gain']=row['common_score']-benchmark['objective']
        rows.append(row)
    usable=[x for x in rows if x['comparable']]
    for x in usable:
        x['pareto']=not any(y['common_raw']>=x['common_raw']-1e-7 and y['entries']<=x['entries'] and (y['common_raw']>x['common_raw']+1e-7 or y['entries']<x['entries']) for y in usable)
    key={'score':lambda x:(-x['common_score'],x['entries']),'entries':lambda x:(x['entries'],-x['common_score']),'raw':lambda x:(-x['common_raw'],x['entries']),'workload':lambda x:(x['max_minutes'],-x['common_score']),'benchmark':lambda x:(-x.get('benchmark_gain',-float('inf')),x['entries'])}.get(criterion)
    if not key:raise ValueError('Unknown ranking criterion')
    if criterion=='benchmark' and benchmark['status']!='FEASIBLE':
        for row in usable:row['reason']='No complete feasible reference benchmark; choose a different ranking criterion.'
        return rows
    ordered=sorted(usable,key=key)
    for i,x in enumerate(ordered):x['rank']=i+1
    return ordered+[x for x in rows if not x['comparable']]

def presets(inputs):
    inputs=copy.deepcopy(inputs);cases=[('Current-input baseline',inputs)]
    for name,weights in POLICIES.items():
        q=copy.deepcopy(inputs);q['config']['weights']=dict(zip(ATTRS,weights));q['context'].update(strategy=name,weight_policy=name);cases.append((name,q))
    for name,attribute in [('Perimeter protection','perimeter'),('Interior protection','interior')]:
        q=copy.deepcopy(inputs);q['config']['weights'][attribute]*=1.5;q['context'].update(strategy=name,weight_policy=name);cases.append((name,q))
    q=copy.deepcopy(inputs);q['config']['continuity']=8;cases.append(('High continuity',q))
    target=max(inputs['players'],key=lambda p:scores(inputs['players'],inputs['config'])[p['id']])['id']
    q=copy.deepcopy(inputs);p=next(p for p in q['players'] if p['id']==target);p['minutes_cap']=min(p['minutes_cap'],p['minutes_played']+8);cases.append(('Workload cap · '+p['name'].split()[-1],q))
    q=copy.deepcopy(inputs);p=next(p for p in q['players'] if p['id']==target);p['available']=0;cases.append(('Unavailable · '+p['name'].split()[-1],q))
    return cases

def solve(inputs,name):
    validate_inputs(inputs)
    result=run(inputs['players'],inputs['config'],inputs['context'],name)
    result['next_lineups']=enumerate_lineups(inputs['players'],inputs['config'])[:5]
    return result

def new_state():return dict(inputs=initial_inputs(),records={},active=None,reference=None,revision=0,last_event=None,error=None,undo=[])
def action(state,event,progress=None):
    """Events are idempotent, revision-checked and applied to immutable solve snapshots."""
    if not event or event.get('id')==state.get('last_event'):return state
    if event.get('revision')!=state['revision']:raise ValueError('This action belongs to an older workspace. Review the refreshed inputs and try again.')
    migrate(state)
    kind=event['type'];state['notice']='';state['last_action']=kind;state['last_event']=event['id'];state['error']=None
    batch=None
    def save(b):
        if batch:b['batch_id']=batch['id']
        key=event['id']+'-'+str(len(state['records']));state['records'][key]=b
        if state['reference'] is None and b['result']['status']=='OPTIMAL':state['reference']=key
        return key
    try:
        if kind in ['solve','generate','sweep','robustness','matchup_fit','apply','commit']:
            proposed=copy.deepcopy(event.get('inputs',state['inputs']));validate_inputs(proposed)
            state['undo'].append(dict(inputs=copy.deepcopy(state['inputs']),completed=state.get('completed',False)));state['undo']=state['undo'][-12:];state['inputs']=proposed
        batch_kind={'generate':'strategy','sweep':'continuity','robustness':'sensitivity','matchup_fit':'matchup','solve':'saved','duplicate':'saved'}.get(kind)
        if batch_kind:
            options=event.get('penalties',[0,1.5,3,5,8,10]) if kind=='sweep' else event.get('name','Coach plan') if kind=='solve' else None
            sig=signature(batch_kind,state['inputs'],options)
            existing=next((g for g in groups(state) if kind!='duplicate' and g['signature']==sig and g.get('complete')),None)
            if existing:
                state['selected_batch']=existing['id'];state['notice']='Reused this experiment: coaching inputs are unchanged.'
                good=[k for k in existing['record_ids'] if state['records'][k]['result']['status']=='OPTIMAL']
                if good:state['reference']=good[0]
                if kind in ['solve','matchup_fit'] and good:state['active']=good[-1]
                state['input_revision']+=1;state['revision']+=1
                return state
            batch=dict(id=event['id'],kind=batch_kind,title=TITLES[batch_kind],signature=sig,inputs=copy.deepcopy(state['inputs']),created_at=datetime.now(timezone.utc).isoformat(),complete=False)
            state['batches'][batch['id']]=batch;state['selected_batch']=batch['id'];state['notice']=''
        if kind=='solve':
            key=save(solve(state['inputs'],event.get('name','Coach plan')));state['active']=key
        elif kind=='generate':
            for name,inputs in presets(state['inputs']):
                if progress:progress(name)
                save(solve(inputs,name))
        elif kind=='sweep':
            values=event.get('penalties',[0,1.5,3,5,8,10])
            if not 2<=len(values)<=8 or any(not isinstance(x,(int,float)) or x<0 or x>20 for x in values):raise ValueError('Choose two to eight finite entry penalties between 0 and 20.')
            for value in values:
                q=copy.deepcopy(state['inputs']);q['config']['continuity']=value
                if progress:progress(f'Entry penalty {value}')
                b=solve(q,f'Entry penalty {value:g}');b['experiment']='continuity';b['sweep_penalty']=value;b['sweep_group']=event['id'];save(b)
        elif kind=='robustness':
            for name,inputs in robustness_cases(state['inputs']):
                if progress:progress(name)
                b=solve(inputs,name);b['experiment']='robustness';b['sensitivity_group']=event['id'];save(b)
        elif kind=='matchup_fit':
            sample=next(s for s in catalog()['matchups'] if s['id']==state['inputs']['context']['opponent_id'])
            weights=sample.get('season_weights') or scouting_weights(sample)
            for name,w in [('Balanced fit reference',dict.fromkeys(ATTRS,1.0)),('Matchup fit response',weights)]:
                q=copy.deepcopy(state['inputs']);q['config']['weights']=w
                q['context'].update(strategy='Balanced' if name.startswith('Balanced') else 'Matchup response',weight_policy='Balanced' if name.startswith('Balanced') else 'Matchup response')
                if progress:progress(name)
                b=solve(q,name);b['experiment']='matchup_fit';b['fit_group']=event['id'];key=save(b)
                if name.startswith('Matchup'):state['active']=key;state['inputs']=copy.deepcopy(q)
        elif kind=='open':
            b=state['records'][event['key']];state['inputs']=copy.deepcopy(b['inputs']);state['active']=event['key']
        elif kind=='view_batch':
            group=next(g for g in groups(state) if g['id']==event['batch_id'])
            state['selected_batch']=group['id']
            good=[k for k in group['record_ids'] if state['records'][k]['result']['status']=='OPTIMAL']
            if good:state['reference']=good[0]
        elif kind=='remove_history':
            ids=event.get('batch_ids',[])
            if not set(ids)<=set(state['batches']):raise ValueError('Unknown experiment history')
            state['removed_history']=dict(batches={k:copy.deepcopy(state['batches'][k]) for k in ids},records={k:copy.deepcopy(b) for k,b in state['records'].items() if b.get('batch_id') in ids})
            remove(state,ids)
        elif kind=='restore_history':
            previous=state.pop('removed_history',None)
            if previous:
                state['batches'].update(previous['batches']);state['records'].update(previous['records'])
                restored=max(previous['batches'].values(),key=lambda g:g.get('created_at') or '')
                state['selected_batch']=restored['id']
                state['reference']=next((k for k,b in state['records'].items() if b.get('batch_id')==restored['id'] and b['result']['status']=='OPTIMAL'),None)
        elif kind=='compare_set':
            ids=event.get('keys',[])
            if not set(ids)<=set(state['records']):raise ValueError('Unknown comparison plan')
            state['comparison_ids']=list(dict.fromkeys(ids))
            if state.get('reference') not in ids:
                good=next((k for k in ids if state['records'][k]['result']['status']=='OPTIMAL'),None)
                if good:state['reference']=good
        elif kind=='reference':
            b=state['records'][event['key']]
            if b['result']['status']!='OPTIMAL':raise ValueError('The reference must be a certified optimal plan.')
            state['reference']=event['key']
        elif kind=='duplicate':
            b=copy.deepcopy(state['records'][event['key']]);b['name']=event.get('name',b['name']+' copy')
            for field in ['experiment','sweep_group','sensitivity_group','fit_group','sweep_penalty']:b.pop(field,None)
            batch['inputs']=copy.deepcopy(b['inputs'])
            state['active']=save(b);state['inputs']=copy.deepcopy(b['inputs'])
        elif kind=='rename':state['records'][event['key']]['name']=str(event.get('name','Scenario'))[:80]
        elif kind=='delete':
            deleted=state['records'].get(event['key'],{}).get('batch_id')
            if deleted in state['batches']:state['batches'][deleted]['complete']=False
            state['records'].pop(event['key'],None)
            if state['active']==event['key']:state['active']=None
            if state['reference']==event['key']:state['reference']=next((k for k,b in state['records'].items() if b['result']['status']=='OPTIMAL'),None)
        elif kind=='apply':pass
        elif kind=='undo':
            if state['undo']:
                previous=state['undo'].pop()
                # Accept old in-memory undo entries during a deployment transition.
                state['inputs']=previous.get('inputs',previous)
                state['completed']=previous.get('completed',False)
        elif kind=='reset':state['inputs']=initial_inputs();state['active']=None
        elif kind=='commit':
            q=event['lineup']
            if len(q)!=len(set(q)) or len(q)!=5 or not set(q)<={p['id'] for p in state['inputs']['players']}:raise ValueError('Choose exactly five known actual players.')
            elapsed=state['inputs']['context'].get('game_elapsed',sum(p['minutes_played'] for p in state['inputs']['players'])/5)
            if elapsed+2>40:raise ValueError('Regulation is complete; overtime is unsupported.')
            state['inputs']['context']['game_elapsed']=elapsed+2
            state['inputs']['players']=advance(state['inputs']['players'],q,2)
            # These requests describe the stint that just happened, not its successor.
            state['inputs']['config']['locks']=[]
            state['inputs']['config']['next_exclusions']=[]
            if state['inputs']['config']['stints']>1:state['inputs']['config']['stints']-=1
            else:state['completed']=True
            state['active']=None
        else:raise ValueError('Unknown workstation action')
        if batch:
            batch['complete']=all(b['result']['status']!='UNSUCCESSFUL' for b in state['records'].values() if b.get('batch_id')==batch['id'])
            good=[k for k,b in state['records'].items() if b.get('batch_id')==batch['id'] and b['result']['status']=='OPTIMAL']
            if good:state['reference']=good[0]
        if kind in ['reset','open','apply','solve','matchup_fit']:state['completed']=False
    except Exception as e:state['error']=str(e)
    if kind in ['solve','generate','sweep','robustness','matchup_fit','apply','commit','open','duplicate','reset','undo']:state['input_revision']+=1
    state['revision']+=1
    return state

def public_state(state):
    migrate(state)
    value=copy.deepcopy(state);value.pop('undo',None);value['can_restore_history']=bool(value.pop('removed_history',None));value['can_undo']=bool(state['undo'])
    value['fingerprint']=fingerprint(state['inputs']['players'],state['inputs']['config'],state['inputs']['context'])
    value['model_version']=MODEL_VERSION;value['data_version']=data_version()
    active=state['records'].get(state['active'])
    value['pairs']={k:comparison(active,b) for k,b in state['records'].items()} if active and active['result']['status']=='OPTIMAL' else {}
    value['history']=groups(state)
    value['batch_boards']={g['id']:{key:ranking(state['reference'],state['records'],key,g['record_ids']) for key in ['score','entries','raw','workload','benchmark']} for g in value['history']}
    value['selection_boards']={key:ranking(state['reference'],state['records'],key,state['comparison_ids']) for key in ['score','entries','raw','workload','benchmark']}
    value['boards']={key:ranking(state['reference'],state['records'],key) for key in ['score','entries','raw','workload','benchmark']}
    sensitivity_groups={b['sensitivity_group'] for b in state['records'].values() if b.get('sensitivity_group')}
    value['stability']={g:stability([b for b in state['records'].values() if b.get('sensitivity_group')==g]) for g in sensitivity_groups}
    return value
