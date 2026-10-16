import sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[4];sys.path.insert(0,str(ROOT))
from tools.qa import qa_harness as q
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')
for name in ('qualification_failure.json','verdict.json'):
 p=OUT/name;x=read(p);x['classification']='TEST_ERROR';x['underlying_capture_and_secondary_observer_cause']='UNKNOWN';x['same_cycle_findings_repair_authorized_by_owner']=True;x['overall_Task7_verdict']=None;save(p,x)
p=OUT/'phase_checkpoint_final.json';cp=q.load_checkpoint(p);cp.update(state='FOCUSED_ACQUISITION_ATTEMPT_SEALED',classification='TEST_ERROR',underlying_cause='UNKNOWN',same_cycle_findings_repair_authorized=True,overall_Task7_verdict=None);assert not q.validate_checkpoint(cp);q.save_checkpoint(p,cp)
save(OUT/'checkpoint_final_validation.json',{'errors':q.validate_checkpoint(cp),'sha256':sha(p)})
m=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';old=m.read_bytes();key=b'## 11. Orchestrator routing decision';assert old.count(key)==1
addition='''### Cumulative QA15 focused acquisition attempt — FAIL (2026-10-09)

Scoped TEST_ERROR: first native qualification screenshot returned foreground Codex pixels rather than the verified Kit window; mechanism UNKNOWN. Stopped before START, zero trial/warning samples, no browser half-pair or retry. Unsafe newly generated image removed without archive; hash/timing3.201s and sanitized target mismatch retained. Five offline phases (507Python/53JS/four commands) and14 helper tests PASS_REUSED after exact independent fingerprints/READY105; source51/prior1681 preserved. Necessary native17/service/listener/TLS setup, actual decoded stereo/Connect, simulated select and accepted PREPARE READY passed as subsets. Timing30.006s/1.5455percent/max1.3653ms clean. Secondary observer finish failed with unknown cause (1059/1059 samples written, no overflow); natural exit1, not full native PASS. All owned resources/settings/stage/credentials cleaned, no kills; persistentTLS/owner processes unchanged. Raw profile drift retained without exclusions. Evidence qa_cycle_15/report.md, verdict.json, phase_checkpoint_final.json, sealed_hashes.json. This is not an overall Task7 verdict or exhausted cycle15: Root relayed owner-authorized concrete warning-path findings repair and focused recheck within SAME cycle15. No further runtime under this sealed attempt; remaining original gates incomplete.

'''.replace('\n','\r\n').encode()
assert b'Cumulative QA15 focused acquisition attempt' not in old
m.write_bytes(old.replace(key,addition+key,1))
save(OUT/'manifest_section10_append_receipt.json',{'before_sha256':hashlib.sha256(old).hexdigest(),'after_sha256':sha(m),'section':10,'only_appended':True})
seal={str(p.relative_to(OUT)).replace('\\','/'):sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'}
save(OUT/'sealed_hashes.json',seal)
print(json.dumps({'count':len(seal),'hashes':{n:sha(OUT/n) for n in ('report.md','verdict.json','phase_checkpoint_final.json','sealed_hashes.json')}},indent=2))
