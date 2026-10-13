import unittest
from phase_guard import PhaseGuard
class PhaseTests(unittest.TestCase):
 def test_second_requires_first_aborted(self):
  g=PhaseGuard();g.check_trial(1)
  with self.assertRaises(AssertionError):g.check_trial(2)
  for args in [(0,True,True,1),(1,False,True,1),(1,True,False,1),(1,True,True,0),(1,True,True,2)]:
   with self.assertRaises(AssertionError):g.unlock_second(*args)
  g.unlock_second(1,True,True,1);g.check_trial(2)
  with self.assertRaises(AssertionError):g.check_trial(3)
 def test_complete_boundary_and_journal_invariant(self):
  g=PhaseGuard();g.unlock_second(1,True,True,1);s={'trial':'COMPLETE','events':[]};h='a'*64
  for args in [(s,h,1,True,True),(s,h,2,False,True),(s,h,2,True,False)]:
   with self.assertRaises(AssertionError):g.seal(*args)
  g.seal(s,h,2,True,True)
  with self.assertRaises(AssertionError):g.unlock(s,'b'*64,2,True)
  s['events'].append(1)
  with self.assertRaises(AssertionError):g.unlock(s,h,2,True)
  g.unlock({'trial':'COMPLETE','events':[]},h,2,True);self.assertEqual(g.phase,'loss')
  with self.assertRaises(AssertionError):g.unlock(s,h,2,True)
 def test_no_third_trial_after_complete_or_loss(self):
  g=PhaseGuard();g.unlock_second(1,True,True,1);g.seal({},'a'*64,2,True,True)
  with self.assertRaises(AssertionError):g.check_trial(3)
  g.unlock({},'a'*64,2,True)
  with self.assertRaises(AssertionError):g.check_trial(3)
if __name__=='__main__':unittest.main()
