import ast
import importlib.util
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from control_profile import Timing
import control_supervisor as supervisor

def observed():return 'SENTINEL_SECRET'
def nested(depth):
    if depth:nested(depth-1)
def targets(fn):return {(fn.__code__.co_filename,fn.__code__.co_qualname):'observe'}

class ControlDiagnosticTests(unittest.TestCase):
    def test_real_public_profiler_records_only_finite_target_timings(self):
        timing=Timing(targets(observed))
        with timing:
            for _ in range(140):observed()
        value=timing.snapshot()
        self.assertEqual(len(value['records']),128)
        self.assertTrue(value['restored']);self.assertFalse(value['failed'])
        self.assertNotIn('SENTINEL',json.dumps(value))
        for row in value['records']:
            self.assertEqual(set(row),{'label','start_ms','gap_ms','duration_ms','overbound'})
            self.assertEqual(row['label'],'observe')
            self.assertTrue(all(0<=row[key]<=60000 for key in ('start_ms','gap_ms','duration_ms')))
        self.assertEqual(timing.stack,[])

    def test_existing_profiler_preserved_and_exception_restores(self):
        previous=lambda *_:None
        sys.setprofile(previous)
        try:
            with self.assertRaises(RuntimeError):
                with Timing(targets(observed)):pass
            self.assertIs(sys.getprofile(),previous)
        finally:sys.setprofile(None)
        timing=Timing(targets(observed))
        with self.assertRaises(ValueError):
            with timing:
                observed();raise ValueError('SENTINEL')
        self.assertTrue(timing.snapshot()['restored'])

    def test_nesting_and_time_bounds_fail_finite_without_affecting_work(self):
        timing=Timing(targets(nested))
        with timing:nested(12)
        self.assertTrue(timing.failed);self.assertEqual(timing.stack,[])
        self.assertEqual(Timing.bounded(75),(60000.0,True))
        self.assertEqual(Timing.bounded(-1),(0.0,False))

    def test_cleanup_uses_held_handle_and_exact_verified_identity(self):
        class Identity:
            pid=123;creation_ticks='639000000000000000';exe='D:/safe/kit.exe'
        with patch.object(supervisor.shutil,'which',return_value='C:/Program Files/PowerShell/7/pwsh.exe'),patch.object(supervisor.subprocess,'run') as run:
            supervisor.stop_owned(Identity(),'a'*64)
        command=run.call_args.args[0][-1]
        self.assertLess(command.index('$null=$handle.Handle'),command.index('$current=Get-CimInstance'))
        self.assertLess(command.index('cleanup_identity_mismatch'),command.index('$handle.Kill()'))
        for required in ('123','639000000000000000','D:/safe/kit.exe','a'*64,'WaitForExit(10000)'):
            self.assertIn(required,command)
        self.assertTrue(run.call_args.kwargs['check'])
        self.assertEqual(run.call_args.kwargs['timeout'],15)

    def test_native_recipe_has_only_observation_and_original_cleanup(self):
        source=(HERE/'control_native.py').read_text(encoding='utf-8');tree=ast.parse(source)
        attributes={node.attr for node in ast.walk(tree) if isinstance(node,ast.Attribute)}
        self.assertFalse({'start','reset','abort','prepare','select','setprofile'}&attributes)
        for required in ('service_facts(service)','len(rows)==1','context.close_stage_async()',"with timing:","time.monotonic()+25"):
            self.assertIn(required,source)
        for path in HERE.glob('control_*.py'):compile(path.read_text(encoding='utf-8'),str(path),'exec')
        self.assertNotIn('traceback',source)

    def test_private_acl_requires_only_inheritable_private_principals(self):
        sid='S-1-5-21-1-2-3-1001'
        row=dict(sid=sid,allow=True,rights=2032127,inherit=3,propagate=0)
        self.assertTrue(supervisor.valid_acl(dict(current=sid,rules=[row])))
        for change in ({'sid':'S-1-1-0'},{'inherit':0},{'propagate':1},{'allow':False},{'rights':1}):
            self.assertFalse(supervisor.valid_acl(dict(current=sid,rules=[dict(row,**change)])))
        self.assertFalse(supervisor.valid_acl(dict(current=sid,rules=[])))

if __name__=='__main__':unittest.main(verbosity=2)
