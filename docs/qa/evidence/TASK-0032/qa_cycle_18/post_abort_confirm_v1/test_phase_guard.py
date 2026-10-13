import unittest
from phase_guard import PhaseGuard
class FocusedTests(unittest.TestCase):
 def test_exact_abort_prerequisite(self):
  for args in [(0,True,True,1),(1,False,True,1),(1,True,False,1),(1,True,True,0),(1,True,True,2),(True,True,True,1)]:
   with self.assertRaises(AssertionError):PhaseGuard().unlock_second(*args)
  g=PhaseGuard();g.check_trial(1)
  with self.assertRaises(AssertionError):g.check_trial(2)
  g.unlock_second(1,True,True,1);g.check_trial(2)
  with self.assertRaises(AssertionError):g.unlock_second(1,True,True,1)
 def test_second_start_exact_counts_and_state(self):
  for args in [(1,2,1,'RUNNING'),(2,1,1,'RUNNING'),(2,3,1,'RUNNING'),(2,2,0,'RUNNING'),(2,2,2,'RUNNING'),(2,2,1,'READY'),(True,2,1,'RUNNING')]:
   g=PhaseGuard();g.unlock_second(1,True,True,1)
   with self.assertRaises(AssertionError):g.confirm(*args)
  for state in ('RUNNING','COMPLETE'):
   g=PhaseGuard();g.unlock_second(1,True,True,1);g.confirm(2,2,1,state);self.assertEqual(g.phase,'confirmed');g.check_trial(2)
   with self.assertRaises(AssertionError):g.check_trial(3)
   with self.assertRaises(AssertionError):g.confirm(2,2,1,state)
if __name__=='__main__':unittest.main()
