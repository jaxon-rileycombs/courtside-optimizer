import itertools
import unittest
from cu_data import *
from backend import enumerate_lineups,optimize,settings,check_plan
from tools.refresh_cu_data import reconstruct

class CUDataTests(unittest.TestCase):
    def test_published_facts_and_coverage(self):
        ps=facts();meta=read_json('cu_provenance.json')
        self.assertEqual(len(ps),14)
        self.assertEqual(sum(p['points'] for p in ps),676)
        self.assertEqual(sum(p['minutes'] for p in ps),1800)
        for p in ps:
            self.assertEqual(p['points'],2*p['fgm']+p['three_pm']+p['ftm'])
        stints=read_json('cu_verified_stints.json')
        for game in {s['game_id'] for s in stints}:
            gs=[s for s in stints if s['game_id']==game]
            self.assertEqual(sum(s['seconds'] for s in gs),2400)
            self.assertTrue(all(len(set(s['players']))==5 for s in gs))
        self.assertEqual(meta['verified_games'],9)
    def test_small_samples_shrink_and_unknown_defense_stays_neutral(self):
        rows=evidence()
        tiny=next(p for p in rows if p['id']=='CU12')
        self.assertLess(tiny['adjusted_three_pct'],100*tiny['three_pm']/tiny['three_pa'])
        self.assertTrue(all(p['perimeter']==5 and p['interior']==5 for p in rows))
        self.assertEqual(len(load_cu_roster()),9)
        self.assertEqual(len(load_cu_roster(include_limited=True)),14)
    def test_cu_optimization_matches_enumeration(self):
        p=load_cu_roster();c=settings()
        r=optimize(p,c,single=True);exact=enumerate_lineups(p,c)
        self.assertEqual(r['status'],'OPTIMAL')
        self.assertAlmostEqual(r['raw_score_minutes'],2*exact[0]['score'])
        rotation=optimize(p,c)
        self.assertEqual(rotation['status'],'OPTIMAL')
        self.assertTrue(check_plan(p,c,rotation))
    def test_substitution_accounting_and_rejection(self):
        # Swap 1->6 after 10 minutes, then keep that five for the second half.
        stints,seconds,diffs=reconstruct(['1','2','3','4','5'],[[(600,'OUT','1'),(600,'IN','6')],[]],{'1':10,'2':40,'3':40,'4':40,'5':40,'6':30},tolerance=0)
        self.assertEqual(seconds['1'],600);self.assertEqual(seconds['6'],1800)
        with self.assertRaises(ValueError):reconstruct(['1','2','3','4','5'],[[(600,'OUT','6')],[]],{})
        with self.assertRaises(ValueError):reconstruct(['1','2','3','4','5'],[[],[]],{'1':1,'2':40,'3':40,'4':40,'5':40})
if __name__=='__main__':unittest.main()
