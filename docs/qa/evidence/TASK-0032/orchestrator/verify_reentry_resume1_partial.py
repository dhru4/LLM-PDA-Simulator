"""Root preservation review of partial QA; no tests/runtime or cause investigation."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[5]
E=ROOT/'docs/qa/evidence/TASK-0032'
O=E/'qa_cycle_18_deleted_program_reentry_v1_resume1'
H=E/'qa_cycle_18/deleted_program_reentry_resume1_v1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
pins={'sealed_hashes.json':'15c2308a407ff9b1af1d8b4e7dd99de66d3c605ec99247fcb51a9f3843355de6','report.md':'4b3b156e5f06042ec8fd24ca08638bdfc4379937fa15431b9e66ee180584a8ac','verdict.json':'47897fbea03716276e8e453d6649e9948d7b030afd3c824bdbb4d4d8909cf3a9','phase_checkpoint_final.json':'07437c3a9f740b26ebeb76f52c61fc6a46af672bdd6237bdc78a98f1e3a29385','final_comparison.json':'6d3f75d0ffe71ebfbdcc26315dd6db91b2b755fbd87bd2f478e7c4d2e70e2240'}
for name,digest in pins.items():assert sha(O/name)==digest,name
assert len(read(O/'sealed_hashes.json'))==123
count=0
for seal in E.rglob('*sealed_hashes.json'):
    for name,digest in read(seal).items():
        path=ROOT/name if name.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/name
        assert sha(path)==digest,str(path)
        count+=1
assert count==4262,count
source=E/'implementation/repair_17/deleted_program_restore/checkpoint-after.json'
assert sha(source)=='a0417150e0983d2f30ee21818a2bedec20ea23b06d2025a456045bf99f15b10e'
assert len(read(source)['files'])==54
for name,facts in read(source)['files'].items():assert sha(ROOT/name)==facts['sha256'],name
assert sha(H/'freeze.json')=='dacc4fc2712d2cc89633c2147d1faced69407276eaa42df8e7eabf7fec6dc7c1'
helpers=read(H/'freeze.json')['files'];assert len(helpers)==25
for name,digest in helpers.items():assert sha(H/name)==digest,name
before=read(O/'dependency_before.json');after=read(O/'dependency_after.json')
assert before['source']==after['source'] and before['static_pins']==after['static_pins']
assert len(after['static_pins'])==93
for name,digest in after['static_pins'].items():assert sha(Path(name) if Path(name).is_absolute() else ROOT/name)==digest,name
assert after['profile']['raw_sha256']=='8946ee47d7f5758bc45a9d88009c0fe4af182a8a676c15fe6f29789bebe02aac'
assert all(not facts['present'] for facts in after['profile']['settings'].values())
verdict=read(O/'verdict.json')
assert verdict['classification']=='UNKNOWN' and verdict['production_cause']=='NOT_ESTABLISHED'
assert verdict['running_EXIT']==verdict['ABORTED_second_generation_media']=='PASS'
assert verdict['trials']==1 and verdict['Connect']==verdict['EnterXR']==2
assert verdict['native_exit']==verdict['parent_exit']==0
assert read(O/'supervisor_cleanup.json')['passed'] and not read(O/'supervisor_cleanup.json')['errors']
assert read(O/'credentials_cleanup.json')['all_absent'] and read(O/'credentials_cleanup.json')['persistent_TLS_untouched']
native=read(O/'native_checks.json');assert len(native)==44 and all(row['passed'] for row in native)
quality=read(O/'observer_quality.json');assert quality['sample_count']==quality['written_samples']==1089
assert not quality['failed'] and not quality['sample_overflow']
private=Path('C:/Users/Dhru/AppData/Local/LLMPDA/XR-Task7')
assert all(not(private/name).exists() for name in ('interface.json','control.json','enrollment-proof.txt'))
assert not(ROOT/'logs/xr-task7-private-enrollment/enrollment-proof.txt').exists()
receipt={'schema':'task32_root_reentry_resume1_partial_review','date':'2026-10-11','pins':pins,'verified':{'current_sealed':123,'prior_sealed':4139,'all_sealed':count,'source':54,'static':93,'helper':25,'native_assertions':44,'samples':1089,'owned_cleanup':'PASS'},'verdict':verdict,'profile_after':after['profile'],'owner_steering':'Preserve failure and collect remaining frozen checks before researching actual errors together. No repair/research now. Fresh runtime requires explicit scoped admission/manual enrollment; current input failure stays OPEN.','regular_cycle':17,'increment':0,'full_task_pass':False,'git_actions':False}
destination=E/'orchestrator/qa18_reentry_resume1_partial_review.json';assert not destination.exists()
destination.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'path':str(destination),'sha256':sha(destination),'sealed_entries':count}))
