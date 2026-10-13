"""Seal QA10 first Tier2 failure; no runtime work or repair."""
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
assert sum(v['count'] for v in history.values())==1077;o.save('history_final.json',history)
checks=read(RUN/'native_checks.json');assert len(checks)==22 and sum(c['passed'] for c in checks)==21
failed=next(c for c in checks if not c['passed']);assert failed['name']=='media_native_healthy'
assert failed['value']['diagnostics']=={'phase':'failed','failure_phase':'settings_write','failure_reason':'settings_readback','scene_admitted':True,'cleanup_failed':True}
for label in ('started','before_shutdown','after_shutdown'):
    outcome=read(RUN/('media_outcomes_'+label+'.json'))['outcomes'];assert not outcome['attempts'] and not any(outcome['counters'].values())
ex=read(RUN/'exit.json');clean=read(RUN/'final_owned_cleanup.json');cred=read(RUN/'credentials_cleanup.json')
assert ex['natural'] and ex['code']==1 and not clean['remaining_owned'] and not clean['relevant_listeners']
assert cred['removed'] and cred['temporary_workspace_proof_absent'] and read(RUN/'https_shutdown.json')['returned']
assert not (RUN/'native_ready.json').exists() and not (RUN/'native_admission.json').exists()
lines=(RUN/'kit.log').read_text(errors='replace').splitlines()
excerpt=[{'line':i+1,'text':s} for i,s in enumerate(lines) if 'Registered runtime service factory: cloudxr-webrtc' in s or 'Successfully registered CloudXR WebRTC' in s or 'Load sublayers of layer anon:' in s]
o.save('bounded_existing_log_evidence.json',{'log_sha256':o.sha(RUN/'kit.log'),'lines':excerpt,'interpretation':'Factory registration and startup anonymous stage observed; zero-owned waiting now passes. Finite native diagnostics identify settings_write/settings_readback and cleanup_failed=true but not the exact operand or cleanup branch.'})
cp=q.load_checkpoint(OUT/'phase_checkpoint_offline.json');assert not q.validate_checkpoint(cp)
for row in cp['checks']:
    if row['status']=='PASS_CURRENT':row.pop('provenance',None)
meta={'runtime_before':read(RUN/'dependency_before_launch.json'),'runtime_after':read(RUN/'dependency_after.json'),'config_hashes':read(RUN/'private_config_fingerprints.json'),'helpers_before':read(RUN/'helper_freeze.json'),'launch':read(RUN/'launch.json'),'parent_preflight':read(RUN/'parent_dependency_preflight.json'),'profile_exclusions':[],'scope':'Fresh native factory admission before any enrollment','media_before_scene':read(RUN/'media_before_scene.json'),'media_after_render':read(RUN/'media_after_render_barrier.json'),'media_after_disable':read(RUN/'media_after_disable.json'),'signaling_outcomes_final':read(RUN/'media_outcomes_after_shutdown.json')}
paths=list(source['sha256'])+[str((RUN/p).relative_to(ROOT)).replace('\\','/') for p in ('prepare.py','launch.py','native_observer.py')];fp=q.fingerprint(ROOT,paths,meta)
common={'origin':{'task':'TASK-0032','cycle':10,'commit':'a5d47674615134e88d353cd743f41386b336b79d'},'candidate':source,'reference':None,'domains':['authority','task32_native'],'dependencies':list(meta),'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'dependency_facts':meta,'evidence':{str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in RUN.rglob('*') if p.is_file() and '__pycache__' not in p.parts}}
next(r for r in cp['checks'] if r['check_id']=='T32-native_smoke').update(common,status='FAIL',valid=False,invalidation_reason='After exact approved OPENED scene, media settings_write/settings_readback failure and cleanup_failed; no operational listener/profile admission')
cp.update(verdict='FAIL',classification='UNKNOWN',first_failed_tier=2,overall_qa_complete=False,cumulative_cycle=10,latest_owner_cycles_used=1,automatic_relaunch=False,prior_pass_observations_preserved=True)
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_final.json',cp)
o.save('checkpoint_final_validation.json',{'errors':q.validate_checkpoint(cp),'sha256':o.sha(OUT/'phase_checkpoint_final.json')})
o.save('verdict.json',{'task':'TASK-0032','cycle':10,'verdict':'FAIL','classification':'UNKNOWN','first_failed_tier':2,'first_failed_assertion':failed,'known_boundary':'After approved scene admission, settings_write/settings_readback failure','underlying_cause':'Exact setting operand and caught exception unknown; cleanup failure branch also unknown','fresh_python_tests':495,'javascript_tests_reused':44,'fresh_repository_commands':4,'pass_reused':1,'native_assertions_passed':21,'native_assertions_failed':1,'browser_attempts':0,'enrollment_requested':False,'selection_or_trial_commands':0,'signaling_attempts':0,'source51_unchanged':True,'prior_qa1077_preserved':True,'offline33_seal_preserved':True,'natural_exit':1,'external_owned_cleanup_complete':True,'media_cleanup_reported_failed':True,'remaining_required':'Operational native profile/listener; all browser/IWER/media/input/lifecycle; separate Meta native; remaining native regression/security/edge/confidence','no_automatic_eleventh_cycle':True,'recommended_route':'HUMAN_REVIEW_REQUIRED; focused setting-write/readback and cleanup contract investigation proposal; signaling remains open'})
report='''# TASK-0032 cumulative QA10 — FAIL

**UNKNOWN**, first failed Tier2: `media_native_healthy`. Pre-scene startup waiting now passes, but after the approved scene opens the public diagnostics report settings_write/settings_readback failure and cleanup_failed=true. No enrollment request, browser attempt, selection/trial command, retry or production repair occurred. The earlier QA8 signaling failure remains open.

## Observed boundary

At23:31:43.124UTC before QA scene-open, status is zero-owned/nonfailed; diagnostics are waiting_root, no first failure, scene_admitted=false and cleanup_failed=false. The approved highway stage then opens; targeted current viewport two-frame barrier and exact public StageState.OPENED/root checks pass. Same sole editor service, EMPTY/no preseed and v4 gateway pass. Registry contains cloudxr and cloudxr-webrtc.

At23:31:52.236UTC after the render barrier, status reports profile_owned=false, anchor_owned=false, stopping=false, failed=true, setting_count=0, calibrations=0. Diagnostics: phase=failed, failure_phase=settings_write, failure_reason=settings_readback, scene_admitted=true, cleanup_failed=true. Admission snapshot23:31:52.276UTC repeats these facts; actual49100 listener query returns an empty list. Runtime readback is system. `media_native_healthy` fails at23:31:54.085UTC. No native_ready/admission marker was published and no operational WebRTC profile/listener success is claimed.

Production source retains the first failure before terminal cleanup. The finite diagnostic identifies the write/readback boundary but does not expose the setting path, requested/returned types/values, caught exception or cleanup branch. No guess about an empty array, specific setting, timeout, renderer or SDK is promoted to cause. The later public status/diagnostic becomesNone after ordinary extension disable; that observation does not erase the earlier cleanup_failed=true and is not media clean-shutdown proof.

The parent-owned public ParticipantServer.get_media_outcomes snapshots at startup, observed changes and before/after HTTPS shutdown all contain zero counters and no attempts. Thus no media route admission, upstream connect/status or downstream101 occurred. This is diagnostic evidence of no attempted browser signaling, not resolution of QA8. Trusted default TLS HTTPS200 and safe served security headers are retained. Operational command journal contains only its header; no audited mutation.

## Validation and preservation

Independent frozen gate READY105; external canonical5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a and source51 timing-repair checkpoint9c6217cdc002b29187a74ba6180ca7e013843540a14319af2b39bf28c1d86f3c verified. Exact approved five changed files; other46 remain unchanged. Four existing conservative command fingerprints INVALIDATED and rerun fresh: project, USD, full495 Python tests and build PASS. JS44 PASS_REUSED through identical existing fingerprint/runtime facts, with explicit provenance. No retrospective map narrowing or old native factory PASS inherited.

QA-only helpers frozen before launch: zero-owned waiting, exact approved OPENED stage, public copied media status/diagnostics, registry/readback/PID-owned listener, bounded parent-owned signaling snapshots and existing render/ownership cleanup. Before/after runtime/profile/config/input fingerprints retained without exclusions. Source51, protected6777/preexisting1052/acceptedTask6raw1381, refs/index, all1077 prior QA files, portable-probe12 and current offline33 seal unchanged.

## Cleanup and blocking gaps

Kit35852 and HTTPSparent29108 exited naturally; Kitexit1 explicitly signals the failed assertion. HTTPS shutdown returned. Native checks:21 passed,1 failed. External teardown observed XR inactive, current same-context two-frame barriers, runtime system unchanged, gateway worker/writer/subscription release, audit claim release, stopped timeline and unsaved stage closure. Scene SHA22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266 unchanged. Existing extension-reference and renderer-frame-in-shutdown warnings remain in raw logs. No assertion suppression or forced exit.

Identity cleanup confirms no owned processes/listeners19443/19444/49100, no kills and no owner process touched. Exact matching ephemeral control/interface/proof removed; temporaryDproof absent. Persistent CA/leaf cert/key/trust unchanged. Browser and Meta windows were not touched. These successful external cleanup observations are distinct from production media cleanup_failed=true; do not claim that media cleanup passed.

Required operational WebRTC profile/listener, actual authenticated signaling, decoded cockpit/highway BOTH XR views, simulated head-look/pinch catalog/PREPARE/START/completion/RESET/EXIT-ABORT/reconnect, separate actual installed Meta native tier, remaining native baseline/compatibility/audit faults, security/edge and final confidence are NOT_EXECUTED and block PASS. No physical-headset or real-hand/eye claim.

Proposed next plan for owner/Root review: inspect public Carb setting-write/readback types and the exact plan token/value contract with bounded allowlisted observations; distinguish the first failing operand from subsequent cleanup failure using retained timing/public APIs. Preserve guards and do not normalize, weaken or bypass them speculatively. After an approved correction and fresh gate, re-establish native readiness and continue the still-open QA8 signaling path. This is a proposal only: no additional probe, implementation, retry or automatic11. HUMAN_REVIEW_REQUIRED. Full raw logs and safe diagnostics remain under browser_run.
'''
(OUT/'report.md').write_text(report,encoding='utf-8')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';raw=manifest.read_bytes();text=raw.decode();nl='\r\n' if b'\r\n' in raw else '\n'
entry='''### Cumulative QA10 final — FAIL (2026-10-08)

Independent READY105/source51/prior1077 verified. Fresh495Python/fourcommands PASS;
JS44 exact PASS_REUSED. Pre-scene zero-owned waiting_root PASS; exact approved OPENED
scene/frame barrier/sameeditorservice/v4 PASS. FirstTier2 failure media_native_healthy
at23:31:54.085UTC: diagnostics settings_write/settings_readback, scene_admitted=true,
cleanup_failed=true; status failed/profilefalse/settingcount0; runtime system/listeners[].
Exact setting operand and cleanup branch UNKNOWN. No enrollment/browser/trial/retry;
local signaling outcomes zero counters/attempts, so QA8 signaling remains open.

Kit35852/HTTPS29108 naturally exited; Kitcode1 represents assertion. Native21PASS/1FAIL.
External cleanup/frame barriers/runtime restoration/gateway release/claim/stage closure
observed, no owned processes/listeners/kills; matching ephemeral credentials removed.
Do not erase or call successful the production media cleanup_failed=true. Source51,
prior1077/probe12/offline33 and protected baseline exact. Remaining operational native,
browser/IWER/media/participant, separate Meta, security/edge/confidence NOT_EXECUTED.
qa_cycle_10 report/verdict/checkpoint/seal final. Recommend HUMAN_REVIEW_REQUIRED and
focused settings-write/readback plus cleanup investigation proposal; no automatic11,
production repair or Git. Prior historical failures/evidence remain unchanged.

'''
assert '### Cumulative QA9 final â€” FAIL' not in text and text.count('## 11. Orchestrator routing decision')==1
manifest.write_bytes(text.replace('## 11. Orchestrator routing decision',entry.replace('\n',nl)+'## 11. Orchestrator routing decision').encode())
o.save('manifest_section10_append_receipt.json',{'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':o.sha(manifest),'section':10})
seal={str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'}
o.save('sealed_hashes.json',seal);print('sealed files',len(seal))
for name in ('report.md','verdict.json','phase_checkpoint_final.json','sealed_hashes.json'):print(name,o.sha(OUT/name))
