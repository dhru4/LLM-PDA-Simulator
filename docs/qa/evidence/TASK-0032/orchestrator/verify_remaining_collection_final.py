"""Root final preservation/confidence review only; no tests/runtime/research."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5];E=ROOT/'docs/qa/evidence/TASK-0032'
O=E/'qa_cycle_18_remaining_error_collection_v1';H=E/'qa_cycle_18/remaining_error_collection_v1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
pins={'sealed_hashes.json':'ff4b37c36f824bb253eccab661ddbf79c8771f2426dbccaf8d9373efd104d234','report.md':'3b298fce707f75efdbf109759ff4b1ba872aaedd0484786384e8c121ef15bb44','verdict.json':'44837d9953d3b9f9b95ffb897c8b4aaadca28bdafed5e9b0cfe4056716d4d234','phase_checkpoint_final.json':'5aff28f6e5dbbacde4dade93ece82a4e66604e9a3ad9bd1b9635d877818d83f0','final_comparison.json':'8750e079076db2feb2d65ab4b2ae75c1e285879cb1d50dda4db67bc05ded5f64','final_reconciliation.json':'e1802e5aefd23c7b67c1521bedd18ad290701beeb31e4f9ed263410ceb7ac2fa'}
for name,digest in pins.items():assert sha(O/name)==digest,name
assert len(read(O/'sealed_hashes.json'))==139
count=0
for seal in E.rglob('*sealed_hashes.json'):
    for name,digest in read(seal).items():
        path=ROOT/name if name.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/name
        assert sha(path)==digest,str(path);count+=1
assert count==4401,count
source=E/'implementation/repair_17/deleted_program_restore/checkpoint-after.json'
assert sha(source)=='a0417150e0983d2f30ee21818a2bedec20ea23b06d2025a456045bf99f15b10e'
assert len(read(source)['files'])==54
for name,facts in read(source)['files'].items():assert sha(ROOT/name)==facts['sha256'],name
assert sha(H/'freeze.json')=='b93d1c92f267f754a02525e2dd04115a5bbb0a6c62ad25b8c8abba1dff7e5321'
helpers=read(H/'freeze.json')['files'];assert len(helpers)==24
for name,digest in helpers.items():assert sha(H/name)==digest,name
before=read(O/'dependency_before.json');after=read(O/'dependency_after.json')
assert before['source']==after['source'] and before['static_pins']==after['static_pins'] and len(after['static_pins'])==93
for name,digest in after['static_pins'].items():assert sha(Path(name) if Path(name).is_absolute() else ROOT/name)==digest,name
assert after['profile']['raw_sha256']=='653ad00d7ac13cfda50b25f13b3f9160b18bb618970dfa6ed677eb6255733177'
assert all(not facts['present'] for facts in after['profile']['settings'].values())
reconciliation=read(O/'final_reconciliation.json')
for row in reconciliation['references'].values():assert sha(ROOT/row['path'])==row['sha256'],row['path']
assert {row['id'] for row in reconciliation['remaining_actual_error_set']}=={'GEN2_CONFIRM_FOCUS'}
assert not reconciliation['new_independent_product_errors_observed']
verdict=read(O/'verdict.json');assert verdict['verdict']=='FAIL' and verdict['classification']=='UNKNOWN'
assert verdict['scoped_remaining_collection']==verdict['COMPLETE_reentry']==verdict['stopped_profile_loss']=='PASS'
assert verdict['native_exit']==verdict['parent_exit']==0 and verdict['trials']==1
assert read(O/'supervisor_cleanup.json')['passed'] and not read(O/'supervisor_cleanup.json')['errors']
assert read(O/'credentials_cleanup.json')['all_absent'] and read(O/'credentials_cleanup.json')['persistent_TLS_untouched']
native=read(O/'native_checks.json');assert len(native)==58 and all(row['passed'] for row in native)
quality=read(O/'observer_quality.json');assert quality['sample_count']==quality['written_samples']==1298
assert not quality['failed'] and not quality['sample_overflow']
phase=read(O/'phase_final.json');assert phase['phase']=='loss' and phase['trials']==1 and phase['loss_used']
private=Path('C:/Users/Dhru/AppData/Local/LLMPDA/XR-Task7')
assert all(not(private/name).exists() for name in ('interface.json','control.json','enrollment-proof.txt'))
assert not(ROOT/'logs/xr-task7-private-enrollment/enrollment-proof.txt').exists()
receipt={'schema':'task32_root_remaining_collection_final','date':'2026-10-11','status':'HUMAN_REVIEW_REQUIRED','pins':pins,'verified':{'current_sealed':139,'prior_sealed':4262,'all_sealed':count,'source':54,'static':93,'helper':24,'native_assertions':58,'samples':1298,'owned_cleanup':'PASS'},'verdict':verdict,'profile_after':after['profile'],'regular_cycle':17,'increment':0,'full_task_pass':False,'git_actions':False,'research_dispatched':False,'owner_steering':'First report proposed complete next cycle and remaining acceptance tests, before Research; stop for owner review/authorization. Preserve postreentry acquisition failure OPEN and all eligible passes.'}
destination=E/'orchestrator/qa18_remaining_collection_final_review.json';assert not destination.exists()
destination.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'path':str(destination),'sha256':sha(destination),'sealed_entries':count}))
