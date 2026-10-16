import unittest
from phase_guard import PhaseGuard

class PhaseTests(unittest.TestCase):
    def test_second_trial_requires_completed_unchanged_boundary(self):
        g=PhaseGuard();s={'state':'running','trial':'COMPLETE','event':1};h='a'*64
        g.check_trial(1)
        with self.assertRaises(AssertionError):g.check_trial(2)
        with self.assertRaises(AssertionError):g.unlock(s,h,1,True)
        g.seal(s,h,1,True,True)
        for state,digest,trials,stopped in [(dict(s,event=2),h,1,True),(s,'b'*64,1,True),(s,h,2,True),(s,h,1,False)]:
            with self.assertRaises(AssertionError):g.unlock(state,digest,trials,stopped)
        g.unlock(s,h,1,True);g.check_trial(2)
        with self.assertRaises(AssertionError):g.check_trial(3)
        with self.assertRaises(AssertionError):g.unlock(s,h,1,True)

    def test_seal_requires_real_complete_and_stopped_one_trial(self):
        for trials,complete,stopped in [(0,True,True),(1,False,True),(1,True,False),(2,True,True)]:
            with self.assertRaises(AssertionError):PhaseGuard().seal({},'a'*64,trials,complete,stopped)

    def test_baseline_is_not_a_mutable_alias(self):
        g=PhaseGuard();s={'events':[]};g.seal(s,'a'*64,1,True,True);s['events'].append(1)
        with self.assertRaises(AssertionError):g.compare(s,'a'*64,1,True)

if __name__=='__main__':unittest.main()
