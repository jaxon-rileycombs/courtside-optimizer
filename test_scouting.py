"""V4 presentation data must remain truthful, reproducible and outside the optimizer."""
import copy,hashlib,io,json,tempfile,unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch
from backend import check_plan
from decision import data_version
from intelligence import measures
from scouting import scouting_catalog,presentation_version
from workstation import initial_inputs,solve
from tools.refresh_scouting import historical_games,normalize_roster,build
ROOT=Path(__file__).parent
class ScoutingTests(unittest.TestCase):
    def test_v3_engine_policy_and_evidence_are_unchanged(self):
        manifest=json.loads((ROOT/'tests/fixtures/v3_preserved_manifest.json').read_text())
        for name,expected in manifest.items():self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),expected,name)
        v3=json.loads((ROOT/'v3_results.json').read_text())['records']['v3-csu']
        current=initial_inputs();self.assertEqual(current,v3['inputs'])
        b=solve(current,'V4 regression');self.assertEqual(b['result']['status'],'OPTIMAL')
        self.assertAlmostEqual(b['result']['objective'],v3['result']['objective'],places=6)
        self.assertTrue(check_plan(current['players'],current['config'],b['result']))
    def test_historical_coverage_and_formulas(self):
        d=scouting_catalog();self.assertEqual(len(d['history']),62);self.assertEqual(len(d['gaps']),3)
        pairs={(p['team_id'],p['year']) for p in d['history']};self.assertEqual(len(pairs),62)
        self.assertEqual(len(pairs|{(g['team_id'],g['year']) for g in d['gaps']}),65)
        for p in d['history']:
            self.assertIn(p['year'],range(2022,2027));self.assertEqual(p['wins']+p['losses'],p['games'])
            self.assertLessEqual(p['through'],f"{p['year']}-06-30")
            self.assertAlmostEqual(p['metrics']['win_pct'],100*p['wins']/p['games'])
            if p['metrics']['pace'] is not None:
                expected=measures(p['team'],p['opponents'])
                for metric,value in expected.items():self.assertAlmostEqual(p['metrics'][metric],value)
            if p['metrics']['scoring_margin'] is not None:self.assertAlmostEqual(p['metrics']['scoring_margin'],(p['team']['points']-p['opponents']['points'])/p['games'])
        self.assertEqual(sum(p['metrics']['pace'] is not None for p in d['history']),45)
    def test_coverage_is_granular_and_conflicts_are_not_zero_filled(self):
        d=scouting_catalog();record=next(p for p in d['history'] if p['team_id']=='csu' and p['year']==2025)
        self.assertEqual(record['status'],'VERIFIED RECORD ONLY');self.assertIsNone(record['metrics']['scoring_margin']);self.assertIsNone(record['team']['points']);self.assertIsNone(record['metrics']['efg'])
        wmt=next(p for p in d['history'] if p['team_id']=='stanford')
        self.assertIsNone(wmt['metrics']['off_efficiency']);self.assertIsNone(wmt['metrics']['orb_pct']);self.assertIsNotNone(wmt['metrics']['efg'])
        self.assertIn('absent',wmt['missing_reason'])
    def test_roster_assets_and_statistical_joins(self):
        d=scouting_catalog();self.assertEqual(len(d['identities']),13)
        profiles={p['id']:p for p in json.loads((ROOT/'data/intelligence.json').read_text())['profiles']}
        for team in d['identities']:
            self.assertEqual(team['season'],'2026-27');self.assertTrue(team['logo'].startswith('https://a.espncdn.com/'))
            joined=[p['stats_id'] for p in team['roster'] if p.get('stats_id')]
            self.assertEqual(len(joined),len(set(joined)))
            if team['id'] in profiles:self.assertEqual(set(joined),{p['id'] for p in profiles[team['id']]['players']})
            else:self.assertEqual(joined,[])
            for p in team['roster']:
                if p['portrait']:self.assertTrue(p['portrait'].startswith('https://a.espncdn.com/'))
        self.assertEqual(d['teams']['providence']['record']['wins'],6)
    def test_current_wrapper_is_not_historical_season_evidence(self):
        event=dict(id='one',date='2022-03-15T20:00Z',season={'year':2022},competitions=[dict(status={'type':{'completed':True}},competitors=[dict(id='38',score={'value':70}),dict(id='36',score={'value':60},team={'displayName':'CSU'})])])
        d=dict(season={'year':2027},requestedSeason={'year':2022},team={'id':'38'},events=[event])
        self.assertEqual(historical_games(d,2022,'38')[0]['points'],70)
        bad=copy.deepcopy(d);bad['events'][0]['season']['year']=2027
        with self.assertRaisesRegex(ValueError,'event season'):historical_games(bad,2022,'38')
        bad=copy.deepcopy(d);del bad['requestedSeason']
        with self.assertRaisesRegex(ValueError,'requested historical'):historical_games(bad,2022,'38')
        bad=copy.deepcopy(d);bad['events'][0]['date']='2026-03-15T20:00Z'
        with self.assertRaisesRegex(ValueError,'calendar'):historical_games(bad,2022,'38')
    def test_identity_matching_does_not_guess_or_accept_untrusted_images(self):
        spec={'id':'cu','espn_id':'38','url':'https://cubuffs.com/'}
        d=dict(season={'year':2027},team={'id':'38'},athletes=[dict(id='one',displayName='Alex Dickeson',headshot={'href':'https://untrusted.example/person.png'})])
        rows=normalize_roster(d,spec,[{'id':'CU01','name':'Alex Dickeson'}]);self.assertEqual(rows[0]['stats_id'],'CU01');self.assertIsNone(rows[0]['portrait'])
        d['athletes'][0]['displayName']='Alex Different'
        rows=normalize_roster(d,spec,[{'id':'CU01','name':'Alex Dickeson'}]);self.assertNotIn('stats_id',rows[0]);self.assertEqual(rows[1]['stats_id'],'CU01');self.assertIsNone(rows[1]['portrait'])
    def test_presentation_updates_cannot_change_optimization_data_version(self):
        version=data_version();source=json.loads((ROOT/'data/scouting.json').read_text())
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp);(path/'scouting.json').write_text(json.dumps(source))
            with patch('scouting.ROOT',path):
                first=presentation_version();source['history'][0]['metrics']['win_pct']=1;(path/'scouting.json').write_text(json.dumps(source));self.assertNotEqual(first,presentation_version());self.assertEqual(data_version(),version)
                self.assertIsNone(scouting_catalog())
    def test_failed_refresh_keeps_previous_snapshot(self):
        class Unavailable:
            sources={}
            def get(self,url):raise OSError('Unavailable')
            def json(self,url):raise OSError('Unavailable')
        with tempfile.TemporaryDirectory() as temp:
            out=Path(temp)/'snapshot.json';out.write_text('LAST VERIFIED PRESENTATION')
            with redirect_stdout(io.StringIO()):
                with self.assertRaisesRegex(ValueError,'preserved'):build(Unavailable(),out)
            self.assertEqual(out.read_text(),'LAST VERIFIED PRESENTATION')
if __name__=='__main__':unittest.main()
