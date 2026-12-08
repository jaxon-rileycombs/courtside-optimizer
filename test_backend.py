import copy
import itertools
import unittest
from backend import *

class BasketballTests(unittest.TestCase):
    def test_exact_lineup_comparison(self):
        for profile in PROFILES:
            p=load_roster(); c=settings(weights=dict(zip(ATTRS,PROFILES[profile])))
            exact=enumerate_lineups(p,c); got=optimize(p,c,single=True)
            self.assertAlmostEqual(exact[0]['score']*2,got['raw_score_minutes'])
    def test_rotation_and_carry_history(self):
        p=load_roster(); c=settings(min_rest=2)
        p[0]['prior_run']=3
        p[5]['prior_rest']=1
        r=optimize(p,c)
        self.assertEqual(r['status'],'OPTIMAL')
        self.assertNotIn('P01',r['lineups'][0])
        self.assertNotIn('P06',r['lineups'][0])
        self.assertTrue(check_plan(p,c,r))
    def test_impossible_locks(self):
        p=load_roster(); r=optimize(p,settings(locks=[x['id'] for x in p[:6]]))
        self.assertEqual(r['status'],'INFEASIBLE'); self.assertTrue(r['conflicts'])
    def test_foul_out_and_injury(self):
        p=load_roster(); p[0]['fouls']=5; p[1]['available']=0
        r=optimize(p,settings())
        self.assertEqual(r['status'],'OPTIMAL')
        self.assertTrue(all('P01' not in q and 'P02' not in q for q in r['lineups']))
    def test_zero_weights_and_invalid_history(self):
        with self.assertRaises(ValueError):optimize(load_roster(),settings(weights=dict.fromkeys(ATTRS,0)))
        p=load_roster();p[0]['prior_rest']=1
        with self.assertRaises(ValueError):optimize(p,settings())
    def test_actual_commit_preserves_minutes(self):
        p=load_roster();q=['P01','P02','P03','P04','P05'];r=advance(p,q,2)
        self.assertEqual(sum(x['minutes_played'] for x in r)-sum(x['minutes_played'] for x in p),10)
        self.assertEqual(r[0]['prior_run'],2);self.assertEqual(r[5]['prior_rest'],3)
    def test_small_rotation_exhaustive(self):
        # Seven players, two stints: enumerate all possible plans independently.
        p=load_roster()[:7]; c=settings(stints=2,max_run=3,continuity=2)
        # Remove inherited playing history for a pregame instance.
        for a in p:a.update(prior_run=0,prior_rest=3,minutes_played=0,minutes_cap=4)
        s=scores(p,c);best=-float('inf');count=0
        for a,b in itertools.product(itertools.combinations([v['id'] for v in p],5),repeat=2):
            raw=2*sum(s[i] for q in (a,b) for i in q)
            r={'lineups':[list(a),list(b)],'minutes':{v['id']:2*(int(v['id'] in a)+int(v['id'] in b)) for v in p},'raw_score_minutes':raw}
            try:check_plan(p,c,r)
            except AssertionError:continue
            count+=1;best=max(best,raw-2*len(set(b)-set(a)))
        self.assertGreater(count,0)
        got=optimize(p,c);self.assertAlmostEqual(best,got['objective'])
if __name__=='__main__':unittest.main()
