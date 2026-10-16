"""Root read-only verification of scoped QA stop; no runtime/test replay."""
import hashlib, importlib.util, json, sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[5]; E=ROOT/'docs/qa/evidence/TASK-0032'
OUT=E/'qa_cycle_18_combined_reentry_v3'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
expected={'sealed_hashes.json':'4f7404ea34ac83e38ef75d1b80af22538e1ad079f952157eaaea09e627de1249','report.md':'e1ffa977b429053b1c197f51f276f2020e6e90e519bef970c1cc0a31d353426f','verdict.json':'b6d932659e7178f5d612f3832b3e45b5cdef57af53baaf88df3f65b639b983c1','phase_checkpoint.json':'1892e10c55ffd97e9e906f5d8cc4cf766057db3986fbae9703b96e37e51a233c'}
for p,h in expected.items(): assert sha(OUT/p)==h,p
sealed=read(OUT/'sealed_hashes.json'); assert len(sealed)==113
for p,h in sealed.items(): assert sha(OUT/p)==h,p
H=E/'qa_cycle_18/combined_reentry_v3'
assert sha(H/'freeze.json')=='13205023c9eb99589090004aae9105b0ca79bd65774ad3364a6f479bcbfff5a9'
for p,h in read(H/'freeze.json')['files'].items(): assert sha(H/p)==h,p
before=read(OUT/'dependency_before.json'); after=read(OUT/'dependency_after.json')
assert before['source']==after['source'] and not after['source']['mismatches'] and after['source']['count']==54
for p,h in after['source']['sha256'].items(): assert sha(ROOT/p)==h,p
assert before['static_pins']==after['static_pins'] and len(after['static_pins'])==86
for p,h in after['static_pins'].items():
    path=Path(p); assert sha(path if path.is_absolute() else ROOT/path)==h,p
assert before['profile']['settings']==after['profile']['settings']
profile=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json')
assert sha(profile)==after['profile']['raw_sha256']=='1dc5658208cfe5d425c2c56daad81e35117d5527b4e732a6bcea8b4f819e7f51'
assert sha(profile.parents[2]/'llmpda.sim/0.1/user.config.json')=='7673c04d7f7eaadd8e288c749868dd2f600a69da30fe8bb77a122d71bb643cac'
spec=importlib.util.spec_from_file_location('root_qa18_sources',E/'qa_cycle_17/source_expectations_v17.py')
mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
protected=mod.preservation(); assert not protected['failures']
history=0
for seal in E.rglob('*sealed_hashes.json'):
    if seal.parent==OUT: continue
    for p,h in read(seal).items():
        path=ROOT/p if p.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/p
        assert sha(path)==h,str(path); history+=1
assert history==3779
verdict=read(OUT/'verdict.json'); assert verdict['verdict']=='FAIL' and not verdict['full_task_pass']
assert verdict['native_exit']==verdict['parent_exit']==0 and verdict['trials']==1
assert read(OUT/'supervisor_cleanup.json')['passed'] and read(OUT/'credentials_cleanup.json')['all_absent']
assert not read(OUT/'listeners_after.json') and not (ROOT/'logs/xr-task7-private-enrollment/enrollment-proof.txt').exists()
proof=read(OUT/'running_exit_proof.json')
assert [(r['command'],r['state']) for r in proof['accepted_outcomes']]==[('PREPARE','READY'),('START','RUNNING'),('ABORT','ABORTED')]
assert proof['native_settled']['runtime_state']=='aborted' and not proof['native_settled']['timeline'] and not proof['native_settled']['logger_active']
assert proof['demo_stopped_and_input_removed'] and proof['batch_elapsed_ms']<9000
research=E/'research/reentry_sdk_creation_review_20261011.md'
assert sha(research)=='64ea409235a9a92d3d2ecfa384c0ae3e83de31f728c90ff5e9a994449e9e55ff'
receipt={'status':'HUMAN_REVIEW_REQUIRED','full_task_pass':False,'regular_cycle':17,'increment':0,'sealed_files_verified':113,'prior_sealed_files_verified':history,'source_files_verified':54,'static_pins_verified':86,'helpers_verified':26,'protected':protected,'running_exit':'PASS_CURRENT','reentry':'FAIL/UNKNOWN at sdk_create_session after successful WSS and WebXR session creation','native_exit':0,'parent_exit':0,'remaining':verdict['remaining'],'profile_after':sha(profile),'safe_settings_unchanged':True,'other_profile_drift':'UNKNOWN','production_edits':False,'further_runtime_authorized':False,'git_actions':False,'expected_hashes':expected,'research_proposal':str(research.relative_to(ROOT)),'research_proposal_sha256':sha(research)}
dest=E/'orchestrator/qa18_final_stop_checkpoint_20261011.json'; assert not dest.exists()
dest.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'verified':True,'receipt':str(dest),'sha256':sha(dest),'current_sealed':113,'prior_sealed':history}))
