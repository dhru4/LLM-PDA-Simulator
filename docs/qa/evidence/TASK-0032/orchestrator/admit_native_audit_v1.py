"""Root independent immutable helper/source check and mode-specific admission."""
import argparse, hashlib, json
from pathlib import Path
ROOT = Path('D:/ov/LLM-PDA-Simulator')
BASE = ROOT/'docs/qa/evidence/TASK-0032'
HERE = BASE/'qa_cycle_17/native_audit_v1'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
mode = argparse.ArgumentParser()
mode.add_argument('--mode', choices=('pre','post'), required=True)
args = mode.parse_args()
freeze_sha = '70582c03e73a7c79b6b72efae866713d1ca5f20e348b961706a084a55134b180'
recipe_sha = 'd76c2264ce9254c6b528b3c8ac91772d2bf6b970e922591e0a5434bd232d1025'
assert sha(HERE/'freeze.json') == freeze_sha
assert sha(HERE/'recipe.json') == recipe_sha
freeze, recipe = read(HERE/'freeze.json'), read(HERE/'recipe.json')
for p,h in freeze['files'].items(): assert sha(HERE/p) == h, p
for p,h in recipe['static_pins'].items():
    path = Path(p)
    assert sha(path if path.is_absolute() else ROOT/path) == h, p
checkpoint = BASE/'implementation/repair_17/placement_batch/checkpoint-after.json'
assert sha(checkpoint) == 'a51163da293fae7847bfefaacd70412c87d21327eaab9e970eecdc031e407c80'
assert recipe['source_checkpoint_sha256'] == sha(checkpoint)
source = read(checkpoint)['files']
for p,f in source.items(): assert sha(ROOT/p) == f['sha256'], p
gate = BASE/'orchestrator/pre_qa_28_placement_batch_ready.json'
gate_sha = 'ea3f003b3b042c2ba7fd6f42b74fe694fe46b7b56d936e0978d3b456a5b537b3'
assert sha(gate) == gate_sha
facts = {}
for name,app in (('xr','llmpda.sim.xr'),('desktop','llmpda.sim')):
    path = Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit')/app/'0.1/user.config.json'
    parsed = read(path)
    settings = {}
    for key in recipe['initial_profile_facts'][name]['allowlisted_settings']:
        value = parsed
        for part in key.strip('/').split('/'): value = value.get(part) if isinstance(value,dict) else None
        assert value is None, key
        settings[key] = {'present':False,'value':None,'valid_type':True}
    facts[name] = {'raw_sha256':sha(path),'allowlisted_settings':settings,'unrecorded_semantic_drift':'UNKNOWN','profile_exclusions':[]}
if args.mode == 'pre': assert facts == recipe['initial_profile_facts']
else:
    predecessor = BASE/'qa_cycle_17_native_audit_pre_v1/profiles_after.json'
    assert predecessor.exists() and read(predecessor) == facts
admission = {
    'schema':'task32_root_runtime_admission_v1', 'task':'TASK-0032 / XR Integration Task7',
    'date':'2026-10-10', 'runtime_authorized':True, 'mode':args.mode,
    'helper_freeze_sha256':freeze_sha,'recipe_sha256':recipe_sha,'profile_facts':facts,
    'source_checkpoint_sha256':sha(checkpoint),'pre_qa_ready_sha256':gate_sha,
    'original_anchor_canonical_sha256':'5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a',
    'warning_anchor_canonical_sha256':'62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18',
    'independent_review':{'freeze_files':len(freeze['files']),'static_pins':len(recipe['static_pins']),'source_files':len(source),'profiles':2,'mismatches':0},
    'scope':recipe[args.mode],'bounds':recipe['bounds'],
    'owner_authority':'Continue existing required acceptance after completed implementation batch. Exactly one zero-trial separately labelled public QA owner PREPARE fault for this mode; actual service, real verified TLS and real fsync except controlled injected failure. No warning/audio/renderer replay, world trial, private marker manipulation, production edits or broad rerun.',
    'truth':'Expected failed journal/quarantine is not clean shutdown or in-process recovery; owned handles must release. Public core replacement only in post mode. No START-specific fault claim.',
    'counter':{'regular_production_repairs':16,'increment':0},
    'reuse':'Gate28/source exact; QA independently rechecks offline eligibility and full accepted application inventory before credentials.',
    'full_task_pass':False,'git_actions_authorized':False
}
out = BASE/f'orchestrator/qa17_native_audit_{args.mode}_v1_admission.json'
assert not out.exists()
out.write_text(json.dumps(admission,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'result':'ADMITTED','mode':args.mode,'receipt':str(out),'sha256':sha(out),'verified':admission['independent_review']}))
