"""Experiment lifecycle and grouping; never changes optimization mathematics."""
import hashlib,json
from decision import canonical,fingerprint
TITLES={'strategy':'Coaching strategies','continuity':'Continuity','sensitivity':'Sensitivity','matchup':'Matchup comparisons','saved':'Saved plans'}
def signature(kind,inputs,options=None):
    return hashlib.sha256(json.dumps(canonical([kind,fingerprint(inputs['players'],inputs['config'],inputs['context']),options]),sort_keys=True,allow_nan=False).encode()).hexdigest()
def migrate(state):
    state.setdefault('batches',{});state.setdefault('input_revision',0);state.setdefault('comparison_ids',[])
    legacy_names={}
    for key,b in state['records'].items():legacy_names.setdefault(key.rsplit('-',1)[0],set()).add(b['name'])
    for key,b in state['records'].items():
        if b.get('batch_id') in state['batches']:continue
        experiment=b.get('experiment');kind={'robustness':'sensitivity','continuity':'continuity','matchup_fit':'matchup'}.get(experiment,'saved')
        prefix=key.rsplit('-',1)[0]
        if not experiment and {'Current-input baseline','Balanced','Shooting'}<=legacy_names[prefix]:kind='strategy'
        group=b.get('sweep_group') or b.get('sensitivity_group') or b.get('fit_group') or (prefix if kind=='strategy' else key)
        bid='legacy-'+group
        state['batches'].setdefault(bid,dict(id=bid,kind=kind,title=TITLES[kind],signature=None,inputs=b['inputs'],created_at=b.get('created_at'),complete=True))
        b['batch_id']=bid
    # Recognize legacy multi-plan batches by their shared event ID and preset names.
def groups(state):
    return sorted([dict(g,record_ids=[k for k,b in state['records'].items() if b.get('batch_id')==bid]) for bid,g in state['batches'].items() if any(b.get('batch_id')==bid for b in state['records'].values())],key=lambda g:g.get('created_at') or '')
def remove(state,ids):
    selected=state['batches'].get(state.get('selected_batch'),{})
    kind=selected.get('kind')
    keys={k for k,b in state['records'].items() if b.get('batch_id') in ids}
    for key in keys:state['records'].pop(key)
    for bid in ids:state['batches'].pop(bid,None)
    if state.get('active') in keys:state['active']=None
    if state.get('reference') in keys:state['reference']=next((k for k,b in state['records'].items() if b['result']['status']=='OPTIMAL'),None)
    state['comparison_ids']=[k for k in state['comparison_ids'] if k not in keys]
    remaining=groups(state)
    if state.get('selected_batch') in ids:
        preferred=[g for g in remaining if g['kind']==kind] or remaining
        if preferred:
            selected=preferred[-1];state['selected_batch']=selected['id']
            state['reference']=next((k for k in selected['record_ids'] if state['records'][k]['result']['status']=='OPTIMAL'),None)
