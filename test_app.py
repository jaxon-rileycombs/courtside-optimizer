"""Integration checks for coach interactions; run python -m unittest -v test_app.py."""
import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest

class AppTests(unittest.TestCase):
    def test_solve_conflict_and_actual_update(self):
        a=AppTest.from_file(str(Path(__file__).with_name('app.py'))).run(timeout=30)
        self.assertFalse(a.exception)
        def click(label):
            next(b for b in a.button if b.label==label).click().run(timeout=30)
            self.assertFalse(a.exception)
        click('Optimize lineup and rotation')
        self.assertEqual(a.session_state['solution']['rotation']['status'],'OPTIMAL')
        original=sum(p['minutes_played'] for p in a.session_state['roster'])
        a.checkbox[0].check().run()
        click('Commit actual completed stint')
        self.assertEqual(sum(p['minutes_played'] for p in a.session_state['roster']), original+10)
        a.multiselect[0].set_value(['P01','P02','P03','P04','P05','P06']).run()
        click('Optimize lineup and rotation')
        self.assertEqual(a.session_state['solution']['rotation']['status'],'INFEASIBLE')
        self.assertTrue(a.error)
if __name__=='__main__':unittest.main()
