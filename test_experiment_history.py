import copy,unittest
from unittest.mock import patch
from workstation import new_state,action,public_state
class HistoryTests(unittest.TestCase):
    def setUp(self):self.s=new_state();self.event('solve',name='Baseline')
    def event(self,kind,**kw):
        action(self.s,dict(type=kind,id=f'{kind}-{self.s["revision"]}',revision=self.s['revision'],**kw))
        self.assertFalse(self.s['error'])
    def test_identical_strategy_runs_reuse_without_solving(self):
        self.event('generate');old=copy.deepcopy(self.s['records']);bid=self.s['selected_batch']
        with patch('workstation.solve',side_effect=AssertionError('Repeated run must reuse')):self.event('generate')
        self.assertEqual(self.s['records'],old);self.assertEqual(self.s['selected_batch'],bid)
    def test_changed_inputs_create_separate_batch_and_local_ranking(self):
        self.event('generate');old=copy.deepcopy(self.s['records']);a=self.s['selected_batch']
        i=copy.deepcopy(self.s['inputs']);i['config']['continuity']=8
        self.event('generate',inputs=i);b=self.s['selected_batch'];self.assertNotEqual(a,b)
        for k,v in old.items():self.assertEqual(v,self.s['records'][k])
        p=public_state(self.s);g=next(g for g in p['history'] if g['id']==b)
        self.assertEqual({r['id'] for r in p['batch_boards'][b]['score']},set(g['record_ids']))
        self.event('remove_history',batch_ids=[b]);self.assertEqual(self.s['selected_batch'],a)
        self.assertEqual(self.s['records'][self.s['reference']]['batch_id'],a)
    def test_continuity_and_selection_do_not_merge_strategy_batches(self):
        self.event('generate');a=self.s['selected_batch'];self.event('sweep',penalties=[0,8]);b=self.s['selected_batch']
        count=len(self.s['records'])
        with patch('workstation.solve',side_effect=AssertionError('Repeated sweep')):self.event('sweep',penalties=[0,8])
        self.assertEqual(len(self.s['records']),count)
        p=public_state(self.s);ga=next(g for g in p['history'] if g['id']==a);gb=next(g for g in p['history'] if g['id']==b)
        self.assertEqual(ga['kind'],'strategy');self.assertEqual(gb['kind'],'continuity')
        keys=[ga['record_ids'][0],gb['record_ids'][0]];self.event('compare_set',keys=keys)
        self.assertEqual({r['id'] for r in public_state(self.s)['selection_boards']['score']},set(keys))
    def test_history_removal_and_restoration_are_recoverable(self):
        self.event('generate');before=copy.deepcopy(self.s['records']);ids=list(self.s['batches'])
        self.event('remove_history',batch_ids=ids);self.assertEqual(self.s['records'],{});self.assertIsNone(self.s['reference'])
        self.event('restore_history');self.assertEqual(self.s['records'],before);self.assertIsNotNone(self.s['reference'])
        self.assertEqual(self.s['records'][self.s['reference']]['batch_id'],self.s['selected_batch'])
    def test_metadata_actions_do_not_reset_input_revision(self):
        self.event('generate');rev=self.s['input_revision'];k=next(iter(self.s['records']));bid=self.s['selected_batch']
        self.event('reference',key=k);self.event('rename',key=k,name='Reviewed');self.event('view_batch',batch_id=bid)
        self.assertEqual(self.s['input_revision'],rev)
    def test_saved_copy_is_separate_from_continuity(self):
        self.event('sweep',penalties=[0,8]);k=next(k for k,b in self.s['records'].items() if b.get('experiment')=='continuity')
        self.event('duplicate',key=k);b=self.s['records'][self.s['active']]
        self.assertNotIn('experiment',b);self.assertNotIn('sweep_group',b)
        self.assertEqual(self.s['batches'][b['batch_id']]['kind'],'saved')
    def test_partial_batch_is_not_reused_after_failure(self):
        original=__import__('workstation').solve;calls=[0]
        def broken(*args):
            calls[0]+=1
            if calls[0]==3:raise RuntimeError('Interrupted batch')
            return original(*args)
        with patch('workstation.solve',side_effect=broken):
            action(self.s,dict(type='generate',id='failed',revision=self.s['revision']))
        self.assertTrue(self.s['error']);self.event('generate');self.assertEqual(len([b for b in self.s['batches'].values() if b['kind']=='strategy' and b['complete']]),1)
