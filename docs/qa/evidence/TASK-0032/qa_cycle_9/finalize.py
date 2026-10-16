"""Seal QA9 first Tier2 failure; no runtime work or repair."""
import sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
import offline as o
q=o.q;OUT=o.OUT;ROOT=o.ROOT;RUN=OUT/'browser_run'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
assert all(o.sha(OUT/p)==h for p,h in read(OUT/'offline_sealed_hashes.json').items())
source=o.snapshot();assert not source['mismatches'];o.save('source_final.json',source)
preserve=o.preservation();assert not preserve['failures'];o.save('preservation_final.json',preserve)
assert q.sha256_json(read(o.ANCHOR))==o.EXPECTED
history={}
for name,r in read(OUT/'history_before.json').items():
    base=OUT.parent/name;sn='operator_wait_sealed_hashes.json' if name in {'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008'} else 'sealed_hashes.json'
    assert o.sha(base/sn)==r['seal_sha256'];seal=read(base/sn);assert all(o.sha(base/p)==h for p,h in seal.items())
    history[name]={'count':len(seal),'seal_sha256':r['seal_sha256'],'mismatches':[]}
assert sum(v['count'] for v in history.values())==1007;o.save('history_final.json',history)
checks=read(RUN/'native_checks.json');assert len(checks)==10 and sum(c['passed'] for c in checks)==9
assert checks[1]['name']=='media_not_failed_before_scene' and not checks[1]['passed']
ex=read(RUN/'exit.json');clean=read(RUN/'final_owned_cleanup.json');cred=read(RUN/'credentials_cleanup.json')
assert ex['natural'] and ex['code']==1 and not clean['remaining_owned'] and not clean['relevant_listeners']
assert cred['removed'] and cred['temporary_workspace_proof_absent'] and read(RUN/'https_shutdown.json')['returned']
assert not (RUN/'native_ready.json').exists() and not (RUN/'native_admission.json').exists()
lines=(RUN/'kit.log').read_text(errors='replace').splitlines()
excerpt=[{'line':i+1,'text':s} for i,s in enumerate(lines) if 'Registered runtime service factory: cloudxr-webrtc' in s or 'Successfully registered CloudXR WebRTC' in s or 'Load sublayers of layer anon:' in s]
o.save('bounded_existing_log_evidence.json',{'log_sha256':o.sha(RUN/'kit.log'),'lines':excerpt,'interpretation':'Factory registration and startup anonymous stage observed. No caught production exception was exposed; startup-stage rejection is a hypothesis, not a proven cause.'})
cp=q.load_checkpoint(OUT/'phase_checkpoint_offline.json');assert not q.validate_checkpoint(cp)
for row in cp['checks']:
    if row['status']=='PASS_CURRENT':row.pop('provenance',None)
meta={'runtime_before':read(RUN/'dependency_before_launch.json'),'runtime_after':read(RUN/'dependency_after.json'),'config_hashes':read(RUN/'private_config_fingerprints.json'),'helpers_before':read(RUN/'helper_freeze.json'),'launch':read(RUN/'launch.json'),'parent_preflight':read(RUN/'parent_dependency_preflight.json'),'profile_exclusions':[],'scope':'Fresh native factory admission before any enrollment','media_before_scene':read(RUN/'media_before_scene.json'),'media_after_disable':read(RUN/'media_after_disable.json')}
paths=list(source['sha256'])+[str((RUN/p).relative_to(ROOT)).replace('\\','/') for p in ('prepare.py','launch.py','native_observer.py')];fp=q.fingerprint(ROOT,paths,meta)
common={'origin':{'task':'TASK-0032','cycle':9,'commit':'a5d47674615134e88d353cd743f41386b336b79d'},'candidate':source,'reference':None,'domains':['authority','task32_native'],'dependencies':list(meta),'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'dependency_facts':meta,'evidence':{str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in RUN.rglob('*') if p.is_file() and '__pycache__' not in p.parts}}
next(r for r in cp['checks'] if r['check_id']=='T32-native_smoke').update(common,status='FAIL',valid=False,invalidation_reason='Public media status already failed before approved scene open; no operational WebRTC factory/profile/listener admission')
cp.update(verdict='FAIL',classification='UNKNOWN',first_failed_tier=2,overall_qa_complete=False,cumulative_cycle=9,latest_owner_cycles_used=1,automatic_relaunch=False,prior_pass_observations_preserved=True)
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_final.json',cp)
o.save('checkpoint_final_validation.json',{'errors':q.validate_checkpoint(cp),'sha256':o.sha(OUT/'phase_checkpoint_final.json')})
o.save('verdict.json',{'task':'TASK-0032','cycle':9,'verdict':'FAIL','classification':'UNKNOWN','first_failed_tier':2,'known_boundary':'Media preparation has already failed before QA opens the approved driving scene','underlying_cause':'Caught production exception unavailable; startup anonymous-stage contract mismatch is only a hypothesis','actual_public_status':checks[1]['value'],'fresh_python_tests':485,'javascript_tests_reused':44,'fresh_repository_commands':4,'pass_reused':1,'native_assertions_passed':9,'native_assertions_failed':1,'browser_attempts':0,'enrollment_requested':False,'selection_or_trial_commands':0,'source51_unchanged':True,'prior_qa1007_preserved':True,'offline33_seal_preserved':True,'natural_exit':1,'owned_cleanup_complete':True,'remaining_required':'Fresh operational native factory/profile/listener and approved scene readiness; all browser/IWER/media/input/lifecycle; separate Meta native; remaining native regression/security/edge/confidence','no_automatic_tenth_cycle':True,'recommended_route':'HUMAN_REVIEW_REQUIRED; propose bounded stage-readiness/error-boundary investigation without source edits until approved'})
report='''# TASK-0032 cumulative QA9 — FAIL

**UNKNOWN**, first failed Tier2. The fresh public media snapshot already reports failure before the QA observer opens the approved driving scene. No enrollment request, browser interaction, selection, lifecycle command or retry occurred.

At 2026-10-08 22:46:24.341 UTC, `get_media_status()` returned profile_owned=false, anchor_owned=false, stopping=false, failed=true, setting_count=0, calibrations=0. The public resolved runtime path was `/xr/system/openxr/runtime`; readback was `system`. The assertion `media_not_failed_before_scene` failed at22:46:24.345 UTC. No selected WebRTC profile or actual49100 listener admission was reached, and neither native_ready nor native_admission was published. Registration alone is not operational readiness.

Existing Kit log4092–4093 registers cloudxr-webrtc/CloudXR WebRTC. Log4157–4159 shows anonymous World0.usd/session layers before the observed failure. Static production MediaOwner.update resolves any non-null current stage before assigning its profile; its exception handler marks failed and stops without retaining the exception. resolve_view validates root layer, units, roles and transforms. These facts support investigation of startup-stage readiness but do not establish which check failed. The underlying exception, exact stage operand at the failed callback and whether it reached plan are unknown. No vendor, signaling or codec fault is inferred; the browser signaling path was not attempted.

## Verification and checkpoint reuse

Independent frozen gate READY105 and externally supplied canonical5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a verified. Current51-source checkpoint cf2f0b234f3ce5729a970f0203c3149c3713a5cea0fb1f437f66d4aa6f950511 matches actual files. Exactly media.py, extension.py and composition tests changed; other48 remain exact.

The existing harness map correctly INVALIDATED four repository-command phases. Fresh project validation, USD validation, all485 Python tests and extension build passed. JS44 is PASS_REUSED from immutable QA8 through identical file fingerprint13d0b05b91eda068b6b8c95015ac825f8abb8b0c03179ea40b44b76e3e20d23e, exact Python/Node binaries/version facts and explicit reuse provenance. No retrospective dependency narrowing. All old runtime factory receipts invalidated; no earlier native PASS used to validate the new factory.

New QA-only helper adds fixed public status before stage open/after frame readiness, exact registry/readback, bounded actual PID-owned49100 admission, periodic status and cleanup restoration. Helpers and unchanged diagnostic inputs frozen before launch. Current dependencies match QA8 before launch; before/after raw facts are retained without profile exclusions. Protected6777/preexisting1052/acceptedTask6raw1381, refs/index, source51, all1007 prior QA artifacts, portable-probe12 and offline33 seal are unchanged. Final checkpoint preserves four PASS_CURRENT offline phases, one PASS_REUSED JS phase, FAIL native smoke and required NOT_EXECUTED phases.

## Cleanup and scope limits

Owned Kit36724 and HTTPSparent30764 ended naturally. Kit exit1 explicitly reports the failed assertion; it is not a successful exit0 or a forced termination. HTTPS shutdown returned. Nine native assertions passed and one failed. Cleanup observed XR inactive, current same-context two-frame barriers, public media owner unavailable after disable, runtime `system` unchanged, stopped timeline and unsaved stage closure. Source USD SHA22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266 unchanged. There is a retained extension-reference warning and renderer frame-in-shutdown warning; no suppression or rerun.

No owner/service identity or audit journal was captured because failure precedes those steps; do not claim their per-resource release. OS identity checks instead establish no remaining owned process or listeners19443/19444/49100, no kills and no owner process touched. Exact launch-matching ephemeral control/interface/proof files were removed; approved D proof copy absent. Persistent CA, leaf certificate/key and trust unchanged. Browser/Meta windows were not touched.

Operational native WebRTC selection/profile/listener, scene/service smoke, browser Connect/actual decoded cockpit-highway BOTH views, simulated head-look/pinch participant selection/PREPARE/START/completion/RESET/EXIT-ABORT/reconnect, separate actual installed Meta native tier, remaining native baseline/security/edge and final confidence are NOT_EXECUTED and block PASS. No physical-headset or real-hand/eye claim.

Proposed next step for Root review only: inspect ordinary startup stage sequencing and the resolver/plan failure boundary with a narrowly bounded public diagnostic, then design an explicitly scoped readiness/error-handling correction if evidence supports it. Do not guess the caught exception, force a stage or profile, skip validation, repair during QA or run an automatic cycle10. HUMAN_REVIEW_REQUIRED; source remains frozen. Full raw logs and exact receipts remain under browser_run.
'''
(OUT/'report.md').write_text(report,encoding='utf-8')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';raw=manifest.read_bytes();text=raw.decode();nl='\r\n' if b'\r\n' in raw else '\n'
entry='''### Cumulative QA9 final — FAIL (2026-10-08)

Independent READY105/source51/history1007 verified. Four conservative command phases
fresh PASS including485 Python; JS44 exact PASS_REUSED. Fresh Tier2 failed before QA
scene-open or enrollment: public media status at22:46:24.341UTC already failed=true,
profile_owned=false, stopping=false, setting_count0/calibrations0; runtime readback system.
Kit log registers cloudxr-webrtc and anonymous World0 startup stage, but the caught
preparation exception is not exposed. Classification UNKNOWN; startup-stage rejection
remains a hypothesis. No browser, selection, trial command or retry.

Kit36724/HTTPS30764 ended naturally; Kitexit1 reflects failed assertion. Native checks9PASS,
1FAIL; public disable/frame barriers/unsaved stage-close completed, media statusNone/runtime
system. Exact identity cleanup: no remaining owned processes/listeners/kills; ephemeral
credentials removed. Source51/prior1007/probe12/offline33/protected evidence unchanged.
Native operational factory/profile/listener and remaining scene/service, browser/IWER/
media/lifecycle, separate installed Meta, native/security/edge/confidence NOT_EXECUTED.
Report/verdict/checkpoint/seal: qa_cycle_9. Recommend HUMAN_REVIEW_REQUIRED and bounded
startup-stage/error-boundary investigation proposal; no automatic10, source repair or Git.

'''
assert '### Cumulative QA9 final — FAIL' not in text and text.count('## 11. Orchestrator routing decision')==1
manifest.write_bytes(text.replace('## 11. Orchestrator routing decision',entry.replace('\n',nl)+'## 11. Orchestrator routing decision').encode())
o.save('manifest_section10_append_receipt.json',{'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':o.sha(manifest),'section':10})
seal={str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'}
o.save('sealed_hashes.json',seal);print('sealed files',len(seal))
for name in ('report.md','verdict.json','phase_checkpoint_final.json','sealed_hashes.json'):print(name,o.sha(OUT/name))
