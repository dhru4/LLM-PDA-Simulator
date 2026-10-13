"""Root current-baseline admission for unchanged frozen B1 helper resume."""
import hashlib,json
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator');BASE=ROOT/'docs/qa/evidence/TASK-0032'
HERE=BASE/'qa_cycle_17/browser_residual_v2';PRIOR=BASE/'qa_cycle_17_browser_residual_v1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
freeze_sha='d9a91e6c21effd1d7d97a9be5be767baeb3aefb900afcf05d7548a987530ef82'
recipe_sha='975f7db2820794430ed4a586ecf1f687506c5879e52508352feb4d6212502304'
assert sha(HERE/'freeze.json')==freeze_sha and sha(HERE/'recipe.json')==recipe_sha
freeze=read(HERE/'freeze.json');recipe=read(HERE/'recipe.json')
for p,h in freeze['files'].items():assert sha(HERE/p)==h,p
for p,h in recipe['static_pins'].items():
    path=Path(p);assert sha(path if path.is_absolute() else ROOT/path)==h,p
assert sha(PRIOR/'sealed_hashes.json')=='7e4cf0f0c0836b8150bf50f9bbc6e2f2041b0a3c896f68946af7277543d0dfb0'
previous_files=read(PRIOR/'sealed_hashes.json')
for p,h in previous_files.items():assert sha(PRIOR/p)==h,p
checkpoint=BASE/'implementation/repair_17/placement_batch/checkpoint-after.json'
assert sha(checkpoint)=='a51163da293fae7847bfefaacd70412c87d21327eaab9e970eecdc031e407c80'
source=read(checkpoint)['files']
for p,f in source.items():assert sha(ROOT/p)==f['sha256'],p
gate_sha='ea3f003b3b042c2ba7fd6f42b74fe694fe46b7b56d936e0978d3b456a5b537b3'
assert sha(BASE/'orchestrator/pre_qa_28_placement_batch_ready.json')==gate_sha
package=read(HERE/'package_manifest.json')
for p,h in package['files'].items():assert sha(Path(package['path'])/p)==h,p
profile_root=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit')
for app,expected in [('llmpda.sim.xr','daba7643c0271211a1987e6fd8451e58b8ebce90ab266100b0aa4981d311933a'),('llmpda.sim','7673c04d7f7eaadd8e288c749868dd2f600a69da30fe8bb77a122d71bb643cac')]:
    path=profile_root/app/'0.1/user.config.json';assert sha(path)==expected
    parsed=read(path)
    for key in ('/app/hydra/renderSettings/saveUsdAttributes','/xr/persistence/enabled','/xr/system/openxr/runtime'):
        value=parsed
        for part in key.strip('/').split('/'):value=value.get(part) if isinstance(value,dict) else None
        assert value is None,key
facts=read(PRIOR/'dependency_after.json')['profile']
assert facts['raw_sha256']=='daba7643c0271211a1987e6fd8451e58b8ebce90ab266100b0aa4981d311933a'
assert facts['settings']==recipe['profile_facts']['settings']
assert facts['historical_drift']=='UNKNOWN' and not facts['native_reuse_valid']
old_admission=BASE/'orchestrator/qa17_browser_residual_v2_admission.json'
assert sha(old_admission)=='6b9ca840795a85820a55114a7c01c061f4733da37bf907e68b3fcd06823058fe'
admission=read(old_admission)
admission.update(profile_facts=facts,output='docs/qa/evidence/TASK-0032/qa_cycle_17_browser_residual_v1_resume1',owner_resume='Owner returned and explicitly requests fresh session/text file. Same frozen B1 obligations; no production changes/new cycle/test replay. Fresh manual enrollment after actual readiness. Previously approved restricted temporary D proof transfer remains authorized.',previous_incomplete_seal=sha(PRIOR/'sealed_hashes.json'),helper_changes=0,recipe_changes=0)
admission['independent_review'].update(previous_sealed_files=len(previous_files),v2_delta='None: same immutable16 helpers/86 static pins; new independently checked current-profile admission and unused output only')
assert not (ROOT/admission['output']).exists()
out=BASE/'orchestrator/qa17_browser_residual_resume1_admission.json';assert not out.exists()
out.write_text(json.dumps(admission,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'result':'ADMITTED','receipt':str(out),'sha256':sha(out),'verified':admission['independent_review']}))
