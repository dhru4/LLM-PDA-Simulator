import json,sys,hashlib,importlib.util
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path('D:/ov/LLM-PDA-Simulator');OUT=Path(__file__).resolve().parent;RUN=OUT/'live_02'
sys.path.insert(0,str(ROOT));from tools.qa import qa_harness as q
spec=importlib.util.spec_from_file_location('qa_final_util',OUT/'live_01/prepare.py');util=importlib.util.module_from_spec(spec);spec.loader.exec_module(util)
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(n,v):(OUT/n).write_text(json.dumps(v,indent=2)+'\n')
assert not (OUT/'phase_checkpoint_resume_final.json').exists()
source=util.old.snapshot();assert not source['mismatches'];save('source_final.json',source)
preserve=util.old.preservation();assert not preserve['failures'];save('preservation_final.json',preserve)
history={}
for cycle in (0,1,2):
    base=OUT.parent/f'qa_cycle_{cycle}';seal=read(base/'sealed_hashes.json');bad=[p for p,h in seal.items() if sha(base/p)!=h];assert not bad;history[str(cycle)]={'count':len(seal),'mismatches':bad}
save('history_final.json',history)
for run in (OUT/'live_01',RUN):
    ex=read(run/'exit.json');assert ex['code']==0 and ex['natural'];clean=read(run/'final_owned_cleanup.json');assert not clean['remaining_owned'] and not clean['relevant_listeners']
    assert all(c['passed'] for c in read(run/'native_checks.json'))
    assert not any(s in (run/'kit.log').read_text(errors='replace') for s in ('[Error]','AssertionError','Traceback (most recent call last)'))
    assert not read(run/'source_after.json')['mismatches']
assert read(RUN/'credentials_cleanup.json')['removed'] and read(RUN/'credentials_cleanup.json')['temporary_workspace_proof_absent']
cp=q.load_checkpoint(OUT/'phase_checkpoint_trusted_smoke.json')
base=dict(origin={'task':'TASK-0032','cycle':2,'continuation':'owner environment resume'},candidate=source,reference=None,domains=['authority','task32_native','task32_browser'],dependencies=['source51','browser','trusted deployment','Kit public runtime','QA helpers'],valid=False)
cp['checks'].append(dict(base,check_id='T32-browser_connect',status='FAIL',invalidation_reason='Ordinary Connect displayed catalog then Simulator unavailable; later lost; grant not expired; exact exception unconfirmed',evidence={str(p.relative_to(OUT)):sha(p) for p in RUN.rglob('*') if p.is_file() and '__pycache__' not in p.parts}))
for name in ('browser_xr_media','native_feature_regression_remaining','edge_security','final_confidence_gate','meta_visual_selection'):
    cp['checks'].append(dict(base,check_id='T32-'+name,status='NOT_EXECUTED',invalidation_reason='Stop after required Tier3 Connect failure; original/additional owner requirements remain blocking'))
cp.update(overall_qa_complete=False,verdict='FAIL',first_failed_tier=3,classification='UNKNOWN',prior_pass_observations_preserved=True,repair3_consumed_by_qa=False)
q.save_checkpoint(OUT/'phase_checkpoint_resume_final.json',cp)
save('checkpoint_resume_validation.json',{'errors':q.validate_checkpoint(cp),'sha256':sha(OUT/'phase_checkpoint_resume_final.json')})
save('verdict.json',{'task':'TASK-0032','cycle':2,'continuation':'owner environment resume','verdict':'FAIL','first_failed_tier':3,'classification':'UNKNOWN','source_supported_timer_contract_finding':True,'actual_exception_captured':False,'absolute_grant_expiry_excluded_for_initial_failure':True,'new_native_smoke_assertions':15,'offline_phases_pass_reused':5,'previous_qa_pass_observations_preserved':True,'meta_visual_selection':'NOT_EXECUTED','checkpoint':'phase_checkpoint_resume_final.json','cleanup':'natural exit0 both; no owned processes/listeners; ephemeral configs/proof removed; persistent trust/cert/key retained','source51_unchanged':True,'old_sealed':history,'qa_consumed_repair3':False})
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';raw=manifest.read_bytes();text=raw.decode();nl='\r\n' if b'\r\n' in raw else '\n'
heading='### Owner environment resume — 2026-10-07 — FAIL (cycle2 continuation)';assert heading not in text
entry='''### Owner environment resume — 2026-10-07 — FAIL (cycle2 continuation)

Independent gate105 READY; exact source51 and five offline phase fingerprints
verified. Explicit PASS_REUSED project/USD/Python484/build/JS33; no broad rerun.
Fresh changed-deployment smoke15 passes: default trusted HTTPS200, ordinary Kit
stage/public frames/same EMPTY-v4 service and natural clean exit0. Existing QA2
scientific native PASS observations remain preserved; profile/ws historical
provenance gaps were not silently waived or changed into PASS_REUSED.

Tier3 actual browser failure: owner manually enrolled, redirect observed, dev
route loaded, one Connect displayed catalog then Simulator unavailable, later
Connection lost. No Enter XR/select/PREPARE/START or retry. Native remained EMPTY,
time0/event0. Absolute grant remained119.237s valid at later stop marker. Primary
recommendation UNKNOWN: production catches/discards the exception, error/warn logs
empty. Static app.js7–8/31 native timer receiver conflicts with HTML/WebIDL contract;
strong source-supported candidate, not a captured Illegal invocation stack.

Both owned Kit/HTTPS runs naturally exited0, public resource/frame cleanup passed,
stage unsaved, no owned processes/listeners, browser tab closed after screenshot.
Exact ephemeral config/proof files removed; persistent owner trust/cert/key retained.
Browser/IWER/decoded stereo, remaining native/Tier4/confidence and newly requested
installed Meta visual UI/selection remain NOT_EXECUTED. No physical-Quest gate
invented. No repair3 consumed by QA/environment continuation; Root owns routing.

Evidence `docs/qa/evidence/TASK-0032/qa_environment_resume_20261007/report.md`,
`verdict.json`, `phase_checkpoint_resume_final.json`, immutable trusted-smoke
checkpoint, `live_02/browser_failure_analysis.json`, `timer_contract_review.json`,
failure JPEG and full raw logs. Source51; old QA22/63/131; protected6777/preexisting
1052/accepted Task6raw1381 and refs unchanged. No production/test/science/Git edits.

'''
assert text.count('## 11. Orchestrator routing decision')==1
manifest.write_bytes(text.replace('## 11. Orchestrator routing decision',entry.replace('\n',nl)+'## 11. Orchestrator routing decision').encode())
save('manifest_section10_append_receipt.json',{'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':sha(manifest),'section':10})
save('sealed_hashes.json',{str(p.relative_to(OUT)).replace('\\','/'):sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'})
for n in ('report.md','verdict.json','phase_checkpoint_resume_final.json','sealed_hashes.json'):print(n,sha(OUT/n))
