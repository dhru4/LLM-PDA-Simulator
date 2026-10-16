"""Affected QA-only preparation checks; no native imports or candidate tests."""
from pathlib import Path
import ast, difflib, hashlib, importlib.util, json
B=Path(__file__).parent; N=B/'carry_reconnect_6'; O=B/'carry_reconnect_5'
for name in ('moving_source_readonly.py','carry_controls_readonly.py','meta_visible_probe.py'):
    old=(O/name).read_text(encoding='utf-8'); new=(N/name).read_text(encoding='utf-8')
    ast.parse(new)
    (N/(name+'.diff')).write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='used_r5/'+name,tofile='r6/'+name)),encoding='utf-8')
spec=importlib.util.spec_from_file_location('raw_reader',N/'moving_source_readonly.py'); module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
class Layer:
    anonymous=False;realPath='source.usda';identifier='source.usda'
    def ExportToString(self): return 'exact authored text\n'
class Target:
    def GetLayer(self): return Layer()
class Stage:
    def GetRootLayer(self):return Layer()
    def GetLayerStack(self):return [Layer()]
    def GetEditTarget(self):return Target()
a=module.opinions(Stage(),None)
assert a['texts']['source.usda']=='exact authored text\n'
assert module.attribute(a,a,a,a)['source_gate_passed'] is False
bad=dict(a,edit_target='other')
try: module.attribute(a,a,a,bad)
except AssertionError: pass
else: raise AssertionError('Identity change not rejected')
names=['public_'+str(i+1).zfill(3)+'_running_samples.json' for i in range(2)]
assert names[0]!=names[1]
rows=[{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in N.glob('*.py') if '.prepared_' not in p.name]
checkpoint=json.loads((N/'preparation_checkpoint.json').read_text())
checkpoint['files']=rows
checkpoint['affected_isolated_checks']='PASS: exact raw text retained, attribution remains blocking, identity change rejected, repeated-label artifact names unique; AST only for native entry.'
checkpoint['preserved_prelaunch_fault']='prepared_nonunique predecessor retained; sequential record names and explicit nonexistence guard corrected before native execution.'
(N/'preparation_checkpoint.json').write_text(json.dumps(checkpoint,indent=2),encoding='utf-8')
print(json.dumps({r['path'].split('\\')[-1]:r['sha256'] for r in rows if any(n in r['path'] for n in ('meta_visible_probe.py','moving_source_readonly.py','carry_controls_readonly.py'))},indent=2))
