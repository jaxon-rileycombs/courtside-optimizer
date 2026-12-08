"""Integration checks for coach interactions; run python -m unittest -v test_app.py."""
import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest

class AppTests(unittest.TestCase):
    def test_solve_conflict_and_actual_update(self):
        a=AppTest.from_file(str(Path(__file__).with_name('app.py'))).run(timeout=30)
        self.assertFalse(a.exception)
        next(w for w in a.selectbox if w.label=='Roster source').select('Fictional demonstration').run()
        def click(label):
            next(b for b in a.button if b.label==label).click().run(timeout=30)
            self.assertFalse(a.exception)
        click('Optimize lineup and rotation')
        self.assertEqual(a.session_state['solution']['rotation']['status'],'OPTIMAL')
        original=sum(p['minutes_played'] for p in a.session_state['roster'])
        next(w for w in a.checkbox if w.label=='This stint actually happened; update minutes and history').check().run()
        click('Commit actual completed stint')
        self.assertEqual(sum(p['minutes_played'] for p in a.session_state['roster']), original+10)
        a.multiselect[0].set_value(['P01','P02','P03','P04','P05','P06']).run()
        click('Optimize lineup and rotation')
        self.assertEqual(a.session_state['solution']['rotation']['status'],'INFEASIBLE')
        self.assertTrue(a.error)
    def test_cu_default_and_mode_reset(self):
        a=AppTest.from_file(str(Path(__file__).with_name('app.py'))).run(timeout=30)
        self.assertFalse(a.exception)
        self.assertEqual(len(a.session_state['roster']),9)
        next(b for b in a.button if b.label=='Optimize lineup and rotation').click().run(timeout=30)
        self.assertFalse(a.exception)
        self.assertEqual(a.session_state['solution']['rotation']['status'],'OPTIMAL')
        next(w for w in a.checkbox if w.label=='Include players with fewer than 60 recorded minutes').check().run()
        self.assertFalse(a.exception)
        self.assertEqual(len(a.session_state['roster']),14)
        self.assertNotIn('solution',a.session_state)

if __name__=='__main__':unittest.main()
