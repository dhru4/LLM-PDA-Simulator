"""Independent read-only verification of sealed stop facts; no runtime/test replay."""
import hashlib, json, subprocess
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator'); BASE=ROOT/'docs/qa/evidence/TASK-0032'
OUT=BASE/'qa_cycle_17_browser_residual_v1_resume2'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
expected={'sealed_hashes.json':'54a83e1dd5d5fa0cd5b6931cf3bfe13ed03ef6a819ef6ac6373cc4df44cefd57','report.md':'63965d7fd3f7d848ccffd6dd8ac17f74f79977eed12bf9fcb7c21e6d28d00e87','verdict.json':'42344d9ade27a2d39d4b8bc452e59f6bf0a10e30c63f363c41c5ffd36c54a553','phase_checkpoint.json':'a642ade1b50514f78a473d3ed752e69856cf16724594422e0f52ae722e040e2b','final_reconciliation.json':'e92a9cd662c28c83fdb9874bfa4c0c1fc6c603c8a81e44a47b8de3c1636baeb7'}
for name,h in expected.items(): assert sha(OUT/name)==h,name
sealed=read(OUT/'sealed_hashes.json')
assert len(sealed)==162
for name,h in sealed.items(): assert sha(OUT/name)==h,name
checkpoint=BASE/'implementation/repair_17/placement_batch/checkpoint-after.json'
assert sha(checkpoint)=='a51163da293fae7847bfefaacd70412c87d21327eaab9e970eecdc031e407c80'
for name,facts in read(checkpoint)['files'].items(): assert sha(ROOT/name)==facts['sha256'],name
HERE=BASE/'qa_cycle_17/browser_residual_v2'
assert sha(HERE/'freeze.json')=='d9a91e6c21effd1d7d97a9be5be767baeb3aefb900afcf05d7548a987530ef82'
for name,h in read(HERE/'freeze.json')['files'].items(): assert sha(HERE/name)==h,name
for name,h in read(HERE/'recipe.json')['static_pins'].items():
    path=Path(name); assert sha(path if path.is_absolute() else ROOT/path)==h,name
for label,ref in read(OUT/'final_reconciliation.json')['references'].items():
    assert sha(ROOT/ref['path'])==ref['sha256'],label
verdict=read(OUT/'verdict.json')
assert verdict['verdict']=='FAIL' and not verdict['full_task_pass']
assert verdict['native_exit']==0 and verdict['parent_exit']==1 and verdict['trials']==1
assert not verdict['new_observed_failure']['same_native_crash']
assert read(OUT/'credentials_cleanup.json')['all_absent']
assert not (ROOT/'logs/xr-task7-private-enrollment/enrollment-proof.txt').exists()
branch=subprocess.check_output(['git','rev-parse','--abbrev-ref','HEAD'],cwd=ROOT,text=True).strip()
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
assert branch=='xr/task-07-participant-interface' and head=='a5d47674615134e88d353cd743f41386b336b79d'
profile=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json')
assert sha(profile)=='d7e2cacd26c94bbbf46b9e8a126f382762030664b0dd2297e90d2632c67eb927'
receipt={'status':'HUMAN_REVIEW_REQUIRED','full_task_pass':False,'sealed_files_verified':len(sealed),'source_files_verified':54,'static_pins_verified':86,'helpers_verified':16,'reference_hashes_verified':True,'branch':branch,'head':head,'no_repeated_crash':True,'production_repair_count':16,'increment':0,'further_runtime_authorized':False,'git_actions':False,'expected_hashes':expected,'proposal':'docs/qa/evidence/TASK-0032/orchestrator/resume2_proposed_remaining_plan_20261010.md'}
dest=BASE/'orchestrator/resume2_final_stop_checkpoint_20261010.json'
assert not dest.exists()
dest.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'verified':True,'files':len(sealed),'receipt':str(dest),'sha256':sha(dest)}))
