"""Root independent file/profile verification and narrowly scoped admission."""
import hashlib,json
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator')
BASE=ROOT/'docs/qa/evidence/TASK-0032'
HERE=BASE/'qa_cycle_17/native_security_v1'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
freeze_sha='921d844651dd3e9ee5f64fe6bce0807107a4bda6af745e8f82be361717682b1f'
recipe_sha='1f3a6c1882087ee98b5a0a1cbbfb250e67affe533b79ce05890dc6797d105e57'
assert sha(HERE/'freeze.json')==freeze_sha
assert sha(HERE/'recipe.json')==recipe_sha
freeze=read(HERE/'freeze.json');recipe=read(HERE/'recipe.json')
for p,h in freeze['files'].items(): assert sha(HERE/p)==h,p
for p,h in recipe['static_pins'].items():
    path=Path(p);assert sha(path if path.is_absolute() else ROOT/path)==h,p
checkpoint=BASE/'implementation/repair_17/placement_batch/checkpoint-after.json'
assert sha(checkpoint)==recipe['source_checkpoint_sha256']
source=read(checkpoint)['files']
for p,f in source.items(): assert sha(ROOT/p)==f['sha256'],p
gate=BASE/'orchestrator/pre_qa_28_placement_batch_ready.json'
gate_sha='ea3f003b3b042c2ba7fd6f42b74fe694fe46b7b56d936e0978d3b456a5b537b3'
assert sha(gate)==gate_sha
for name in ('xr','desktop'):
    app='llmpda.sim.xr' if name=='xr' else 'llmpda.sim'
    path=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit')/app/'0.1/user.config.json'
    facts=recipe['profile_facts'][name];assert sha(path)==facts['raw_sha256']
    parsed=read(path)
    for key,fact in facts['allowlisted_settings'].items():
        value=parsed
        for part in key.strip('/').split('/'): value=value.get(part) if isinstance(value,dict) else None
        assert value is None and fact=={'present':False,'value':None,'valid_type':True},key
admission={'schema':'task32_root_runtime_admission_v1','task':'TASK-0032 / XR Integration Task7','date':'2026-10-10','runtime_authorized':True,'helper_freeze_sha256':freeze_sha,'recipe_sha256':recipe_sha,'profile_facts':recipe['profile_facts'],'source_checkpoint_sha256':recipe['source_checkpoint_sha256'],'pre_qa_ready_sha256':gate_sha,'original_anchor_canonical_sha256':'5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a','warning_anchor_canonical_sha256':'62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18','independent_review':{'freeze_files':len(freeze['files']),'static_pins':len(recipe['static_pins']),'source_files':len(source),'profiles':2,'mismatches':0},'scope':recipe['cases'],'bounds':recipe['bounds'],'owner_authority':'Continue already-defined remaining acceptance; no warning/audio replay or speculative renderer changes. Zero trials/world commands. Exactly one WSS forbidden-event negative interval with two local positive controls, stage/service retirement/replacement and three managed gateway ownership/reconnect cycles only. WSS boundary only; no vendor-media-relay claim. No production edits.','counter':{'regular_production_repairs':16,'increment':0},'reuse':'Gate28/source and eligible sealed offline evidence unchanged. No broad rerun.','full_task_pass':False,'git_actions_authorized':False}
out=BASE/'orchestrator/qa17_native_security_v1_admission.json'
assert not out.exists()
out.write_text(json.dumps(admission,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'result':'ADMITTED','receipt':str(out),'sha256':sha(out),'verified':admission['independent_review']}))
