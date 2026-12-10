"""Workstation events must create real model restrictions and defensible comparisons."""
import copy,unittest,json
from pathlib import Path
from streamlit.testing.v1 import AppTest
from backend import optimize,settings,check_plan,enumerate_lineups
from decision import fingerprint
from workstation import *
class WorkstationTests(unittest.TestCase):
    def test_next_stint_exclusion_not_full_horizon(self):
        i=initial_inputs();i['config']['next_exclusions']=['CU24'];r=solve(i,'Sit Hargress')
        self.assertEqual(r['result']['status'],'OPTIMAL')
        self.assertNotIn('CU24',r['result']['lineups'][0])
        self.assertGreater(r['result']['minutes']['CU24'],0)
        self.assertTrue(all('CU24' not in a['players'] for a in enumerate_lineups(i['players'],i['config'])))
        bad=copy.deepcopy(r['result']);bad['lineups'][0]=['CU24']+bad['lineups'][0][1:]
        with self.assertRaises(AssertionError):check_plan(i['players'],i['config'],bad)
    def test_revisions_and_event_deduplication(self):
        s=new_state();e=dict(id='one',revision=0,type='solve',inputs=s['inputs'],name='Baseline')
        action(s,e);self.assertEqual(s['revision'],1);self.assertEqual(len(s['records']),1)
        action(s,e);self.assertEqual(len(s['records']),1)
        with self.assertRaises(ValueError):action(s,dict(id='old',revision=0,type='reset'))
    def test_generate_real_candidates_and_conditional_ranking(self):
        s=new_state();action(s,dict(id='base',revision=0,type='solve',name='Reference'))
        action(s,dict(id='generate',revision=1,type='generate',inputs=s['inputs']))
        self.assertEqual(len(s['records']),11)
        rows=ranking(s['reference'],s['records'])
        conditional=next(r for r in rows if r['name'].startswith('Unavailable'))
        self.assertTrue(conditional['conditional']);self.assertIsNone(conditional['rank'])
        scores=[r['common_score'] for r in rows if r['comparable']]
        self.assertEqual(scores,sorted(scores,reverse=True))
        self.assertTrue(all(v<=scores[0]+1e-5 for v in scores))
        for r in rows:
            if r['status']=='OPTIMAL':
                b=s['records'][r['id']];self.assertTrue(check_plan(b['inputs']['players'],b['inputs']['config'],b['result']))
        reference_copy=copy.deepcopy(s['records'][s['reference']]);reference_copy['baseline']['status']='INFEASIBLE'
        isolated=dict(s['records']);isolated[s['reference']]=reference_copy
        self.assertTrue(all(r['rank'] is None for r in ranking(s['reference'],isolated,'benchmark')))
        count=len(s['records']);key=rows[0]['id']
        action(s,dict(id='dupe',revision=s['revision'],type='duplicate',key=key,name='Copy'))
        self.assertEqual(len(s['records']),count+1)
        duplicate=s['active'];action(s,dict(id='rename',revision=s['revision'],type='rename',key=duplicate,name='Edited name'))
        self.assertEqual(s['records'][duplicate]['name'],'Edited name')
        action(s,dict(id='delete',revision=s['revision'],type='delete',key=duplicate))
        self.assertEqual(len(s['records']),count)
    def test_continuity_sweep_is_independently_solved(self):
        s=new_state();action(s,dict(id='sweep',revision=0,type='sweep',inputs=s['inputs'],penalties=[0,1.5,3,8]))
        rows=list(s['records'].values());self.assertEqual(len(rows),4)
        self.assertEqual([b['sweep_penalty'] for b in rows],[0,1.5,3,8])
        self.assertTrue(all(b['result']['status']=='OPTIMAL' for b in rows))
        entries=[b['result']['entrants'] for b in rows]
        self.assertTrue(all(a>=b for a,b in zip(entries,entries[1:])))
        for b in rows:self.assertAlmostEqual(b['result']['objective'],b['result']['raw_score_minutes']-b['sweep_penalty']*b['result']['entrants'])
    def test_manual_assessment_and_infeasible_proposal(self):
        i=initial_inputs();b=solve(i,'Base');q=b['result']['lineups'][0]
        self.assertTrue(lineup_assessment(i,q)['feasible'])
        self.assertFalse(lineup_assessment(i,q[:4])['feasible'])
        bad=copy.deepcopy(i);bad['config']['locks']=[p['id'] for p in i['players'][:6]]
        s=new_state();action(s,dict(id='bad',revision=0,type='solve',inputs=bad))
        self.assertEqual(s['records'][s['active']]['result']['status'],'INFEASIBLE')
        self.assertFalse(s['error'])
        action(s,dict(id='undo',revision=1,type='undo'));self.assertEqual(s['inputs'],i)
    def test_actual_history_completion_and_missing_weights(self):
        s=new_state();b=solve(s['inputs'],'base');q=b['result']['lineups'][0];old=copy.deepcopy(s['inputs'])
        action(s,dict(id='actual',revision=0,type='commit',inputs=old,lineup=q))
        self.assertEqual(sum(p['minutes_played'] for p in s['inputs']['players']),10)
        self.assertEqual(s['inputs']['config']['stints'],7)
        bad=copy.deepcopy(s['inputs']);bad['config']['weights']=dict.fromkeys(ATTRS,0)
        count=len(s['records']);action(s,dict(id='invalid',revision=1,type='solve',inputs=bad))
        self.assertTrue(s['error']);self.assertEqual(len(s['records']),count)
    def test_completed_play_consumes_only_next_stint_restrictions(self):
        s=new_state();q=solve(s['inputs'],'base')['result']['lineups'][0]
        i=copy.deepcopy(s['inputs']);i['config']['locks']=[q[0]]
        off=next(p['id'] for p in i['players'] if p['id'] not in q)
        i['config']['next_exclusions']=[off];i['config']['exclusions']=[off]
        action(s,dict(id='actual',revision=0,type='commit',inputs=i,lineup=q))
        self.assertEqual(s['inputs']['config']['locks'],[])
        self.assertEqual(s['inputs']['config']['next_exclusions'],[])
        self.assertEqual(s['inputs']['config']['exclusions'],[off])
        self.assertEqual(sum(p['minutes_played'] for p in s['inputs']['players']),10)
        action(s,dict(id='undo',revision=1,type='undo'))
        self.assertEqual(s['inputs'],initial_inputs())
        self.assertFalse(s.get('completed'))

    def test_undo_final_completed_stint_restores_replanning(self):
        s=new_state();i=copy.deepcopy(s['inputs']);i['config']['stints']=1
        q=solve(i,'short')['result']['lineups'][0]
        action(s,dict(id='short',revision=0,type='apply',inputs=i))
        action(s,dict(id='actual',revision=1,type='commit',lineup=q))
        self.assertTrue(s['completed'])
        action(s,dict(id='undo',revision=2,type='undo'))
        self.assertFalse(s['completed'])
        self.assertEqual(s['inputs'],i)
        action(s,dict(id='replan',revision=3,type='solve'))
        self.assertEqual(s['records'][s['active']]['result']['status'],'OPTIMAL')

    def test_json_numeric_roundtrip_preserves_solve_identity(self):
        s=new_state();action(s,dict(id='base',revision=0,type='solve',name='Reference'))
        before=s['records'][s['active']]['fingerprint']
        wire=copy.deepcopy(s['inputs'])
        wire['config']['weights']={k:int(v) if float(v).is_integer() else v for k,v in wire['config']['weights'].items()}
        wire['config']['continuity']=float(wire['config']['continuity'])
        self.assertEqual(before,fingerprint(wire['players'],wire['config'],wire['context']))
        action(s,dict(id='apply',revision=1,type='apply',inputs=wire))
        self.assertEqual(public_state(s)['fingerprint'],before)
    def test_custom_component_app_boots(self):
        a=AppTest.from_file(str(Path(__file__).with_name('app.py'))).run(timeout=30)
        self.assertFalse(a.exception)
        s=a.session_state['workstation'];self.assertEqual(s['records'][s['active']]['result']['status'],'OPTIMAL')
        self.assertEqual(len(s['inputs']['players']),14);self.assertTrue(s['inputs']['context']['include_limited'])
        self.assertEqual(s['inputs']['config']['stints'],20);self.assertEqual(s['inputs']['context']['game_elapsed'],0)
        self.assertEqual(sum(s['records'][s['active']]['result']['minutes'].values()),200)
        exposed=public_state(s);self.assertNotIn('undo',exposed);self.assertEqual(len(exposed['boards']['score']),1)
if __name__=='__main__':unittest.main()
