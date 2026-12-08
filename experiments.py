"""Reproduce baseline, what-if scenarios, and feasibility checks."""
import copy
import json
from pathlib import Path
from backend import load_roster, settings, PROFILES, ATTRS, enumerate_lineups, optimize

def run():
    results={}
    for name in ['Balanced','Pressure defense','Interior scoring and rebounding','Spacing response to size','Injury to Alex','Higher continuity','Impossible locks']:
        p=copy.deepcopy(load_roster())
        c=settings()
        if name in PROFILES:
            c['weights']=dict(zip(ATTRS,PROFILES[name]))
        if name=='Injury to Alex': p[0]['available']=0
        if name=='Higher continuity': c['continuity']=8
        if name=='Impossible locks': c['locks']=[x['id'] for x in p[:6]]
        exact=enumerate_lineups(p,c)
        one=optimize(p,c,single=True)
        rot=optimize(p,c)
        if exact:
            assert one['status']=='OPTIMAL'
            assert abs(one['raw_score_minutes']/c['duration']-exact[0]['score'])<1e-6
        else:
            assert one['status']=='INFEASIBLE'
        # A fixed current-five policy is a transparent comparator, only if feasible.
        from backend import check_plan, scores
        fixed=[x['id'] for x in p if x['prior_run']]
        s=scores(p,c)
        baseline={'lineups':[fixed]*c['stints'],'minutes':{x['id']:c['duration']*c['stints']*int(x['id'] in fixed) for x in p},'raw_score_minutes':c['duration']*c['stints']*sum(s[i] for i in fixed)}
        try:
            check_plan(p,c,baseline)
            fixed_status='FEASIBLE'
        except AssertionError:
            fixed_status='INFEASIBLE: violates rotation business rules; no improvement percentage claimed'
        # Simple planned two-unit rotation: A,A,B,B,A,A,B,B.
        units=[[x['id'] for x in p[:5]],[x['id'] for x in p[5:]]]
        plan=[units[(t//2)%2] for t in range(c['stints'])]
        policy={'lineups':plan,'minutes':{x['id']:c['duration']*sum(x['id'] in q for q in plan) for x in p},'raw_score_minutes':c['duration']*sum(sum(s[i] for i in q) for q in plan)}
        try:
            check_plan(p,c,policy)
            prev=set(fixed);entrants=0
            for q in plan:
                entrants+=len(set(q)-prev);prev=set(q)
            policy.update(status='FEASIBLE',entrants=entrants,objective=policy['raw_score_minutes']-c['continuity']*entrants)
        except AssertionError:
            policy={'status':'INFEASIBLE','message':'Two-unit rule violates current restrictions; no improvement percentage claimed.'}
        results[name]=dict(inputs=c,players=p,feasible_next_lineups=len(exact),best_next_lineup=exact[:1],single=one,rotation=rot,fixed_current_five=fixed_status,two_unit_policy=policy)
    out=Path(__file__).parent/'results.json'
    out.write_text(json.dumps(results,indent=2)+'\n')
    for name,r in results.items():
        rot=r['rotation']
        print(name,rot['status'],round(rot.get('raw_score_minutes',0),3),rot.get('entrants','—'))
    print('Saved',out)
    return results
if __name__=='__main__':run()
