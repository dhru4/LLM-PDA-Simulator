import sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
import offline as o
q=o.q;OUT=o.OUT;ROOT=o.ROOT;RUN=OUT/'meta'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
source=o.snapshot();assert not source['mismatches'];o.save('source_operator_wait.json',source)
preserve=o.preservation();assert not preserve['failures'];o.save('preservation_operator_wait.json',preserve)
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
history={}
for name,receipt in read(OUT/'history_before.json').items():
    base=OUT.parent/name;sn='operator_wait_sealed_hashes.json' if name in ('qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5') else 'sealed_hashes.json'
    assert o.sha(base/sn)==receipt['seal_sha256'];seal=read(base/sn);bad=[p for p,h in seal.items() if o.sha(base/p)!=h];assert not bad
    history[name]={'count':len(seal),'seal_sha256':receipt['seal_sha256'],'mismatches':bad}
o.save('history_operator_wait.json',history)
probe=OUT.parent/'implementation/repair_06';assert o.sha(probe/'stageb-evidence-seal.json')=='2d3c25313ac3de60fbcd29c1fb3db74f66ba787896d0434c91502fcd594163bd'
assert all(o.sha(probe/p)==h['sha256'] for p,h in read(probe/'stageb-evidence-seal.json')['files'].items())
checks=read(RUN/'native_checks.json');assert len(checks)==15 and all(x['passed'] for x in checks)
ex=read(RUN/'exit.json');cleanup=read(RUN/'final_owned_cleanup.json');assert ex['natural'] and ex['code']==0 and not cleanup['remaining_owned'] and not cleanup['relevant_listeners']
assert read(RUN/'credentials_cleanup.json')['removed'] and read(RUN/'temporary_proof_cleanup.json')['absent']
assert all(x['runtime_state']=='empty' and x['event_sequence']==0 and x['time_s']==0 and not x['xr_enabled'] for x in read(RUN/'native_samples.json'))
assert len((RUN/'command_journal.ndjson').read_text().splitlines())==1
assert not any(x in (RUN/'kit.log').read_text(errors='replace') for x in ('[Error]','AssertionError','Traceback (most recent call last)'))
cp=q.load_checkpoint(OUT/'phase_checkpoint_offline.json');assert not q.validate_checkpoint(cp)
assert sum(r['status']=='PASS_REUSED' for r in cp['checks'])==5
meta={'runtime_before':read(RUN/'dependency_before_launch.json'),'runtime_after':read(RUN/'dependency_after.json'),'config_hashes':read(RUN/'private_config_fingerprints.json'),'helpers_before':read(RUN/'helper_freeze.json'),'launch':read(RUN/'launch.json'),'parent_preflight':read(RUN/'parent_dependency_preflight.json'),'profile_exclusions':[],'scope':'Fresh native readiness and natural owned shutdown; manual owner enrollment never completed; no IWER/Connect/command execution','authority_review_sha256':'ce19b75725b1d4980deb421ed96116998d3a9a7394253c4d4788c1fff69ff167'}
paths=list(source['sha256'])+[str((RUN/p).relative_to(ROOT)).replace('\\','/') for p in ('prepare.py','launch.py','native_observer.py')];fp=q.fingerprint(ROOT,paths,meta)
row=next(r for r in cp['checks'] if r['check_id']=='T32-native_smoke')
row.update(status='PASS_CURRENT',valid=True,invalidation_reason=None,origin={'task':'TASK-0032','cycle':6,'continuation':'explicit IWER desktop route','commit':'a5d47674615134e88d353cd743f41386b336b79d'},candidate=source,reference=None,fingerprint_facts=fp,fingerprint_digest=fp['digest'],dependency_facts=meta,evidence={str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in RUN.rglob('*') if p.is_file()})
cp.update(overall_qa_complete=False,operator_wait=True,cycle_verdict=None,cumulative_cycle=6,conditional_implementation_repairs_used=0,automatic_relaunch=False,prior_pass_observations_preserved=True)
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_operator_wait.json',cp)
o.save('checkpoint_operator_wait_validation.json',{'errors':q.validate_checkpoint(cp),'sha256':o.sha(OUT/'phase_checkpoint_operator_wait.json')})
o.save('operator_wait.json',{'cumulative_cycle':6,'complete':False,'verdict':None,'reason':'Owner manual enrollment did not complete in bounded run; no IWER test failure','offline_pass_reused':5,'fresh_native_assertions':15,'native_exit':0,'resource_cleanup':True,'proof_removed':True,'source51_unchanged':True,'history_counts':{k:v['count'] for k,v in history.items()},'portable_probe12_preserved':True,'remaining':'Explicit IWER entry/input/decoded stereo/control/lifecycle, separate native Meta tier, native remainder/edge/security/confidence','conditional_repair_used':0,'automatic_relaunch':False,'next_step':'Coordinate owner availability, verify checkpoint reuse, launch fresh bounded same-cycle endpoint in new sibling evidence directory, manually enroll then exact /participant/?dev=iwer before Connect.'})
report='''# TASK-0032 explicit IWER desktop continuation — partial operator handoff

Cumulative6 remains incomplete; no overall QA verdict and no IWER failure. The reserved actual-implementation-defect repair remains unused0/1. No source edit, new cycle or automatic grant refresh.

Independent original anchor canonical5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a and105 frozen gate verified. Source51 exact repair05 checkpoint2e11b4133570e9c1d9fdfe665ef60e44bb5c0b43d626f3a993544ebe70df5ab1 before/after. Historical QA seals22/63/131/88/49/94/56/64/74/66 and public-probe12 preserved byte-exact. Protected6777/preexisting1052/acceptedTask6raw1381/refs/index unchanged. Approved configuration review ce19b75725b1d4980deb421ed96116998d3a9a7394253c4d4788c1fff69ff167 verified.

Five offline phases PASS_REUSED through exact repository harness fingerprints/current executable facts from sealed fresh QA5:484Python/39JS and all four commands exit0. They were not rerun. New public native readiness/cleanup15 PASS_CURRENT in Kit35300/HTTPSparent22816. Correct parent websockets12 preflight, default TLS+hostname200, scene open/current viewport2frames, sole editor-owned EMPTY service/protocol4 and bounded owned teardown verified. Raw runtime/profile before/after facts retained without exclusions; no old whole-phase native PASS inferred.

The actual owner task tab882453092 was navigated to fresh /participant/enroll. Root copied/opened the approved43character proof; no QA secret/input-value import or logging. Last observed19:55:52.495UTC remained enrollment with empty public status. No owner Done or redirect, participant Connect, IWER route navigation, XR entry, simulated head/pinch, selection or lifecycle command occurred. No native Meta UI operation occurred. Browser experience score not assigned because authenticated flow did not run.

Explicit clean stop19:56:04.331UTC before observer deadline;160.8783grant seconds remained. Native and parent naturally exited0. All15 assertions passed; native remained EMPTY/IDLE,time0,event0,XRoff and journal header-only. Public frame barrier/unsaved stage close, writer/workers/sub/claim release and unchanged Scene hash verified. No Kit Error/assertion/traceback. Identity-aware cleanup found no owned processes/listeners; child34100 already exited and no process was killed. Only matching external control.json/interface.json/proof and approved D proof removed; persistent CA/cert/key/trust and owner processes/tab untouched.

Resume only after coordinating owner availability and independent checkpoint eligibility. Use a fresh bounded lease in a new evidence directory; after owner manual enrollment navigate exact https://localhost:19444/participant/?dev=iwer before Connect. Normal production/headset route remains unchanged. Actual decoded cockpit/highway in both XR views with panel, simulated head-look/pinch-driven authenticated selection/PREPARE/START/RESET/EXIT and lifecycle/loss/reconnect, remaining native/security/edge/confidence and separate native Meta tier remain NOT_EXECUTED and block PASS. Historical browser-to-Meta failure is preserved and superseded as desktop acceptance only by explicit owner scope; IWER is not Meta/real-eye/real-hand evidence.

Evidence: phase_checkpoint_operator_wait.json, offline_reuse.json, operator_wait.json, raw native logs/samples/journal, helper/runtime/input fingerprints and cleanup receipts. The previous proof no longer exists and cannot authenticate; no automatic rerun or new cycle is requested by QA.
'''
(OUT/'operator_handoff.md').write_text(report,encoding='utf-8')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';raw=manifest.read_bytes();text=raw.decode();nl='\r\n' if b'\r\n' in raw else '\n'
entry='''### Explicit desktop IWER continuation — partial operator wait (2026-10-08)

Same cumulative6, no conditional repair used. Independent105 gate/source51/all historical
QA seals+probe12 verified. Five offline phases PASS_REUSED from fresh484Py/39JS/fourchecks;
new native readiness/cleanup15 PASS_CURRENT, Kit35300/HTTPS22816 naturalexit0. Trusted
defaultTLS and sole editor-owned EMPTY service/current-viewport2frames established.
Owner tab882453092 remained enrollment with empty status; no Connect/devnavigation/XR
or simulated-input command attempted. Explicit stop19:56:04UTC before bound, grant160.88s
remaining. All owned resources/temporary matching credentials removed, no kills or changes
to persistent trust/owner processes/scene/source. Prior evidence remains byte-exact.

No QA verdict or product failure: operator handoff incomplete. Checkpoint/report under
qa_iwer_resume_20261008 preserve5reused phases+15fresh assertions; actual IWER decodedstereo/
UI/lifecycle, separate native Meta, remainingnative/security/edge/confidence NOT_EXECUTED.
Coordinate owner availability before new same-cycle lease in unique evidence, authenticate
manually then exact ?dev=iwer before Connect. No automatic refresh, repair or Git action.

'''
assert '### Explicit desktop IWER continuation — partial operator wait' not in text
manifest.write_bytes(text.replace('## 11. Orchestrator routing decision',entry.replace('\n',nl)+'## 11. Orchestrator routing decision').encode())
o.save('manifest_section10_append_receipt.json',{'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':o.sha(manifest),'section':10})
o.save('operator_wait_sealed_hashes.json',{str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='operator_wait_sealed_hashes.json'})
for name in ('operator_handoff.md','phase_checkpoint_operator_wait.json','operator_wait_sealed_hashes.json'):print(name,o.sha(OUT/name))
