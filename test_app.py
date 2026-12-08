"""Preserved evidence-interface Streamlit interaction tests; optimization is never replaced by canned results."""
import copy
import unittest
from pathlib import Path
from unittest.mock import patch
from streamlit.testing.v1 import AppTest

class AppTests(unittest.TestCase):
    def app(self):
        a=AppTest.from_file(str(Path(__file__).with_name('legacy_app.py'))).run(timeout=30)
        self.assertFalse(a.exception)
        return a
    def widget(self,a,kind,label):return next(w for w in getattr(a,kind) if w.label==label)
    def click(self,a,label):
        self.widget(a,'button',label).click().run(timeout=40)
        self.assertFalse(a.exception)
    def page(self,a,name):
        self.widget(a,'radio','Workspace').set_value(name).run()
        self.assertFalse(a.exception)
    def test_navigation_staleness_and_persistent_restrictions(self):
        a=self.app();self.click(a,'Run optimization')
        self.assertEqual(a.session_state['solution']['result']['status'],'OPTIMAL')
        original=a.session_state['solution']['fingerprint']
        self.page(a,'Court & rotation')
        self.widget(a,'multiselect','Lock into next lineup only').set_value(['CU24']).run()
        self.assertTrue(a.warning)
        self.page(a,'Matchup scouting');self.page(a,'Court & rotation')
        self.assertEqual(a.session_state['lock_ids'],['CU24'])
        self.click(a,'Run optimization')
        self.assertNotEqual(original,a.session_state['solution']['fingerprint'])
        self.assertIn('CU24',a.session_state['solution']['result']['lineups'][0])
        self.widget(a,'selectbox','Opponent sample').select_index(0).run()
        self.assertTrue(a.warning)
    def test_infeasibility_and_actual_history(self):
        a=self.app();self.page(a,'Court & rotation');self.click(a,'Run optimization')
        before=sum(p['minutes_played'] for p in a.session_state['roster'])
        self.widget(a,'checkbox','This stint actually happened; update minutes and history').check().run()
        self.click(a,'Commit actual completed stint')
        self.assertEqual(sum(p['minutes_played'] for p in a.session_state['roster']),before+10)
        self.assertEqual(a.session_state['horizon_minutes'],14)
        self.assertNotIn('solution',a.session_state)
        ids=[p['id'] for p in a.session_state['roster'][:6]]
        self.widget(a,'multiselect','Lock into next lineup only').set_value(ids).run()
        self.click(a,'Run optimization')
        self.assertEqual(a.session_state['solution']['result']['status'],'INFEASIBLE')
        self.assertTrue(a.error)
    def test_saved_experiments_and_pool_reset(self):
        a=self.app();self.page(a,'Scenario laboratory')
        self.click(a,'Run baseline + workload + continuity experiments')
        self.assertEqual(len(a.session_state['saved']),3)
        self.assertTrue(all(b['result']['status']=='OPTIMAL' for b in a.session_state['saved'].values()))
        snapshots=copy.deepcopy(a.session_state['saved'])
        self.widget(a,'checkbox','Include players with fewer than 60 recorded minutes').check().run()
        self.assertEqual(len(a.session_state['roster']),14)
        self.assertEqual(a.session_state['saved'],snapshots)
        self.assertNotIn('solution',a.session_state)
    def test_shortest_horizon_completion_and_invalid_weights(self):
        a=self.app();self.widget(a,'number_input','Planning minutes').set_value(2).run()
        self.page(a,'Court & rotation');self.click(a,'Run optimization')
        self.widget(a,'checkbox','This stint actually happened; update minutes and history').check().run()
        self.click(a,'Commit actual completed stint')
        self.assertTrue(a.session_state['segment_complete'])
        self.assertTrue(self.widget(a,'button','Run optimization').disabled)
        self.widget(a,'number_input','Planning minutes').set_value(4).run()
        self.assertFalse(self.widget(a,'button','Run optimization').disabled)
        self.widget(a,'checkbox','Override attribute weights').check().run()
        for label in ['Shooting','Creation','Security','Perimeter','Interior','Rebounding']:
            self.widget(a,'number_input',label).set_value(0.0)
        a.run();self.click(a,'Run optimization')
        self.assertTrue(a.error);self.assertNotIn('solution',a.session_state)
    def test_solver_error_withholds_previous_recommendation(self):
        a=self.app();self.click(a,'Run optimization')
        with patch('decision.optimize',side_effect=RuntimeError('Test solver unavailable')):
            self.click(a,'Run optimization')
        self.assertNotIn('solution',a.session_state)
        self.assertTrue(any('Test solver unavailable' in e.value for e in a.error))
        self.assertFalse(a.metric)

if __name__=='__main__':unittest.main()
