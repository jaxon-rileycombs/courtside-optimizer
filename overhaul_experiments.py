"""Recompute the published overhaul findings; JSON contains complete reproducible inputs."""
import copy,json
from pathlib import Path
from backend import settings,scores,enumerate_lineups
from cu_data import load_cu_roster
from decision import run,comparison
from matchup import samples,scouting_weights

def reproduce():
    ps=load_cu_roster();sample=samples()[-1]
    context=dict(opponent=sample['opponent'],opponent_id=sample['id'],strategy='Matchup response',roster='CU official statistics',include_limited=False,weight_policy='Matchup response')
    c=settings(weights=scouting_weights(sample));records={}
    records['Baseline']=run(ps,c,context,'Baseline')
    capped=copy.deepcopy(ps);key=max(ps,key=lambda p:scores(ps,c)[p['id']])['id']
    next(p for p in capped if p['id']==key)['minutes_cap']=8
    records['Workload cap']=run(capped,c,context,'Key player capped at 8 additional minutes')
    records['Continuity 8']=run(ps,dict(c,continuity=8),context,'Continuity penalty 8')
    other=samples()[0];otherctx=dict(context,opponent=other['opponent'],opponent_id=other['id'])
    records['Opponent change']=run(ps,dict(c,weights=scouting_weights(other)),otherctx,'Other opponent sample')
    records['Regulation 40']=run(ps,dict(c,stints=20),context,'Full regulation')
    records['Infeasible six locks']=run(ps,dict(c,locks=[p['id'] for p in ps[:6]]),context,'Six locks')
    comparisons={n:comparison(records['Baseline'],b) for n,b in records.items() if n!='Baseline'}
    exact=enumerate_lineups(ps,c)
    assert abs(records['Baseline']['single']['raw_score_minutes']-2*exact[0]['score'])<1e-5
    payload=dict(description='Actual newly solved inputs/results; runtime is environment-specific. Equal-score ties may change allocations.',scenarios=records,comparisons=comparisons)
    (Path(__file__).parent/'overhaul_results.json').write_text(json.dumps(payload,indent=2)+'\n')
    for name,b in records.items():
        r=b['result'];print(name,r['status'],round(r.get('raw_score_minutes',0),6),r.get('entrants'),round(r.get('objective',0),6),'benchmark',round(b['baseline'].get('objective',0),6),'wall',round(b['elapsed_seconds'],3))
    for name,v in comparisons.items():print(name,'common delta',round(v.get('delta',0),6),'reference feasible',v.get('candidate_feasible_under_reference'))
    return payload
if __name__=='__main__':reproduce()
