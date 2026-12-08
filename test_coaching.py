import copy,unittest
from workstation import initial_inputs,solve,action,new_state
from backend import check_plan
class CoachingTests(unittest.TestCase):
 def test_regulation_half_and_segment_actual_models(self):
  for stints,total in [(20,200),(10,100),(8,80)]:
   i=initial_inputs();i['config']['stints']=stints;i['context']['game_elapsed']=0
   r=solve(i,'game structure')['result'];self.assertEqual(r['status'],'OPTIMAL');self.assertEqual(sum(r['minutes'].values()),total);self.assertTrue(check_plan(i['players'],i['config'],r))
 def test_completed_clock_and_undo_and_remaining_guard(self):
  s=new_state();original=copy.deepcopy(s['inputs']);q=solve(original,'initial')['result']['lineups'][0]
  action(s,dict(id='play',revision=0,type='commit',lineup=q));self.assertEqual(s['inputs']['context']['game_elapsed'],2)
  action(s,dict(id='undo',revision=1,type='undo'));self.assertEqual(s['inputs'],original)
  i=copy.deepcopy(original);i['context']['game_elapsed']=38;i['config']['stints']=2
  with self.assertRaisesRegex(ValueError,'remaining'):solve(i,'past regulation')
