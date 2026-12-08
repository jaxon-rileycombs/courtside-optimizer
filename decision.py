"""Scenario identities, solve orchestration, comparison and deterministic insights."""
import copy,hashlib,json,time
from datetime import datetime,timezone
from pathlib import Path
from backend import optimize,scores,verification_report
from cu_experiments import balanced_minutes_policy
MODEL_VERSION='3.0'
def data_version():
    root=Path(__file__).parent/'data'
    names=['cu_player_stats.csv','cu_provenance.json','cu_verified_stints.json','matchups.json','players.csv']
    if (root/'intelligence.json').exists():names.append('intelligence.json')
    return hashlib.sha256(b''.join((root/p).read_bytes() for p in names)).hexdigest()[:16]
def canonical(value):
    # JSON transports numbers without preserving Python's int/float distinction.
    if isinstance(value,dict):return {k:canonical(v) for k,v in value.items()}
    if isinstance(value,(list,tuple)):return [canonical(v) for v in value]
    if isinstance(value,float) and value.is_integer():return int(value)
    return value

def fingerprint(players,config,context):
    payload=dict(players=players,config=config,context=context,model_version=MODEL_VERSION,data_version=data_version())
    return hashlib.sha256(json.dumps(canonical(payload),sort_keys=True,allow_nan=False).encode()).hexdigest()
def run(players,config,context,name='Current plan'):
    started=time.perf_counter()
    inputs=copy.deepcopy(dict(players=players,config=config,context=context))
    result=optimize(players,config)
    one=optimize(players,config,single=True)
    baseline=balanced_minutes_policy(players,config)
    return dict(name=name,fingerprint=fingerprint(players,config,context),inputs=inputs,result=result,single=one,baseline=baseline,created_at=datetime.now(timezone.utc).isoformat(),elapsed_seconds=time.perf_counter()-started,model_version=MODEL_VERSION,data_version=data_version())
def evaluate(lineups,players,config):
    s=scores(players,config);raw=sum(config['duration']*sum(s[i] for i in q) for q in lineups)
    prev={p['id'] for p in players if p['prior_run']};entries=0
    for t,q in enumerate(lineups):
        if t or prev:entries+=len(set(q)-prev)
        prev=set(q)
    return dict(raw_score_minutes=raw,entrants=entries,objective=raw-config['continuity']*entries,minutes={p['id']:config['duration']*sum(p['id'] in q for q in lineups) for p in players},lineups=lineups)
def comparison(reference,candidate):
    if reference['result']['status']!='OPTIMAL' or candidate['result']['status']!='OPTIMAL':return dict(comparable=False,reason='Both scenarios must have certified optimal plans.')
    rp=reference['inputs']['players'];rc=reference['inputs']['config'];cp=candidate['inputs']['players'];cc=candidate['inputs']['config']
    if {p['id'] for p in rp}!={p['id'] for p in cp} or rc['stints']!=cc['stints'] or rc['duration']!=cc['duration']:
        return dict(comparable=False,reason='Use identical player pools and planning horizons for a common-reference comparison.')
    a=evaluate(reference['result']['lineups'],rp,rc);b=evaluate(candidate['result']['lineups'],rp,rc)
    valid=all(x['passed'] for x in verification_report(rp,rc,b))
    changes=[]
    for k in sorted(rc):
        if rc[k]!=cc[k]:changes.append(f'{k}: {rc[k]} → {cc[k]}')
    for p,q in zip(sorted(rp,key=lambda p:p['id']),sorted(cp,key=lambda p:p['id'])):
        for k in p:
            if p[k]!=q[k]:changes.append(f'{p["name"]} / {k}: {p[k]} → {q[k]}')
    if reference['inputs']['context']!=candidate['inputs']['context']:changes.append('Matchup or strategy context changed')
    return dict(comparable=True,reference_value=a['objective'],candidate_value=b['objective'],delta=b['objective']-a['objective'],candidate_feasible_under_reference=valid,changes=changes,minutes_delta={i:b['minutes'][i]-a['minutes'][i] for i in a['minutes']})
def insights(bundle):
    r=bundle['result'];p=bundle['inputs']['players'];c=bundle['inputs']['config']
    if r['status']!='OPTIMAL':return ['No valid recommendation. Review the conflicting restrictions before changing them.']
    names={x['id']:x['name'] for x in p};lines=[]
    b=bundle['baseline']
    if b['status']=='FEASIBLE':
        lines.append(f"The optimized plan scores {r['objective']-b['objective']:.2f} more preference score-minutes than the audited minutes-balancing rule under the same inputs.")
        i=max(r['minutes'],key=lambda i:abs(r['minutes'][i]-b['minutes'][i]));delta=r['minutes'][i]-b['minutes'][i]
        if delta:lines.append(f"{names[i]} receives {abs(delta)} {'more' if delta>0 else 'fewer'} minutes than that rule. This follows from the weighted ratings and joint constraints, not an estimated scoring effect.")
    else:lines.append('The simple baseline could not complete a feasible horizon. No percentage improvement is claimed.')
    caps=[x['name'] for x in p if r['minutes'][x['id']]>0 and r['minutes'][x['id']]+x['minutes_played']==x['minutes_cap']]
    if caps:lines.append('Minute caps are fully used for '+', '.join(caps)+'. Binding does not establish a positive marginal value in this mixed-integer model.')
    lines.append(f"The plan allocates {sum(r['minutes'].values())} player-minutes across {c['stints']*c['duration']} game minutes with {r['entrants']} entering players.")
    return lines
