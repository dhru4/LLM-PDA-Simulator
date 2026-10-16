import unittest
from phase_guard import PhaseGuard
class GuardTests(unittest.TestCase):
 def test_one_trial_strict(self):
  g=PhaseGuard();g.check_trial(0);g.check_trial(1)
  for n in [True,-1,2,1.0]:
   with self.assertRaises(AssertionError):g.check_trial(n)
 def test_complete_requires_exact_truth(self):
  for trials,complete,stopped,starts,aborts in [(0,True,True,1,0),(1,False,True,1,0),(1,True,False,1,0),(1,True,True,0,0),(1,True,True,2,0),(1,True,True,1,1),(True,True,True,1,0)]:
   with self.assertRaises(AssertionError):PhaseGuard().seal({},'a'*64,trials,complete,stopped,starts,aborts)
 def test_complete_snapshot_deepcopy_and_journal(self):
  g=PhaseGuard();s={'events':[]};g.seal(s,'a'*64,1,True,True,1,0);s['events'].append(1)
  for state,digest in [(s,'a'*64),({'events':[]},'b'*64)]:
   with self.assertRaises(AssertionError):g.unlock(state,digest,1,True)
  g.unlock({'events':[]},'a'*64,1,True);self.assertEqual(g.phase,'loss')
  with self.assertRaises(AssertionError):g.check_trial(1)
 def test_fallback_only_zero_idle_stopped_healthy_no_start(self):
  for trials,stopped,starts,idle,healthy in [(1,True,0,True,True),(0,False,0,True,True),(0,True,1,True,True),(0,True,0,False,True),(0,True,0,True,False),(False,True,0,True,True)]:
   with self.assertRaises(AssertionError):PhaseGuard().fallback({},'a'*64,trials,stopped,starts,idle,healthy)
  g=PhaseGuard();g.fallback({},'a'*64,0,True,0,True,True);self.assertEqual(g.phase,'fallback_loss')
  with self.assertRaises(AssertionError):g.unlock({},'a'*64,0,True)
  with self.assertRaises(AssertionError):g.check_trial(1)
 def test_loss_once_healthy_and_immutable(self):
  for fallback in (False,True):
   g=PhaseGuard();n=0 if fallback else 1
   if fallback:g.fallback({},'a'*64,0,True,0,True,True)
   else:g.seal({},'a'*64,1,True,True,1,0);g.unlock({},'a'*64,1,True)
   for state,digest,stopped,healthy in [({'changed':1},'a'*64,True,True),({},'b'*64,True,True),({},'a'*64,False,True),({},'a'*64,True,False)]:
    with self.assertRaises(AssertionError):g.take_loss(state,digest,n,stopped,healthy)
   g.take_loss({},'a'*64,n,True,True)
   with self.assertRaises(AssertionError):g.take_loss({},'a'*64,n,True,True)
 def test_fallback_cannot_replace_sealed_complete(self):
  g=PhaseGuard();g.seal({},'a'*64,1,True,True,1,0)
  with self.assertRaises(AssertionError):g.fallback({},'a'*64,0,True,0,True,True)
 def test_bad_digest_and_unarmed_loss(self):
  for h in ['', 'z'*64, None]:
   with self.assertRaises(AssertionError):PhaseGuard().seal({},h,1,True,True,1,0)
  with self.assertRaises(AssertionError):PhaseGuard().take_loss({},'a'*64,0,True,True)
if __name__=='__main__':unittest.main()
