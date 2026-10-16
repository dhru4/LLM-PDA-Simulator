"""Root independent frozen B1 review; no tests or live actions."""
import hashlib,json
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator');BASE=ROOT/'docs/qa/evidence/TASK-0032'
HERE=BASE/'qa_cycle_17/browser_residual_v2';OLD=HERE.with_name('browser_residual_v1')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
freeze_sha='d9a91e6c21effd1d7d97a9be5be767baeb3aefb900afcf05d7548a987530ef82'
recipe_sha='975f7db2820794430ed4a586ecf1f687506c5879e52508352feb4d6212502304'
assert sha(HERE/'freeze.json')==freeze_sha and sha(HERE/'recipe.json')==recipe_sha
assert sha(OLD/'freeze.json')=='f5da20d8fdb8c4eb195ea2b1f5ab31c58c36e42e09872b66c83b24019bc17759'
assert sha(OLD/'recipe.json')=='063439a172b895ba0f376c01e48374d08d4d8c0a152840124786dc1d1974e455'
freeze=read(HERE/'freeze.json');recipe=read(HERE/'recipe.json');old=read(OLD/'recipe.json')
old['bounds']['snapshots']=14
assert old==recipe
for p,h in freeze['files'].items():
    assert sha(HERE/p)==h,p
    if p!='recipe.json':assert sha(HERE/p)==sha(OLD/p),p
for p,h in recipe['static_pins'].items():
    path=Path(p);assert sha(path if path.is_absolute() else ROOT/path)==h,p
checkpoint=BASE/'implementation/repair_17/placement_batch/checkpoint-after.json'
assert sha(checkpoint)=='a51163da293fae7847bfefaacd70412c87d21327eaab9e970eecdc031e407c80'
source=read(checkpoint)['files']
for p,f in source.items():assert sha(ROOT/p)==f['sha256'],p
gate_sha='ea3f003b3b042c2ba7fd6f42b74fe694fe46b7b56d936e0978d3b456a5b537b3'
assert sha(BASE/'orchestrator/pre_qa_28_placement_batch_ready.json')==gate_sha
package=read(HERE/'package_manifest.json')
for p,h in package['files'].items():assert sha(Path(package['path'])/p)==h,p
profile_root=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit')
for app,expected in [('llmpda.sim.xr','69fb67e5e4e0dd40e00d144d37c6792937c835944f359e1ada9144c56e89e332'),('llmpda.sim','7673c04d7f7eaadd8e288c749868dd2f600a69da30fe8bb77a122d71bb643cac')]:
    path=profile_root/app/'0.1/user.config.json';assert sha(path)==expected
    parsed=read(path)
    for key in ('/app/hydra/renderSettings/saveUsdAttributes','/xr/persistence/enabled','/xr/system/openxr/runtime'):
        value=parsed
        for part in key.strip('/').split('/'):value=value.get(part) if isinstance(value,dict) else None
        assert value is None,key
assert recipe['profile_facts']['raw_sha256']=='69fb67e5e4e0dd40e00d144d37c6792937c835944f359e1ada9144c56e89e332'
assert not (ROOT/recipe['proposed_output']).exists()
admission={
 'schema':'task32_root_B1_runtime_admission_v1','task':'XR Integration Task7 / TASK-0032','date':'2026-10-10',
 'runtime_authorized':True,'helper_freeze_sha256':freeze_sha,'recipe_sha256':recipe_sha,
 'profile_facts':recipe['profile_facts'],'source_checkpoint_sha256':sha(checkpoint),'pre_qa_ready_sha256':gate_sha,
 'original_anchor_canonical_sha256':'5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a',
 'warning_anchor_canonical_sha256':'62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18',
 'independent_review':{'helper_files':len(freeze['files']),'static_pins':len(recipe['static_pins']),'source_files':len(source),'renderer_files':len(package['files']),'profiles':2,'mismatches':0,'v2_delta':'Only recipe snapshots13 to14; remaining15 frozen files identical'},
 'scope':recipe['scope_rows'],'bounds':recipe['bounds'],'browser_steps_sha256':sha(HERE/'browser_steps.md'),
 'authority':'Owner latest: finish only remaining frozen audit/participant confirmation and EXIT/loss reconnect/security confidence. Two no_warning trials justified by distinct runningEXIT exactlyoneABORT and completedEXIT noABORT. Stopped cancellation/sessioninvalidateloss/reconnect, three actualbrowsermedia generations; final publicnativeprofileloss safehandling/cleanup only, no nativeprofilerecovery claim.',
 'rules':'Production UI ordinary headlook/simulated hand pinch, no hiddenappcalls/fakeWebXRevents or secret entryautomation. Manual freshenrollment afteractual readiness; existing approved privateprooftransfer only. Zero warning/audio/quality/renewal/desktop/protocol replay. Stopfirstactualproductfailure; preserve tool/fixture timing error without newproductioncycle. Exact cleanup/naturalexit and immutableevidence mandatory.',
 'reuse':'QA independently validates frozenauthority, Gate28/currentfingerprints, applicable eligibleproofs and accepted fullinstalledinventory beforecredentials. Finalsecurity/confidence is exact evidenceunion, no blanketPASS/requirementwaiver.',
 'counter':{'regular_production_repairs':16,'increment':0},'output':recipe['proposed_output'],
 'full_task_pass':False,'git_actions_authorized':False
}
out=BASE/'orchestrator/qa17_browser_residual_v2_admission.json';assert not out.exists()
out.write_text(json.dumps(admission,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'result':'ADMITTED','receipt':str(out),'sha256':sha(out),'verified':admission['independent_review']}))
