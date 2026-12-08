"""Reproduce the V2 strategy board, continuity frontier and a constrained manual five."""
import copy,json
from pathlib import Path
from workstation import new_state,action,public_state

def reproduce():
    s=new_state()
    action(s,dict(id='baseline',revision=0,type='solve',name='Unrestricted matchup baseline'))
    baseline=s['records'][s['active']]
    action(s,dict(id='strategies',revision=s['revision'],type='generate',inputs=s['inputs']))
    action(s,dict(id='frontier',revision=s['revision'],type='sweep',inputs=s['inputs'],penalties=[0,1.5,3,5,8,10]))
    proposal=copy.deepcopy(baseline['inputs']);five=list(baseline['result']['lineups'][0]);five[five.index('CU12')]='CU34';proposal['config']['locks']=five
    action(s,dict(id='manual',revision=s['revision'],type='solve',inputs=proposal,name='Coach five · Feddersen for Neely'))
    out=public_state(s);(Path(__file__).parent/'v2_results.json').write_text(json.dumps(out,indent=2)+'\n')
    for key,b in s['records'].items():
        r=b['result'];print(b['name'],r['status'],round(r.get('raw_score_minutes',0),6),r.get('entrants'),round(r.get('objective',0),6))
    print('COMMON-REFERENCE RANKING')
    for r in out['boards']['score']:print(r['rank'],r['name'],r['status'],round(r.get('common_score',0),6),'conditional',r['conditional'],'pareto',r.get('pareto'))
    return out
if __name__=='__main__':reproduce()
