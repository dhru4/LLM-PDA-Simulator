import json,tempfile,threading,unittest
from pathlib import Path
from unittest.mock import patch
import publication
class PublicationTests(unittest.TestCase):
 def test_final_absent_until_complete_atomic_publication(self):
  with tempfile.TemporaryDirectory() as folder:
   target=Path(folder)/'reply.json';entered=threading.Event();release=threading.Event();real=publication.os.replace
   def delayed(a,b):entered.set();self.assertTrue(release.wait(2));real(a,b)
   with patch.object(publication.os,'replace',delayed):
    t=threading.Thread(target=publication.publish,args=(target,{'pass':True,'value':'x'*10000}));t.start();self.assertTrue(entered.wait(2));self.assertFalse(target.exists());release.set();t.join(2);self.assertFalse(t.is_alive())
   self.assertEqual(json.loads(target.read_text()),{'pass':True,'value':'x'*10000});self.assertEqual(len(list(Path(folder).iterdir())),1)
 def test_replace_permission_retry_publishes_once(self):
  with tempfile.TemporaryDirectory() as folder:
   target=Path(folder)/'reply.json';real=publication.os.replace;calls=[]
   def retry(a,b):
    calls.append(1)
    if len(calls)<3:raise PermissionError('fixture')
    real(a,b)
   with patch.object(publication.os,'replace',retry):publication.publish(target,{'pass':True})
   self.assertEqual(len(calls),3);self.assertEqual(json.loads(target.read_text()),{'pass':True})
if __name__=='__main__':unittest.main(verbosity=2)
