"""QA-only predicate checks against installed public enum source; no Kit launch."""
import ast
import enum
from pathlib import Path
import unittest

PUBLIC=Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/extscache/omni.kit.xr.core-109.1.0+00c488ae.wx64.r.cp312/omni/kit/xr/core/scripts/xr_class_wrappers/xrinputdevice_class_wrapper.py')
scope={'enum':enum}
tree=ast.parse(PUBLIC.read_text())
node=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='XRPoseValidityFlags')
exec(compile(ast.Module(body=[node],type_ignores=[]),str(PUBLIC),'exec'),scope)
tree=ast.parse(Path(__file__).with_name('native_audio.py').read_text())
fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='xr_ready')
exec(compile(ast.Module(body=[fn],type_ignores=[]),'native_audio.py:xr_ready','exec'),scope)
ready=scope['xr_ready'];Flags=scope['XRPoseValidityFlags']

class Readiness(unittest.TestCase):
    def value(self,flags=Flags(196623)):
        return dict(enabled=True,viewport=True,display=True,session_handle=65537,
                    head_validity=flags,adapter=dict(cleanup_error=None,runtime_error=None))
    def test_actual_public_enum(self):
        self.assertIsNot(type(Flags(196623)),int)
        self.assertTrue(ready(self.value()))
    def test_integer_bits_and_missing_bits(self):
        self.assertTrue(ready(self.value(3)))
        for flags in (0,1,2,Flags(1),Flags(2)):
            self.assertFalse(ready(self.value(flags)))
    def test_invalid_types_negative_and_bool(self):
        for flags in (True,False,-1,None,'3',3.0):
            self.assertFalse(ready(self.value(flags)))
    def test_xr_readiness_preserved(self):
        for key,value in (('enabled',False),('viewport',False),('display',False),('session_handle',0),('session_handle',True)):
            sample=self.value();sample[key]=value;self.assertFalse(ready(sample))
    def test_errors_fail_closed(self):
        for key in ('cleanup_error','runtime_error'):
            sample=self.value();sample['adapter'][key]='error';self.assertFalse(ready(sample))

if __name__=='__main__':unittest.main(verbosity=2)
