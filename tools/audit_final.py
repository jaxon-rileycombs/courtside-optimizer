"""Reproduce the final functional/mathematical audit without network access.

python tools/audit_final.py --output final-audit.json
Runs actual Gurobi models; records immutable input/output evidence, independent
objective/constraint checks and an exhaustive small rotation benchmark.
"""
import argparse,copy,hashlib,itertools,json,sys
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from backend import ATTRS,check_plan,scores,settings,optimize,load_roster,enumerate_lineups,verification_report
from decision import evaluate,fingerprint,comparison
from workstation import initial_inputs,solve,new_state,action,public_state,catalog,ranking

def audit(output):
    base=initial_inputs();rows={};cases=[]
    def case(name,mutate,status='OPTIMAL'):
        i=copy.deepcopy(base);mutate(i);cases.append((name,i,status))
    case('baseline',lambda i:None)
    case('shooting_priority',lambda i:i['config'].update(weights={a:5 if a=='shooting' else .2 for a in ATTRS}))
    case('scouted_defense',lambda i:i['players'][0].update(perimeter=10,interior=10))
    case('player_unavailable',lambda i:i['players'][1].update(available=0))
    case('individual_cap',lambda i:i['players'][1].update(minutes_cap=4))
    case('shorter_play_runs',lambda i:i['config'].update(max_run=2))
    case('longer_rest',lambda i:i['config'].update(min_rest=2,max_run=4))
    case('three_shooters',lambda i:i['config'].update(min_shooters=3),'INFEASIBLE')
    case('three_shooters_longer_runs',lambda i:i['config'].update(min_shooters=3,max_run=8))
    case('handler_qualification',lambda i:i['players'][0].update(handler=0),'INFEASIBLE')
    case('interior_qualification',lambda i:i['players'][1].update(big=0))
    case('high_continuity',lambda i:i['config'].update(continuity=8))
    case('short_horizon',lambda i:i['config'].update(stints=4))
    case('full_regulation',lambda i:i['config'].update(stints=20))
    case('lock_next',lambda i:i['config'].update(locks=['CU34']))
    case('sit_next',lambda i:i['config'].update(next_exclusions=['CU24']))
    case('fouled_out',lambda i:i['players'][0].update(fouls=5),'INFEASIBLE')
    case('four_available',lambda i:[p.update(available=int(n<4)) for n,p in enumerate(i['players'])],'INFEASIBLE')
    case('six_locks',lambda i:i['config'].update(locks=[p['id'] for p in i['players'][:6]]),'INFEASIBLE')
    case('conflicting_lock',lambda i:i['config'].update(locks=['CU24'],next_exclusions=['CU24']),'INFEASIBLE')
    case('insufficient_capacity',lambda i:[p.update(minutes_cap=2) for p in i['players']],'INFEASIBLE')
    for sample in catalog()['matchups']:
        def change(i,sample=sample):
            from matchup import scouting_weights
            i['config']['weights']=sample.get('season_weights') or scouting_weights(sample)
            i['context'].update(opponent_id=sample['id'],opponent=sample['opponent'])
        case('opponent_'+sample['id'],change)
    for name,i,status in cases:
        b=solve(i,name);r=b['result'];assert r['status']==status,(name,r)
        assert b['inputs']==i and b['fingerprint']==fingerprint(i['players'],i['config'],i['context'])
        if status=='OPTIMAL':
            assert check_plan(i['players'],i['config'],r)
            independent=evaluate(r['lineups'],i['players'],i['config'])
            assert abs(independent['objective']-r['objective'])<1e-6
            assert independent['minutes']==r['minutes'] and independent['entrants']==r['entrants']
            assert r['diagnostics']['gap']==0
            exact=enumerate_lineups(i['players'],i['config'])
            assert abs(b['single']['objective']-2*exact[0]['score'])<1e-6
            if b['baseline']['status']=='FEASIBLE':
                assert all(x['passed'] for x in verification_report(i['players'],i['config'],b['baseline']))
                assert r['objective']>=b['baseline']['objective']-1e-6
        else:assert 'lineups' not in r and r['conflicts']
        rows[name]=b;print(name,status,r.get('objective'),flush=True)
    # Actual play must preserve minutes/history and consume one-stint instructions.
    state=new_state();q=rows['baseline']['result']['lineups'][0]
    proposed=copy.deepcopy(base);proposed['config']['locks']=[q[0]]
    action(state,dict(id='actual',revision=0,type='commit',inputs=proposed,lineup=q))
    assert sum(p['minutes_played'] for p in state['inputs']['players'])==10
    assert state['inputs']['config']['stints']==7 and not state['inputs']['config']['locks']
    replanned=solve(state['inputs'],'recorded_play_replan');assert replanned['result']['status']=='OPTIMAL'
    rows['recorded_play_replan']=replanned
    # Manual five proposals produce actual next-stint constraints.
    manual=copy.deepcopy(base);manual['config']['locks']=rows['shooting_priority']['result']['lineups'][0]
    rows['manual_five']=solve(manual,'manual_five');assert set(rows['manual_five']['result']['lineups'][0])==set(manual['config']['locks'])
    ref=rows['baseline'];compares={}
    for name,b in rows.items():
        c=comparison(ref,b);compares[name]=c
        if c.get('comparable'):
            assert abs(c['candidate_value']-evaluate(b['result']['lineups'],base['players'],base['config'])['objective'])<1e-6
    # Failed models and invalid inputs must not become a new valid recommendation.
    state=new_state();action(state,dict(id='good',revision=0,type='solve'))
    successful=state['active'];count=len(state['records'])
    bad=copy.deepcopy(base);bad['config']['weights']=dict.fromkeys(ATTRS,0)
    action(state,dict(id='invalid',revision=1,type='solve',inputs=bad))
    assert state['error'] and len(state['records'])==count and state['active']==successful
    with patch('decision.optimize',return_value=dict(status='UNSUCCESSFUL',message='Audit-injected time limit without certified optimum',diagnostics=dict(solver_status=9))):
        action(state,dict(id='limited',revision=2,type='solve',inputs=base,name='Audit time limit'))
    failed=state['records'][state['active']]
    assert failed['result']['status']=='UNSUCCESSFUL' and not public_state(state)['pairs']
    assert all(r['id']!=state['active'] or r['rank'] is None for r in ranking(state['reference'],state['records']))
    with patch('decision.optimize',side_effect=RuntimeError('Audit-injected license failure')):
        action(state,dict(id='license',revision=3,type='solve',inputs=base,name='Audit license failure'))
    assert 'license failure' in state['error']
    # Independent enumeration of all 6 choose 5 lineups over three stints.
    ps=load_roster()[:6]
    for p in ps:p.update(handler=1,big=1,shooting=8,minutes_cap=6,minutes_played=0,prior_run=0,prior_rest=3)
    cfg=settings(stints=3,max_run=3,min_rest=1,min_shooters=2,continuity=2)
    feasible=[];coeff=scores(ps,cfg)
    for plan in itertools.product(list(itertools.combinations([p['id'] for p in ps],5)),repeat=3):
        mins={p['id']:2*sum(p['id'] in q for q in plan) for p in ps}
        if any(v>6 for v in mins.values()):continue
        raw=sum(2*sum(coeff[i] for i in q) for q in plan)
        entries=sum(len(set(plan[t])-set(plan[t-1])) for t in range(1,3))
        feasible.append(raw-2*entries)
    actual=optimize(ps,cfg);assert actual['status']=='OPTIMAL' and abs(actual['objective']-max(feasible))<1e-6
    output.parent.mkdir(parents=True,exist_ok=True)
    report=dict(checkpoint='48bd13836fffb1db7fad01e956bf77fa7e88d25c',cases=rows,common_reference_comparisons=compares,exhaustive_rotation=dict(sequences=len(feasible),objective=actual['objective'],enumerated_optimum=max(feasible)),failure_injections=['invalid_zero_weights','time_limit_status_9','license_error'],data_hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in ['data/intelligence.json','data/scouting.json']})
    output.write_text(json.dumps(report,indent=2,allow_nan=False)+'\n');print('PASS',len(rows),'real rotation solves plus immediate solves; exhaustive',len(feasible),'sequences')
    return report
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args();audit(a.output)
