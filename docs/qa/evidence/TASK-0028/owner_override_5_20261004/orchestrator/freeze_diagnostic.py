"""Root-only diagnostic admission, after explicit source review; no native execution."""
import copy
import hashlib
import json
import stat
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT=Path('D:/ov/LLM-PDA-Simulator')
OUT=Path(__file__).resolve().parent
CYCLE=OUT.parent
EXTERNAL=Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3')
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def rel(p): return Path(p).relative_to(ROOT).as_posix()

assert len(sys.argv)==3, 'Supply exact reviewed proposal file and its independently observed SHA'
proposal_path=Path(sys.argv[1]).resolve()
assert proposal_path.is_relative_to(CYCLE/'qa')
assert sha(proposal_path)==sys.argv[2]
proposal=load(proposal_path)
checks={}
pins=proposal['helper_sha256']
for path,expected in pins.items():
    p=(ROOT/path).resolve()
    assert p.is_relative_to(CYCLE/'qa'), path
    assert sha(p)==expected, path
    if p.suffix=='.py': compile(p.read_text(encoding='utf-8-sig'),str(p),'exec')
checks['reviewed_helper_hashes_and_compile']=True
fixture_path=ROOT/proposal['fixture_path']
fixture=load(fixture_path)
base_path=ROOT/'scenarios/ego_automation_test.json'
assert sha(base_path)=='bc06977f2f2dcff1609f5a0fb318484f0161fa0aad4e07b80bce97de404f1af8'
expected=copy.deepcopy(load(base_path))
expected['scenario_name']='TASK0028_QA_DIAGNOSTIC_EARLY_TOR_3S'
expected['events']=[
    {'id':'diagnostic_early_tor','enabled':True,'trigger':{'type':'time','value':3.0},'action':{'type':'tor','release_automation':True}},
    {'id':'diagnostic_end','enabled':True,'trigger':{'type':'after_event','event_id':'diagnostic_early_tor','value':8.0},'action':{'type':'end_trial','stop_timeline':True}},
]
assert fixture==expected and sha(fixture_path)==proposal['fixture_sha256']
checks['exact_diagnostic_fixture_only_authorized_delta']=True
condition_sha256={
 'conditions/fixed_visual_only.json':'6bc38a3f67e337cd6a0f1cf726d154170497a4d1b01e42f969e8227833a7cb94',
 'conditions/fixed_audio_only.json':'e4437f83d306eb88d5828070f41462e19e340cd42303caf45ede60717321bce1',
 'conditions/fixed_visual_audio.json':'963a8da7eeca03552bc43e226a00e6a50dec8bc58143f269531266168174c428',
 'conditions/no_warning_control.json':'69077a68268736516ee488bef570c0d6d09c2993aa528c605d33215be1272089',
}
assert all(sha(ROOT/p)==h for p,h in condition_sha256.items())
checks['four_saved_conditions_unchanged']=True
candidate={row['path']:row['sha256'] for row in load(CYCLE/'source_before.json')}
assert all(sha(ROOT/p)==h for p,h in candidate.items())
checks['current_candidate_unchanged']=True
reuse_path=OUT/'readiness_reuse.json';reuse=load(reuse_path)
assert reuse['disposition']=='PASS_REUSED' and all(reuse['checks'].values())
gate=Path(reuse['prior_gate_path'])
assert sha(gate)=='fe4e460869775e0734b70b7bbcb8eae9e3677adfacac0e7e79a4888cd0e133a9'
checks['production_PRE_QA_READY_reused']=True
authority=dict(schema='task3_early_tor_override5_authority_v1',task_id='TASK-0028',
    owner_authorization_path=rel(OUT/'owner_authorization.md'),owner_authorization_sha256=sha(OUT/'owner_authorization.md'),
    design_path=rel(CYCLE/'research/early-tor-native-hmi-design-r1.md'),design_sha256='6d19e285434171144751fac155efde754834cc91313f75949de573f26c2324d6',
    proposal_path=rel(proposal_path),proposal_sha256=sha(proposal_path),helper_sha256=pins,
    candidate_sha256=candidate,condition_sha256=condition_sha256,fixture_path=proposal['fixture_path'],fixture_sha256=sha(fixture_path),
    prior_gate_path=rel(gate),prior_gate_sha256=sha(gate),
    expected_anchor_digest='b19fe0e63edaca6003efb54014500da2532fca93b5db24358558c02fee920533',
    readiness_reuse_path=rel(reuse_path),readiness_reuse_sha256=sha(reuse_path),
    cases=['fixed_visual_only','fixed_audio_only','fixed_visual_audio','no_warning_control'],
    bounds=dict(TOR_s=3.0,end_after_TOR_s=8.0,trial_sim_ceiling_s=20,trial_wall_ceiling_s=120,total_wall_ceiling_s=300,shutdown_s=30),
    result='READY_FOR_FOCUSED_QA',production_readiness='PASS_REUSED',
    scope='Only native early-TOR/HMI diagnostic and normal cleanup; no production or protected-scenario change, no broad regression replay, no manual input, no new cycle.',
    checks=checks,utc=datetime.now(timezone.utc).isoformat())
authority['design_sha256']=sha(ROOT/authority['design_path'])
assert authority['design_sha256']=='6d19e285434171144751fac155efde754834cc91313f75949de573f26c2324d6'
authority.update(case_indices=[0,1,2,3],prepared_files={Path(p).name:h for p,h in pins.items()},
    production_anchor_canonical=authority['expected_anchor_digest'],
    production_gate_sha256=authority['prior_gate_sha256'],source_pins=candidate)
assert len(authority['prepared_files'])==len(pins), 'Duplicate basenames are not admitted'
target=OUT/'diagnostic_authority.json'
anchor=EXTERNAL/'xr-task-03-early-tor-override5-diagnostic-authority.json'
assert not target.exists() and not anchor.exists()
raw=json.dumps(authority,indent=2)+'\n'
target.write_text(raw,encoding='utf-8');anchor.write_text(raw,encoding='utf-8');anchor.chmod(stat.S_IREAD)
receipt=dict(result=authority['result'],production_readiness=authority['production_readiness'],
    authority_path=str(target),external_readonly_authority=str(anchor),authority_sha256=sha(target),checks=checks)
(OUT/'diagnostic_admission.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps(receipt,indent=2))
