"""Regression, independent audit, real scenario and matchup tests."""
import copy,json,math,unittest
from pathlib import Path
from unittest.mock import patch
from backend import *
from cu_data import load_cu_roster
from decision import run,comparison,fingerprint,data_version
from matchup import samples,scouting_weights,metrics

class DecisionTests(unittest.TestCase):
    def test_preserved_cu_objectives(self):
        old=json.loads((Path(__file__).parent/'tests/fixtures/pre_overhaul_cu.json').read_text())
        for name in ['Balanced','Pressure defense','Interior scoring and rebounding','Higher continuity']:
            b=old[name];r=optimize(b['players'],b['config'])
            self.assertEqual(r['status'],b['rotation']['status'])
            self.assertAlmostEqual(r['objective'],b['rotation']['objective'],places=6)
            self.assertTrue(all(q['passed'] for q in r['verification']))
    def test_tampering_cannot_pass_audit(self):
        p=load_cu_roster();c=settings();r=optimize(p,c)
        for field in ['objective','raw_score_minutes','entrants']:
            altered=copy.deepcopy(r);altered[field]+=1
            with self.assertRaises(AssertionError):check_plan(p,c,altered)
        r['lineups'][0][0]='UNKNOWN'
        with self.assertRaises(AssertionError):check_plan(p,c,r)
    def test_full_game_and_larger_pool(self):
        p=load_cu_roster(True);c=settings(stints=20)
        r=optimize(p,c)
        self.assertEqual(r['status'],'OPTIMAL')
        self.assertEqual(sum(r['minutes'].values()),200)
        self.assertEqual(len(r['lineups']),20)
        self.assertLessEqual(r['diagnostics']['constraints'],2000)
        # Strong rest restrictions genuinely conflict with the default coverage policy.
        conflict=optimize(p,dict(c,min_rest=3))
        self.assertEqual(conflict['status'],'INFEASIBLE')
        self.assertLessEqual(conflict['diagnostics']['constraints'],2000)
    def test_snapshot_identity_and_immutability(self):
        p=load_cu_roster();c=settings();ctx={'opponent':'CSU'}
        b=run(p,c,ctx);old=b['fingerprint']
        p[0]['minutes_cap']-=2
        self.assertNotEqual(fingerprint(p,c,ctx),old)
        self.assertNotEqual(p,b['inputs']['players'])
        self.assertEqual(b['data_version'],data_version())
        for key in ['weights','continuity','exclusions']:
            new=copy.deepcopy(c)
            if key=='weights':new[key]['shooting']+=1
            elif key=='continuity':new[key]+=1
            else:new[key]=[p[0]['id']]
            self.assertNotEqual(fingerprint(b['inputs']['players'],new,ctx),old)
        self.assertNotEqual(fingerprint(b['inputs']['players'],c,{'opponent':'Utah'}),old)
        with patch('decision.data_version',return_value='changed'):
            self.assertNotEqual(fingerprint(b['inputs']['players'],c,ctx),old)
    def test_common_reference_and_real_workload_change(self):
        p=load_cu_roster();c=settings();ctx={'opponent':'test'};a=run(p,c,ctx)
        b=run(p,dict(c,continuity=8),ctx)
        q=comparison(a,b)
        self.assertTrue(q['comparable']);self.assertTrue(q['candidate_feasible_under_reference'])
        self.assertLessEqual(q['delta'],1e-5)
        self.assertNotAlmostEqual(b['result']['objective'],q['candidate_value'])
        target=max(a['result']['minutes'],key=a['result']['minutes'].get)
        capped=copy.deepcopy(p);next(v for v in capped if v['id']==target)['minutes_cap']=8
        d=run(capped,c,ctx);v=comparison(a,d)
        self.assertEqual(d['result']['status'],'OPTIMAL');self.assertLess(d['result']['minutes'][target],a['result']['minutes'][target])
        self.assertAlmostEqual(sum(v['minutes_delta'].values()),0)
        self.assertTrue(v['candidate_feasible_under_reference'])
        self.assertFalse(comparison(a,run(p,settings(stints=2),ctx))['comparable'])
    def test_matchup_facts_and_weights_are_bounded_and_variable(self):
        rows=samples();self.assertEqual(len(rows),9)
        self.assertEqual(sum(s['cu']['points'] for s in rows),676)
        for s in rows:
            for team in ['cu','opponent_stats']:
                p=s[team];self.assertEqual(p['points'],2*p['fgm']+p['three_pm']+p['ftm'])
            w=scouting_weights(s)
            self.assertTrue(all(.75<=x<=1.5 for x in w.values()))
            self.assertEqual(w['shooting'],1)
        self.assertGreater(len({tuple(scouting_weights(s).values()) for s in rows}),1)
        self.assertTrue(all(0<=v<=100 for k,v in metrics(rows[0]['cu'],rows[0]['opponent_stats']).items() if k!='steals_per40'))
    def test_invalid_input_contracts(self):
        c=settings();p=load_cu_roster()
        for field,value in [('shooting',math.nan),('minutes_played',-1),('available',2)]:
            q=copy.deepcopy(p);q[0][field]=value
            with self.assertRaises(ValueError):optimize(q,c)
        with self.assertRaises(ValueError):optimize(p+[copy.deepcopy(p[0])],c)
        with self.assertRaises(ValueError):optimize(p,settings(locks=['UNKNOWN']))
        with self.assertRaises(FileNotFoundError):load_roster(Path(__file__).parent/'tests/fixtures/missing.csv')

if __name__=='__main__':unittest.main()
