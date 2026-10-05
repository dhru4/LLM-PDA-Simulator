"""Isolated QA string-comparison checks; no native imports or test-suite run."""
from pathlib import Path
import ast,re,json,hashlib
HERE=Path(__file__).resolve().parent;ROOT=Path('D:/ov/LLM-PDA-Simulator')
p=HERE/'desktop_smoke_probe_owner_r4.py';tree=ast.parse(p.read_text(encoding='utf-8'))
fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='comparison_copy')
module=ast.Module(body=[fn],type_ignores=[]);namespace={'re':re}
exec(compile(module,str(p),'exec'),namespace)
compare=namespace['comparison_copy'];text=(ROOT/'scenes/highway_v4_physics.usda').read_text()
resized=text.replace('uniform int2 resolution = (1378, 720)','uniform int2 resolution = (949, 577)')
assert text!=resized and compare(text)==compare(resized)
assert compare(text)!=compare(resized.replace('bool omni:rtx:scene:hydra:mdlMaterialWarmup = 1','bool omni:rtx:scene:hydra:mdlMaterialWarmup = 0'))
assert compare(text)!=compare(resized+'\n# different other root byte\n')
facts={'status':'PASS_METHOD_ONLY','positive':'Exact one desktop presentation value change compares equivalent','negative':['Another render attribute differs','Any additional root byte differs'],'source_or_native_writes':False,'helper_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'wrapper_sha256':hashlib.sha256((HERE/'run_desktop_smoke_owner_r7.py').read_bytes()).hexdigest()}
(HERE/'owner_probe_method_preflight.json').write_text(json.dumps(facts,indent=2),encoding='utf-8');print(json.dumps(facts))
