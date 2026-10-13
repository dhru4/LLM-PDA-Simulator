import tempfile,unittest
from fault_gate import FsyncFault
class GateTests(unittest.TestCase):
 def test_pre_failure_after_real_header(self):
  with tempfile.TemporaryFile() as f:
   gate=FsyncFault('pre');gate(f.fileno());gate.release.set()
   with self.assertRaisesRegex(OSError,'QA_OPERATING_AUDIT_FSYNC'):gate(f.fileno())
   self.assertEqual(gate.count,2);self.assertTrue(gate.entered.is_set());self.assertFalse(gate.timed_out)
 def test_post_keeps_real_header_and_intent(self):
  with tempfile.TemporaryFile() as f:
   gate=FsyncFault('post');gate.release.set();gate(f.fileno());gate(f.fileno())
   with self.assertRaisesRegex(OSError,'QA_OPERATING_AUDIT_FSYNC'):gate(f.fileno())
   self.assertEqual(gate.count,3);self.assertFalse(gate.timed_out)
 def test_invalid_mode_rejected(self):
  with self.assertRaises(ValueError):FsyncFault('anything')
if __name__=='__main__':unittest.main()
