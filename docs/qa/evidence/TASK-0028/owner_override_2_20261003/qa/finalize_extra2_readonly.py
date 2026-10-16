"""Final same-cycle QA closeout only. No native/candidate changes."""
from pathlib import Path
import datetime,hashlib,json,shutil
ROOT=Path('D:/ov/LLM-PDA-Simulator'); B=Path(__file__).parent
OUT=B/'final_extra2_handoff';OUT.mkdir(exist_ok=False)
run=Path(json.loads((B/'carry_reconnect_7/current_native_run.json').read_text())['out'])
verdict=json.loads((run/'scoped_carry_verdict.json').read_text())
tier=json.loads((B/'tier1_scale_override2_summary.json').read_text())
assert tier['status']=='PASS' and tier['gate_required_count']==154
assert tier['expected_anchor_digest']=='91ca90c1b20b2b3e69569e022e0de908edf3742c228fec33bf0531bbaf350bf5'
for name in ('scope_before_scale_native.json','prior1259_and_exact_adapter_admission.json'):
    shutil.copyfile(B/name,OUT/('final_'+name))
preservation=json.loads((B/'prior1259_and_exact_adapter_admission.json').read_text())
assert preservation['count']==1259 and not preservation['failed'] and preservation['adapter_exact_single_boolean_delta'] is True
acs={
 'AC1':'PASS scoped: actual Kit110.3/OpenXR109.1/Meta207/Glasses identity and reversible process-only runtime selection proved.',
 'AC2':'PASS: Task2/protected history and reused helpers preserved under exact approved source authority.',
 'AC3':'PASS scoped: genuine attributed left/right research-scene color plus contemporaneous actual Meta frontend scene.',
 'AC4':'PASS scoped: prior owner-visible rotation plus current W-only translation/unchanged orientation, paused ego-camera/source invariants. Optional paused PhysX reader NOT_CAPTURED remains explicit, not dynamic physics proof or new manual requirement.',
 'AC5':'FAIL: visible view is not carried with moving real PhysX ego/driver camera; static native eye capture/virtual pose corroborates both genuine AFTER images.',
 'AC6':'PARTIAL: disk closure/ISO100/driver-local/edit-target protections recorded; moving authored-value/writer attribution remains PENDING, failed paused cleanup comparison while trial playing retained without authoring inference.',
 'AC7':'PARTIAL: native inactive/19 actual settings restored/candidate named3→0/QA observers release and service named1→0 captured; explicit reconnect NOT_EXECUTED after AC5 failure; pre-abort logger collection gap retained.',
 'AC8':'Scoped automated smoke natural0/within30 PASS reusable. r7 natural assertion exit1, exact owned/endpoints absent7.141s, no forced cleanup; original failed combined exit0 flags retained, no final acceptance PASS.',
 'AC9':'NOT_EXECUTED current final desktop-after after failed tier; earlier basic desktop evidence remains scoped historical.',
 'AC10':'Offline384 units/frozen154 gate/validators/build8dryruns PASS reusable unchanged. Applicable remaining saved-case migration baseline/edges NOT_EXECUTED; partial saved-case ABORT is not full scientific regression.',
 'AC11':'PASS scoped preservation: no QA production/vendor/scientific/USD/governance writes, new controls, keyboard input or vehicle fix.',
 'AC12':'NOT_READY: independent FAIL; no commit/push/release/manual-readiness claim.'}
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
final={'verdict':'FAIL','signed_by':'Independent Omniverse QA Agent /root/qa','utc':now,
 'task':'TASK-0028','cycle':'owner additional2; original3/3TRIPPED and extra1FAIL preserved; no new cycle',
 'first_failing_tier':'Tier3 existing actual vehicle-carried driver view AC5','first_failure':'actual_virtual_eye_travel with independently reviewed rendered proof',
 'classification_recommendation':'API_ASSUMPTION_ERROR','runtime_cause':'Exact native/implementation follow mechanism unresolved; no unsupported vendor blame or source repair inferred.',
 'evidence':str(run/'scoped_carry_verdict.json'),'report':str(run/'qa_carry_report.md'),
 'scope_result':verdict,'acceptance_mapping':acs,
 'reuse':{'tier1':str(B/'tier1_scale_override2_summary.json'),'units':384,'frozen_gate_required':154,
         'scope':'Frozen nine candidate hashes unchanged. Required earlier native color/scale/manual view evidence retained narrowly; no inference that carry/reconnect/full baseline passed.'},
 'final_preservation':{'1259_history':'MATCH','1273_protected':'MATCH','230_prior':'MATCH','9_candidate':'MATCH','source_disk_closure':'MATCH','owner_meta27884':'PRESERVED'},
 'qa_faults':'All earlier probe faults/errors/raw failed flags retained; zero project-cycle cost. No source/gate/test exception or new acceptance requirement added.',
 'route':'HUMAN_REVIEW_REQUIRED via Root. No more launch/repair/commit/push under this exhausted owner additional2 authority.'}
(OUT/'qa_verdict.json').write_text(json.dumps(final,indent=2),encoding='utf-8')
report=f'''FAIL — TASK-0028, owner additional cycle2.

AC5 fails: actual PhysX vehicle and public XR driver-world transform moved, while the physical head and virtual/native capture eye positions stayed at the initial location. Independently reviewed both genuine BEFORE/AFTER eye pairs: cockpit, mirrors and dashboard move relative to the fixed view rather than preserving driver placement. AFTER captures are later than the last sample. See [scoped raw result]({(run/'scoped_carry_verdict.json').as_posix()}) and [eye/source/cleanup report]({(run/'qa_carry_report.md').as_posix()}). Recommended classification: API_ASSUMPTION_ERROR; exact follow mechanism remains unresolved.

Stereo/color/actual Meta delivery, metric scale and owner-visible head movement retain scoped successes. Required offline384 units/frozen154/validators/build/dryruns remain valid on unchanged source. Native inactive,19 settings restored, named candidate3→0/service1→0, source disk closure, owner frontend and profile preservation are captured. r7 naturally exited1 after its assertion; owned processes/endpoints first absent7.141s. Raw combined exit0 failure remains; no forced cleanup or natural0 claim.

Playing-phase source comparison and pre-abort logger observation faults remain explicit; complete authored text/diffs retained with moving-value attribution PENDING, never source PASS from matching keys. Reconnect, current final desktop-after and remaining applicable runtime baseline/edges are NOT_EXECUTED after this real failure. No new provider/HMI/vehicle-control scope or manual check was added.

Final read-only preservation matched1259 prior evidence,1273 protected,230 prior and9 candidate hashes. Original3/3 and extra1FAIL histories are unchanged. No further native launch, production edit, commit or push. Root owner decision required.

Signed: Independent Omniverse QA Agent /root/qa, {now}.
'''
(OUT/'qa_report.md').write_text(report,encoding='utf-8')
manifest=ROOT/'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md'
text=manifest.read_text(encoding='utf-8');marker='## 11. Orchestrator routing decision'
assert text.count(marker)==1
append=f'''\n### Owner additional2 independent final QA — {now}\n\n**FAIL**, Tier3 AC5 vehicle-carried driver view. Actual running PhysX/public driver-world motion plus both genuine AFTER eye images and static eye/capture poses establish failure to preserve driver placement. Classification recommendation API_ASSUMPTION_ERROR; no exact native cause inferred. Signed final records: `docs/qa/evidence/TASK-0028/owner_override_2_20261003/qa/final_extra2_handoff/qa_verdict.json` and `qa_report.md`.\n\nOffline384/frozen154 and scoped stereo/scale/head-isolation successes retain exact limited reuse. r7 natural assertion exit1/owned+endpoints absent7.141s/owner Meta preserved; raw failed combined exit0 flags and all QA errors remain unchanged. Native inactive/19settings/named3→0/service1→0/disk closure recorded; playing-source and pre-abort logger collection faults explicit, authored-value attribution still PENDING. Reconnect/final desktop-after/remaining applicable saved-case runtime regression NOT_EXECUTED after failed tier. Final1259+1273+230+9 preservation matches. No launch/repair/commit/push or new cycle. Signed Independent Omniverse QA Agent /root/qa.\n\n'''
manifest.write_text(text.replace(marker,append+marker,1),encoding='utf-8')
print(json.dumps({'verdict':'FAIL','report':str(OUT/'qa_report.md'),'section10':'APPENDED'},indent=2))
