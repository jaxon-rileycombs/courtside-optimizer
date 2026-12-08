"""Acceptance gates and V3 decision tests; network-free, using the frozen snapshot."""
import copy,hashlib,json,tempfile,unittest,io
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
from backend import ATTRS,check_plan
from cu_data import facts,load_cu_roster
from intelligence import snapshot,enrich,library,policy,measures,defensive_proxies,robustness_cases,stability
from matchup import samples
from workstation import initial_inputs,new_state,action,catalog,ranking
from tools.refresh_intelligence import validate_counts,reconcile_players,verify_espn,verify_schedule,schedule,Cache,integer,pair,build

class IntelligenceTests(unittest.TestCase):
    def test_frozen_snapshot_and_cu_recovery_agree(self):
        d=snapshot();self.assertEqual(len(d['profiles']),12)
        cu=next(p for p in d['profiles'] if p['id']=='cu')
        self.assertEqual(cu['team']['points'],676)
        for profile in d['profiles']:
            validate_counts(profile['team']);validate_counts(profile['opponents'])
            reconcile_players(profile['players'],profile['team'],len(profile['players'])*len(profile['games']))
            self.assertEqual(sum(g['points'] for g in profile['games']),profile['team']['points'])
            self.assertEqual(sum(g['against'] for g in profile['games']),profile['opponents']['points'])
            self.assertTrue(all('2026-07-01'<=g['date']<=d['as_of'] for g in profile['games']))
            self.assertEqual(len({g['espn_game_id'] for g in profile['games']}),len(profile['games']))
        self.assertEqual(d['rejected'][0]['id'],'providence')
        self.assertIn('fga',d['rejected'][0]['reason'])
        self.assertTrue(all(len(s['sha256'])==64 and s['status']==200 for s in d['sources']))
    def test_gate_rejects_corruption_and_missing_counts(self):
        t=copy.deepcopy(snapshot()['profiles'][0]['team'])
        for key,value in [('points',t['points']+1),('fgm',t['fga']+1),('reb',t['reb']+1),('blocks',float('nan')),('turnovers',-1)]:
            q=dict(t);q[key]=value
            with self.assertRaises(ValueError):validate_counts(q)
        q=dict(t);del q['blocks']
        with self.assertRaises(KeyError):validate_counts(q)
        for bad in ['4/5','--','unknown']:
            with self.assertRaises(ValueError):pair(bad)
        with self.assertRaises(ValueError):integer(1.2)
    def test_future_or_conflicting_games_and_wrong_season_rejected(self):
        data=dict(season={'year':2027},team={'id':'38'},events=[dict(id='one',date='2026-12-09T02:00Z',competitions=[dict(status={'type':{'completed':True}},competitors=[{'id':'38','score':{'value':10}},{'id':'36','score':{'value':8},'team':{'displayName':'CSU'}}])])])
        with self.assertRaisesRegex(ValueError,'beyond cutoff'):schedule(data,'38','2026-12-07')
        data['season']['year']=2026
        with self.assertRaisesRegex(ValueError,'season/team'):schedule(data,'38','2026-12-07')
        p=copy.deepcopy(snapshot()['profiles'][0]);bad=[dict(g,id=g['espn_game_id']) for g in p['games']];bad[0]['points']+=1
        with self.assertRaises(ValueError):verify_schedule(p,bad)
        fake=dict(season={'year':2027},team={'id':'38'},results={'stats':{'categories':[{'stats':[{'name':'gamesPlayed','value':1}]}]}})
        with self.assertRaises(ValueError):verify_espn(p,fake,{'espn_id':'38'})
    def test_cache_replay_checks_raw_hash_and_never_fills_missing_data(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp);url='https://example.invalid/fixture';raw=b'{}';digest=hashlib.sha256(raw).hexdigest()
            (path/(digest+'.raw')).write_bytes(raw)
            (path/(hashlib.sha256(url.encode()).hexdigest()+'.json')).write_text(json.dumps(dict(url=url,sha256=digest)))
            cache=Cache(path,offline=True);self.assertEqual(cache.json(url),{})
            (path/(digest+'.raw')).write_bytes(b'{"tampered":1}')
            with self.assertRaisesRegex(ValueError,'integrity'):cache.get(url)
            with self.assertRaisesRegex(ValueError,'No offline cache'):cache.get(url+'/missing')
    def test_policy_uses_documented_reference_and_shrinkage(self):
        d=enrich(snapshot());p=next(x for x in d['profiles'] if x['id']=='csu');w,rows=policy(p,d['profiles'])
        for e in rows:
            expected=max(.75,min(1.5,1+p['team']['games']/(p['team']['games']+5)*(e['observed']/e['reference']-1)))
            self.assertAlmostEqual(w[e['attribute']],expected)
            self.assertEqual(e['reference_n'],10)
        self.assertEqual(w['shooting'],1);self.assertEqual(w['creation'],1)
        m=measures(p['team'],p['opponents']);self.assertAlmostEqual(m['off_efficiency'],100*p['team']['points']/m['estimated_possessions'])
        self.assertAlmostEqual(m['pace'],m['estimated_possessions']*200/p['team']['minutes'])
        q=dict(p['team']);q['three_pa']=0;q['three_pm']=0
        self.assertIsNone(measures(q,p['opponents'])['three_pct'])
    def test_failed_refresh_preserves_last_accepted_file(self):
        class Unavailable:
            sources={}
            def json(self,url):raise OSError('Network unavailable')
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'accepted.json';path.write_text('LAST VERIFIED SNAPSHOT')
            with redirect_stdout(io.StringIO()):
                with self.assertRaisesRegex(ValueError,'preserved'):build(Unavailable(),'2026-12-07',path)
            self.assertEqual(path.read_text(),'LAST VERIFIED SNAPSHOT')
    def test_fallback_and_upcoming_coverage(self):
        rows,d=library(samples());self.assertEqual(len(rows),12)
        self.assertEqual(sum(bool(s.get('profile')) for s in rows),11)
        self.assertEqual(sum(bool(s.get('upcoming')) for s in rows),3)
        self.assertNotIn('profile',next(s for s in rows if s['opponent']=='Providence'))
        with patch('intelligence.snapshot',return_value=None):
            old,meta=library(samples());self.assertIsNone(meta);self.assertEqual(old,samples())
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'absent.json';self.assertIsNone(snapshot(path))
            corrupted=copy.deepcopy(d);corrupted['profiles'][0]['team']['points']+=1;path.write_text(json.dumps(corrupted))
            self.assertIsNone(snapshot(path))
    def test_proxies_are_optional_and_shrunk(self):
        ps=facts();proxies=defensive_proxies(ps);self.assertTrue(all(p['perimeter']==5 and p['interior']==5 for p in load_cu_roster()))
        pooled=40*sum(p['steals'] for p in ps)/sum(p['minutes'] for p in ps)
        for p in ps:
            r=proxies[p['id']];self.assertAlmostEqual(r['rates']['steals'],40*(p['steals']+100*pooled/40)/(p['minutes']+100))
            self.assertTrue(1<=r['perimeter']<=10 and 1<=r['interior']<=10)
    def test_real_fit_and_sensitivity_preserve_comparison_rules(self):
        s=new_state();original=copy.deepcopy(s['inputs']);action(s,dict(id='fit',revision=0,type='matchup_fit',inputs=original))
        fit=list(s['records'].values());self.assertEqual(len(fit),2)
        self.assertTrue(all(b['result']['status']=='OPTIMAL' and check_plan(b['inputs']['players'],b['inputs']['config'],b['result']) for b in fit))
        action(s,dict(id='sens',revision=1,type='robustness',inputs=s['inputs']))
        cases=[b for b in s['records'].values() if b.get('experiment')=='robustness'];self.assertEqual(len(cases),6)
        self.assertTrue(all(b['result']['status']=='OPTIMAL' for b in cases))
        result=stability(cases);self.assertEqual(result['optimal'],6)
        self.assertEqual(sum(v['count'] for v in result['first_fives']),6)
        for row in ranking(s['reference'],s['records']):
            if row['comparable']:self.assertLessEqual(row['common_delta'],1e-5)
        infeasible=copy.deepcopy(cases[0]);infeasible['result']={'status':'INFEASIBLE'}
        self.assertEqual(stability([infeasible])['optimal'],0)
        self.assertEqual(original,initial_inputs())

if __name__=='__main__':unittest.main()
