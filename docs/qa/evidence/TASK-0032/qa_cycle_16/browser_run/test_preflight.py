import json,sys,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import preflight as p
import bootstrap

class Fixture:
    def __init__(self,root):
        self.root=root;self.paths={};self.ids={};self.files={};self.packages={};self.quit=[];self.observed=[]
        for name in (p.RENDERER,*p.PEERS):
            folder=root/name;folder.mkdir();(folder/'config').mkdir();(folder/'config/extension.toml').write_text('pinned')
            self.paths[name]=str(folder);self.ids[name]=name+'-1.0.4+00c488ae.wx64.r.cp312'
            self.packages[name]={'id':self.ids[name],'target':str(folder),'config_sha256':p.digest(folder/'config/extension.toml')}
        for n in range(42):
            name=f'file{n}.py';target=Path(self.paths[p.RENDERER])/name;target.write_text(str(n));self.files[name]=p.digest(target)
        self.renderer={'id':self.ids[p.RENDERER],'path':self.paths[p.RENDERER],'files':self.files}
        self.manager=SimpleNamespace(get_enabled_extension_id=lambda name:name,
            get_extension_dict=lambda eid:{'package/packageId':self.ids[eid],'SECRET':'must not dump'},
            get_extension_path=lambda eid:self.paths[eid])
        self.checks=p.Checks(root/'receipt.json')
    def run(self):p.package_checks(self.manager,self.renderer,self.packages,self.checks)
    def receipt(self):return json.loads((self.root/'receipt.json').read_text())

class PreflightTests(unittest.TestCase):
    def test_exact_renderer_and_seven_peers_pass_before_observer(self):
        with tempfile.TemporaryDirectory() as temp:
            f=Fixture(Path(temp));f.run();self.assertEqual(len(f.receipt()['checks']),73)
            self.assertTrue(all(row['passed'] for row in f.receipt()['checks']))
            if sys.platform=='win32':
                f.checks=p.Checks(f.root/'case.json');f.paths={name:path.upper() for name,path in f.paths.items()};f.run()
                self.assertTrue(all(row['passed'] for row in f.checks.rows))
            (f.root/'package_manifest.json').write_text(json.dumps(f.renderer))
            profile=f.root/'profile.json';profile.write_text('{}')
            app=SimpleNamespace(get_extension_manager=lambda:f.manager,post_quit=f.quit.append)
            base=SimpleNamespace(load_provenance=lambda:{'resolved_packages':list(f.packages.values())},validate_live_runtime=lambda *a,**k:None)
            with patch.object(bootstrap,'PROFILE',profile):
                self.assertTrue(bootstrap.admit(app,SimpleNamespace(get=lambda _:False),base,f.root,lambda:f.observed.append(json.loads((f.root/'native_package_admission.json').read_text())['passed'])))
            self.assertEqual(f.observed,[True]);self.assertEqual(f.quit,[])

    def test_identity_path_and_file_failures_record_actual_operand_before_stop(self):
        for change in ('id','path','file','peer'):
            with self.subTest(change=change),tempfile.TemporaryDirectory() as temp:
                f=Fixture(Path(temp))
                if change=='id':f.ids[p.RENDERER]='wrong-package'
                elif change=='path':f.paths[p.RENDERER]=str(f.root)
                elif change=='file':(Path(f.paths[p.RENDERER])/'file0.py').write_text('changed')
                else:f.ids[p.PEERS[-1]]='wrong-peer'
                with self.assertRaises(p.AdmissionError):f.run()
                rows=f.receipt()['checks'];self.assertFalse(rows[-1]['passed']);self.assertIsNotNone(rows[-1]['actual'])
                self.assertNotEqual(rows[-1]['expected'],rows[-1]['actual']);self.assertTrue(all(row['passed'] for row in rows[:-1]))

    def test_missing_or_oversize_operand_fails_closed_without_full_dict_dump(self):
        for value in (None,'x'*193,{'secret':'never'},''):
            with tempfile.TemporaryDirectory() as temp:
                f=Fixture(Path(temp));f.manager.get_enabled_extension_id=lambda _:value
                with self.assertRaises(p.AdmissionError):f.run()
                receipt=f.receipt();self.assertIsNone(receipt['checks'][-1]['actual'])
                self.assertEqual(receipt['checks'][-1]['failure'],'invalid_operand');self.assertNotIn('secret',json.dumps(receipt).lower())
        with tempfile.TemporaryDirectory() as temp:
            f=Fixture(Path(temp));(Path(f.paths[p.RENDERER])/'file0.py').unlink()
            with self.assertRaises(p.AdmissionError):f.run()
            self.assertEqual(f.receipt()['checks'][-1]['error_name'],'FileNotFoundError')

    def test_receipt_bounds_and_first_failure_preserve_predecessors(self):
        with tempfile.TemporaryDirectory() as temp:
            checks=p.Checks(Path(temp)/'receipt.json')
            for _ in range(95):checks.check(p.RENDERER,'enabled_id','valid','valid','id')
            with self.assertRaises(p.AdmissionError):checks.check(p.RENDERER,'enabled_id','valid','valid','id')
            before=checks.path.read_bytes();self.assertLessEqual(len(before),128*1024);self.assertEqual(len(checks.rows),96)
            with self.assertRaises(p.AdmissionError):checks.check(p.RENDERER,'enabled_id','other','other','id')
            self.assertEqual(checks.path.read_bytes(),before)

    def test_failed_admission_never_enters_observer_or_enrollment(self):
        with tempfile.TemporaryDirectory() as temp:
            f=Fixture(Path(temp));f.ids[p.RENDERER]='wrong';(f.root/'package_manifest.json').write_text(json.dumps(f.renderer))
            app=SimpleNamespace(get_extension_manager=lambda:f.manager,post_quit=f.quit.append)
            base=SimpleNamespace(load_provenance=lambda:{'resolved_packages':list(f.packages.values())},validate_live_runtime=lambda *a,**k:None)
            self.assertFalse(bootstrap.admit(app,None,base,f.root,lambda:f.observed.append('observer/enrollment')))
            self.assertEqual(f.observed,[]);self.assertEqual(f.quit,[1]);self.assertFalse(json.loads((f.root/'native_package_admission.json').read_text())['passed'])

    def test_supervisor_failed_admission_deadline_identity_and_forced_failure(self):
        timer=p.FailureDeadline();self.assertFalse(timer.observe({'passed':True},0));self.assertFalse(timer.observe({'passed':False},4))
        self.assertFalse(timer.observe({'passed':False},33.999));self.assertTrue(timer.observe({'passed':False},34))
        events=[];process=SimpleNamespace(pid=7,terminate=lambda:events.append('terminate'),wait=lambda timeout:99)
        identity={'ProcessId':7,'CreationDate':'exact','ExecutablePath':'approved'}
        for current in (None,{**identity,'CreationDate':'reused'}):
            with self.assertRaises(p.AdmissionError):timer.terminate(process,identity,current,lambda n,v:events.append(v))
        self.assertNotIn('terminate',events)
        self.assertEqual(timer.terminate(process,identity,dict(identity),lambda n,v:events.append(v)),99)
        self.assertEqual(events[-1],'terminate');self.assertTrue(events[-2]['forced']);self.assertFalse(events[-2]['cleanup_pass'])

    def test_profile_raw_hash_retained_and_native_reuse_invalidated(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'profile.json';path.write_text(json.dumps({'app':{'hydra':{'renderSettings':{'saveUsdAttributes':True}}},'secret':'never dump'}))
            snapshot=p.profile_snapshot(path);self.assertEqual(snapshot['raw_sha256'],p.digest(path));self.assertFalse(snapshot['native_reuse_valid'])
            self.assertEqual(snapshot['historical_drift'],'UNKNOWN');self.assertNotIn('never dump',json.dumps(snapshot))
            self.assertTrue(snapshot['settings']['/app/hydra/renderSettings/saveUsdAttributes']['value'])
            self.assertFalse(snapshot['settings']['/xr/persistence/enabled']['present'])
            checks=p.Checks(Path(temp)/'effective.json')
            with self.assertRaises(p.AdmissionError):p.effective_settings(SimpleNamespace(get=lambda _:True),checks)
            before=snapshot['raw_sha256'];path.write_text('{}');self.assertNotEqual(p.profile_snapshot(path)['raw_sha256'],before)

if __name__=='__main__':unittest.main(verbosity=2)
