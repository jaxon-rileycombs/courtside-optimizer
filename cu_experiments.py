"""Reproduce useful CU scenarios, including a simple minutes-balancing heuristic."""
import copy,json
from pathlib import Path
from backend import settings,PROFILES,ATTRS,enumerate_lineups,optimize,advance,scores,check_plan
from cu_data import load_cu_roster,history_for,read_json

def balanced_minutes_policy(players,c):
    state=copy.deepcopy(players);plan=[];s=scores(players,c)
    for t in range(c['stints']):
        local=dict(c,locks=c['locks'] if t==0 else [],next_exclusions=c.get('next_exclusions',[]) if t==0 else [])
        choices=enumerate_lineups(state,local)
        if not choices:return dict(status='INFEASIBLE',completed_stints=len(plan),message='Heuristic ran out of feasible next lineups; no full-plan improvement claimed.')
        minutes={p['id']:p['minutes_played'] for p in state}
        q=min(choices,key=lambda q:(sum(minutes[i] for i in q['players']),-q['score'],q['players']))['players']
        plan.append(q);state=advance(state,q,c['duration'])
    raw=sum(c['duration']*sum(s[i] for i in q) for q in plan)
    prev={p['id'] for p in players if p['prior_run']};entries=0
    for t,q in enumerate(plan):
        if t or prev:entries+=len(set(q)-prev)
        prev=set(q)
    result=dict(status='FEASIBLE',lineups=plan,minutes={p['id']:c['duration']*sum(p['id'] in q for q in plan) for p in players},raw_score_minutes=raw,entrants=entries,objective=raw-c['continuity']*entries)
    check_plan(players,c,result)
    return result

def run():
    results={}
    for name in ['Balanced','Pressure defense','Interior scoring and rebounding','Higher continuity','Hargress excluded','Hargress excluded with reviewed coverage','Lower rating-prior strength','Higher rating-prior strength']:
        from cu_data import evidence
        ps=load_cu_roster();c=settings()
        if name in PROFILES:c['weights']=dict(zip(ATTRS,PROFILES[name]))
        if name=='Higher continuity':c['continuity']=8
        if name.startswith('Hargress excluded'):c['exclusions']=['CU24']
        if name=='Hargress excluded with reviewed coverage':
            c['min_shooters']=1
            next(p for p in ps if p['id']=='CU05')['handler']=1
        if 'rating-prior' in name:
            prior=50 if name.startswith('Lower') else 200
            ratings={r['id']:r for r in evidence(prior_minutes=prior,prior_attempts=20)}
            for p in ps:
                for a in ATTRS:p[a]=ratings[p['id']][a]
        alternatives=enumerate_lineups(ps,c);single=optimize(ps,c,single=True);rotation=optimize(ps,c)
        if alternatives:assert abs(2*alternatives[0]['score']-single['raw_score_minutes'])<1e-6
        results[name]=dict(players=ps,config=c,single=single,rotation=rotation,baseline=balanced_minutes_policy(ps,c),next_lineup_history=history_for(single['lineups'][0]) if single['status']=='OPTIMAL' else None)
        print(name,rotation['status'],round(rotation.get('objective',0),3),rotation.get('entrants'),results[name]['baseline']['status'])
    results['provenance']=read_json('cu_provenance.json')
    (Path(__file__).parent/'cu_results.json').write_text(json.dumps(results,indent=2)+'\n')
    return results
if __name__=='__main__':run()
