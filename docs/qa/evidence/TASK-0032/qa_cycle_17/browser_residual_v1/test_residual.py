import asyncio,json,tempfile,unittest
from pathlib import Path
from residual_observation import ResidualObservation
class ResidualTests(unittest.IsolatedAsyncioTestCase):
 async def test_writer_complete_no_profile_or_arm(self):
  with tempfile.TemporaryDirectory() as d:
   observer=ResidualObservation(d,{})
   observer.sample({'utc':1,'runtime_state':'empty'},observer.clock());observer.tick()
   self.assertTrue(await observer.finish());self.assertEqual(observer.written_samples,1);self.assertFalse(observer.profile.armed)
   self.assertEqual(json.loads((Path(d)/'native_current.json').read_text())['runtime_state'],'empty')
 async def test_writer_error_not_masked(self):
  with tempfile.TemporaryDirectory() as d:
   def failed(*args):raise OSError('fixture')
   observer=ResidualObservation(d,{},writer=failed);observer.sample({'utc':1},observer.clock())
   self.assertFalse(await observer.finish());self.assertTrue(observer.failed)
 async def test_empty_and_overflow_not_valid(self):
  with tempfile.TemporaryDirectory() as d:
   observer=ResidualObservation(d,{});self.assertFalse(await observer.finish())
   observer.sample_count=4096;observer.sample({'utc':1},observer.clock());self.assertFalse(await observer.finish());self.assertTrue(observer.sample_overflow)
if __name__=='__main__':unittest.main()
