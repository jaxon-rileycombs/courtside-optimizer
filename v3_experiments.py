"""Reproduce season-response, fallback, optional proxy and sensitivity decisions."""
import copy,json
from pathlib import Path
from backend import check_plan,ATTRS
from decision import comparison
from matchup import samples,scouting_weights
from workstation import catalog,initial_inputs,solve,new_state,action,ranking
from intelligence import stability
ROOT=Path(__file__).parent

def build():
    cat=catalog();base=initial_inputs();records={};fits={}
    def save(key,q,name):
        b=solve(q,name)
        if b['result']['status']!='OPTIMAL':raise ValueError(name+' did not solve optimally')
        check_plan(q['players'],q['config'],b['result']);records[key]=b;return b
    old=copy.deepcopy(base);old['config']['weights']=scouting_weights(samples()[-1]);v2=save('v2-recovery',old,'V2 single-game CSU policy')
    current=save('v3-csu',base,'V3 season CSU policy')
    fits['v2_vs_v3_csu']=comparison(v2,current)
    for sample in cat['matchups']:
        q=copy.deepcopy(base);q['context'].update(opponent_id=sample['id'],opponent=sample['opponent'])
        q['config']['weights']=sample.get('season_weights') or scouting_weights(sample)
        response=save('response-'+sample['id'],q,sample['opponent']+' matchup response')
        balanced=copy.deepcopy(q);balanced['config']['weights']=dict.fromkeys(ATTRS,1.0)
        reference=save('balanced-'+sample['id'],balanced,sample['opponent']+' balanced reference')
        fits[sample['id']]=comparison(reference,response)
    proxy=copy.deepcopy(base)
    for p in proxy['players']:
        r=cat['defensive_proxies'][p['id']];p.update(perimeter=r['perimeter'],interior=r['interior'])
    proxied=save('optional-event-proxies',proxy,'Optional event proxies · CSU')
    fits['neutral_vs_optional_proxies']=comparison(current,proxied)
    s=new_state();action(s,dict(id='v3-sensitivity',revision=0,type='robustness',inputs=base))
    records.update(s['records']);sensitivity=stability(list(s['records'].values()))
    result=dict(description='Actual solves. Common-reference deltas are preference units, not outcome effects. Profiles as of 2026-12-07; no historical predictive replay.',catalog_summary=[dict(id=p['id'],name=p['name'],games=p['team']['games'],players=len(p['players']),through=p['through']) for p in cat['intelligence']['profiles']],fit_comparisons=fits,sensitivity=sensitivity,records=records)
    (ROOT/'v3_results.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
    for k,b in records.items():print(k,round(b['result']['objective'],6),b['result']['entrants'],b['result']['minutes'])
    print('FIT COMPARISONS',json.dumps({k:dict(delta=v['delta'],minutes_delta=v['minutes_delta']) for k,v in fits.items()}));print('SENSITIVITY',json.dumps(sensitivity))
    return result
if __name__=='__main__':build()
