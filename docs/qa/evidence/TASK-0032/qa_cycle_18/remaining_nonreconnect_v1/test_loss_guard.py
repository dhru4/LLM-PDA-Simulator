import unittest
from loss_guard import action_allowed,stopped_empty,unchanged,FIELDS
class LossGuardTests(unittest.TestCase):
    def row(self):
        return dict(runtime_state='empty',event_sequence=0,closed=False,preparation='NOT_PREPARED',time_s=0.0,events_fired=[],hmi={'history_count':0},logger_active=False,timeline=False,trials=0)
    def test_single_exact_order_no_replay_or_world_action(self):
        seen=set()
        for action,label in [('snapshot','connected'),('media_loss','profile_loss'),('snapshot','post_loss')]:
            record={'action':action,'label':label}
            self.assertTrue(action_allowed(record,seen));seen.add(label)
            self.assertFalse(action_allowed(record,seen))
        for action in ['START','PREPARE','control_loss','media_loss']:
            self.assertFalse(action_allowed({'action':action,'label':'profile_loss'},set()))
        self.assertFalse(action_allowed({'action':'snapshot','label':'connected','extra':True},set()))
    def test_empty_stopped_not_state_equivalence(self):
        row=self.row();self.assertTrue(stopped_empty(row))
        for key,value in [('runtime_state','complete'),('runtime_state','aborted'),('timeline',True),('logger_active',True),('closed',True),('preparation','PREPARED'),('trials',True),('trials',1)]:
            with self.subTest(key=key,value=value):self.assertFalse(stopped_empty(dict(row,**{key:value})))
    def test_every_required_world_operand_checked_but_media_may_change(self):
        row=self.row();self.assertTrue(unchanged(row,dict(row,media='inactive')))
        for key in FIELDS:
            after=dict(row);after[key]='changed';self.assertFalse(unchanged(row,after),key)
        del row['hmi'];self.assertFalse(unchanged(row,row))
if __name__=='__main__':unittest.main()
