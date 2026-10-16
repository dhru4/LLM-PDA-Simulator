"""Seal QA11 first browser failure and later observed shutdown error."""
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
    assert o.sha(base/sn)==r['seal_sha256'];seal=read(base/sn);assert all(o.sha(base/p)==h for p,h in seal.items());history[name]={'count':len(seal),'seal_sha256':r['seal_sha256'],'mismatches':[]}
assert sum(v['count'] for v in history.values())==1154;o.save('history_final.json',history)
for name,r in read(OUT/'prior_binding_probe_preservation.json').items():
    p=OUT.parent/'implementation/repair_11'/name;assert o.sha(p)==r['sha256'];assert all(o.sha(ROOT/rel)==h for rel,h in read(p).items())
o.save('prior_binding_probe_preservation_final.json',read(OUT/'prior_binding_probe_preservation.json'))
checks=read(RUN/'native_checks.json');assert len(checks)==26 and all(c['passed'] for c in checks)
ex=read(RUN/'exit.json');clean=read(RUN/'final_owned_cleanup.json');cred=read(RUN/'credentials_cleanup.json')
assert ex['natural'] and ex['code']==0 and not clean['remaining_owned'] and not clean['relevant_listeners']
assert cred['removed'] and cred['temporary_workspace_proof_absent'] and read(RUN/'https_shutdown.json')['returned']
assert len((RUN/'command_journal.ndjson').read_text().splitlines())==1
for label in ('started','native_ready','before_shutdown','after_shutdown'):
    outcomes=read(RUN/('media_outcomes_'+label+'.json'))['outcomes'];assert not outcomes['attempts'] and not any(outcomes['counters'].values())
assert read(RUN/'gui_shape_before_scene.json')==read(RUN/'gui_shape_after_disable.json')
assert all(s['runtime_state']=='empty' and s['event_sequence']==0 and s['time_s']==0 for s in read(RUN/'native_samples.json'))
lines=(RUN/'console.log').read_text(errors='replace').splitlines();assert any("AttributeError: 'ParticipantExtension' object has no attribute 'gateway'" in s for s in lines)
o.save('shutdown_error_excerpt.json',{'log_sha256':o.sha(RUN/'console.log'),'lines':[{'line':i+1,'text':lines[i]} for i in range(274,283)],'provenance':'Actual existing native log, not injected or new reproduction','primary_failure_earlier':'Browser Connect failure','cleanup_callback_failed':True,'natural_exit_does_not_imply_clean_shutdown':True})
cp=q.load_checkpoint(OUT/'phase_checkpoint_offline.json');assert not q.validate_checkpoint(cp)
for row in cp['checks']:
    if row['status']=='PASS_CURRENT':row.pop('provenance',None)
meta={'runtime_before':read(RUN/'dependency_before_launch.json'),'runtime_after':read(RUN/'dependency_after.json'),'config_hashes':read(RUN/'private_config_fingerprints.json'),'helpers_before':read(RUN/'helper_freeze.json'),'launch':read(RUN/'launch.json'),'parent_preflight':read(RUN/'parent_dependency_preflight.json'),'profile_exclusions':[],'scope':'Fresh native GUI/settings/listener admission, then one ordinary enrolled IWER-route Connect; no EnterXR','native_admission':read(RUN/'native_admission.json'),'media_before_disable':read(RUN/'media_before_disable.json'),'media_after_disable':read(RUN/'media_after_disable.json'),'signaling_outcomes_final':read(RUN/'media_outcomes_after_shutdown.json')}
paths=list(source['sha256'])+[str((RUN/p).relative_to(ROOT)).replace('\\','/') for p in ('prepare.py','launch.py','native_observer.py')];fp=q.fingerprint(ROOT,paths,meta)
common={'origin':{'task':'TASK-0032','cycle':11,'commit':'a5d47674615134e88d353cd743f41386b336b79d'},'candidate':source,'reference':None,'domains':['authority','task32_native','task32_browser'],'dependencies':list(meta),'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'dependency_facts':meta,'evidence':{str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in RUN.rglob('*') if p.is_file() and '__pycache__' not in p.parts}}
next(r for r in cp['checks'] if r['check_id']=='T32-native_smoke').update(common,status='FAIL',valid=False,invalidation_reason='Admission and26 helper assertions pass, but actual shutdown callback AttributeError prevents clean full smoke acceptance')
next(r for r in cp['checks'] if r['check_id']=='T32-browser_connect').update(common,status='FAIL',valid=False,invalidation_reason='One Connect produced no catalog, Simulator unavailable then Connection lost; actual safe control response/close metadata not exposed')
cp['checks'].append(dict(common,check_id='T32-native_media_admission',status='PASS_CURRENT',valid=True,invalidation_reason=None,scope='Before cleanup:17-owned/nonfailed/approvedscene/sameeditorservice/gui typedempty/exactWebRTC/PID49100; does not include shutdown correctness or decoded media'))
cp.update(verdict='FAIL',classification='UNKNOWN',first_failed_tier=3,secondary_failure='Native shutdown callback AttributeError observed after first browser failure',overall_qa_complete=False,cumulative_cycle=11,latest_owner_cycles_used=1,automatic_relaunch=False,prior_pass_observations_preserved=True)
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_final.json',cp)
o.save('checkpoint_final_validation.json',{'errors':q.validate_checkpoint(cp),'sha256':o.sha(OUT/'phase_checkpoint_final.json')})
o.save('verdict.json',{'task':'TASK-0032','cycle':11,'verdict':'FAIL','classification':'UNKNOWN','first_failed_tier':3,'first_failed_assertion':'Production Connect must return usable authoritative status/catalog before XR entry','observed':'Simulator unavailable; no catalog; later Connection lost. Demo may still be running.','secondary_failure':{'classification_recommendation':'IMPLEMENTATION_ERROR','boundary':'ParticipantExtension.on_shutdown.finished line107','error':'AttributeError','missing_attribute':'gateway','utc':'2026-10-09T01:14:44Z'},'fresh_python_tests':503,'javascript_tests_reused':44,'fresh_repository_commands':4,'pass_reused':1,'native_helper_assertions_passed':26,'native_media_admission':'PASS_CURRENT','full_native_smoke':'FAIL due actual shutdown callback error','browser_connect_attempts':1,'xr_entry_attempts':0,'selection_or_trial_commands':0,'signaling_attempts':0,'source51_unchanged':True,'prior_qa1154_preserved':True,'prior_binding_probes142_preserved':True,'offline34_seal_preserved':True,'natural_exit':0,'external_owned_cleanup_complete':True,'clean_shutdown_acceptance':False,'grant_remaining_at_stop_seconds':read(RUN/'stop.json')['remaining_seconds'],'no_automatic_twelfth_cycle':True,'recommended_route':'HUMAN_REVIEW_REQUIRED; bounded control hello/status/catalog/transport and shutdown callback lifetime investigation; signaling remains open','browser_score':1})
report='''# TASK-0032 cumulative QA11 - FAIL

**UNKNOWN**, first failed Tier3: production Connect did not provide a usable authoritative catalog/status. Native settings/profile/listener admission now passes. A later actual native shutdown callback AttributeError is a separate release-blocking failure. No retry, EnterXR, selection/trial command or production repair occurred.

## Actual native and browser observations

Pre-scene zero-owned waiting, approved OPENED driving stage, current same-context frame barrier, same sole editor service, EMPTY/no preseed and v4 gateway pass. Before enrollment the public media status reports profile_owned=true, setting_count17, failed=false, stopping=false; diagnostics show scene_admitted=true and no primary/cleanup failure; all ten failure-detail fields null. Runtime readback cloudxr-webrtc. Trusted GUI path has an existing empty DICTIONARY, exact empty dict readback,0 children/array length. Actual49100 listener belongs to Kit25288 and binds0.0.0.0, not loopback-only. No binding/security setting was changed. This is native admission proof, not decoded media or Meta proof.

Owner manually enrolled; actual redirect in tab882453092 observed2026-10-09 01:12:12.638UTC. Exact /participant/?dev=iwer navigation preceded one Connect. Initial post-click snapshot01:13:05.269UTC was pending with disabled controls. The following tool DOM observation showed Simulator unavailable, no catalog and enabled EnterXR. By01:13:53.493UTC the saved DOM/screenshot showed Connection lost. Demo may still be running. No EnterXR or retry was clicked. Public filtered XRView/WebSocket console lists are empty. The unchanged mount source enables EnterXR based on retained sessionId, which suggests some session establishment, but no actual hello/status/catalog response or close code was captured. Do not infer TLS/auth failure, timeout cause, service absence or the exact failed request from generic UI wording.

Native remains EMPTY/IDLE,time0,event0,nonfailed17-owned profile and no display throughout. Operational journal contains only its header; no HMI/logger/trial activity. Parent-owned public get_media_outcomes at startup, native readiness and final shutdown has zero counters/attempts. Therefore no media signaling route/upstream/downstream101 was attempted; QA8 signaling0xC0F22202 remains open. No stream/decoded stereo claim. Ordinary pagehide navigation disposed the client before owned stop01:14:42.582UTC, with103.17309951782227 grant seconds remaining, excluding absolute grant expiry. No hidden-state or auth-body inspection occurred.

## Shutdown error and external cleanup

All26 native helper assertions passed and Kit25288/HTTPSparent27072 exited naturally0. Runtime restoredsystem; GUI shape returned from owned emptyDICTIONARY to the original string-list shape2 children/length2. XR inactive, targeted two-frame barriers, gateway workers/writer/subscription and claim released, stopped timeline and unsaved stage close observed. No owner Save/Don't Save intervention was used for this run.

However console.log275-283 records at01:14:44UTC an asyncio callback failure in ParticipantExtension.on_shutdown.finished, extension.py:107: AttributeError: 'ParticipantExtension' object has no attribute 'gateway'. The callback task result wasTrue, but accessing self.gateway failed. Natural exit0 and helper assertions do not override this actual error. Full native smoke/clean shutdown is FAIL. The earlier public unavailable status/accessor observation cannot prove successful callback completion. Preserve the finite runtime AttributeError; exact attribute-lifetime cause needs investigation and no private inspection was added.

Identity cleanup confirms no remaining owned process or listeners19443/19444/49100, no kills and no owner process touched. Exact launch-matching ephemeral control/interface/proof removed; approved D proof absent. Persistent CA/cert/key/trust unchanged. Source USD SHA22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266 unchanged. Native logs also retain the camera-not-appeared/auto-exposure warning while no client display was connected and extension-reference/frame-in-shutdown warnings. None was suppressed.

## Validation and preservation

Independent frozen gate READY105; external canonical5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a and51-source checkpoint3302e33e84ab14892c01029b242ae849692d7dee06f113f23fff46a981a23085 match. Exactly approved3 native/test paths changed; other48 exact. Four existing conservative offline fingerprints INVALIDATED and rerun: project/USD/full503Python/build PASS. JS44 PASS_REUSED by identical existing fingerprint/runtime provenance, with no retrospective dependency-map narrowing.

Helpers/inputs frozen before launch. All3 public media accessors sampled at beforeopen/afterbarrier/periodic boundary/beforedisable/afterdisable. Bounded parent signaling snapshots retained; runtime/profile/config/helper before/after facts have no exclusions. Source51, protected6777/preexisting1052/acceptedTask6raw1381, refs/index, all1154 prior QA files, diagnostic probes41/50/51, portable-probe12 and offline34 seal remain exact. Previous probe22 is contract evidence only; its owner-assisted shutdown never became native QA acceptance.

Final checkpoint preserves four offline PASS_CURRENT and JS PASS_REUSED plus a narrowly scoped native media-admission PASS_CURRENT. Native smoke is FAIL due shutdown error and browser Connect is FAIL. No overall runtime/media PASS is inferred.

## Required gaps and proposed next plan

Actual browser status/catalog, authenticated upstream/downstream signaling, SDK stream and decoded native cockpit/highway BOTH views, simulated head-look/pinch/PREPARE/START/running/completion/RESET/EXIT-ABORT/reconnect, separate actual installed Meta native validation, remaining native compatibility/audit-fault/regression, security/edge and final confidence are NOT_EXECUTED and block PASS. IWER is not Meta evidence; no physical-headset or real-hand/eye claim. Browser score1/5 for this attempt: manual enrollment works but required control connection/catalog does not.

Recommend HUMAN_REVIEW_REQUIRED. Proposal only: first use retained public control contracts/logs to distinguish hello, initial refresh, catalog and subsequent close; if insufficient, design a strict-development finite outcome record without auth/raw payloads. Separately inspect public extension shutdown callback lifetime and capture safe stable completion dependencies without private registry or new retry. Preserve working typed GUI/settings/listener correction and all TLS/auth/bounds/science. Then fresh independent gates must resume both unresolved control and QA8 media signaling before remaining acceptance. No automatic12, source repair, free probe or Git action. Root owns classification/routing. Full raw evidence remains on disk.
'''
(OUT/'report.md').write_text(report,encoding='utf-8')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';raw=manifest.read_bytes();text=raw.decode();nl='\r\n' if b'\r\n' in raw else '\n'
entry='''### Cumulative QA11 final - FAIL (2026-10-09)

Independent READY105/source51/prior1154 plusprobe142 verified. Fresh503Python/fourcommands
PASS; JS44 exact PASS_REUSED. Native media admission PASS: zero-owned waiting -> exact
OPENEDscene/sameeditorservice/17owned/nonfailed/cloudxr-webrtc/typedemptyGUIDICTIONARY;
actual49100 listener0.0.0.0 ownedKit25288 (notloopback-only). No decodedmedia claim.

Ownerredirect01:12:12.638UTC, exact?dev=iwer thenoneConnect. No catalog; Simulator unavailable,
then Connection lost at01:13:53.493. FirstTier3 failure UNKNOWN; no safe actual response or
closecode exposed. EnterXR notclicked, no retry/trial. Signalingoutcomes zeroattempts; QA8
signaling remainsopen. Stop01:14:42.582 with103.173s grantremaining.

Native26helperassertions passed/naturalKit25288+HTTPS27072 exit0, externalresourcesclean,
no kills, runtime/GUIrestored, unsavedstageclosed, matchingephemeralcredentialsremoved.
BUT actualshutdowncallback01:14:44UTC extension.py107 raised AttributeError missinggateway.
Fullnativesmoke isFAIL despite naturalexit; preserve admissionPASS subset separately.
Source51/prior1154/probe142/offline34/protectedbaseline exact. Allremainingbrowser/media/
participant/separateMeta/native/security/edge/confidence NOT_EXECUTED. qa_cycle_11 report,
verdict/checkpoint/seal final. Recommend HUMAN_REVIEW_REQUIRED with narrow control-boundary
and shutdown-lifetime investigation proposal; no automatic12/source repair/Git.

'''
assert '### Cumulative QA11 final - FAIL' not in text and text.count('## 11. Orchestrator routing decision')==1
manifest.write_bytes(text.replace('## 11. Orchestrator routing decision',entry.replace('\n',nl)+'## 11. Orchestrator routing decision').encode())
o.save('manifest_section10_append_receipt.json',{'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':o.sha(manifest),'section':10})
seal={str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'}
o.save('sealed_hashes.json',seal);print('sealed files',len(seal))
for name in ('report.md','verdict.json','phase_checkpoint_final.json','sealed_hashes.json'):print(name,o.sha(OUT/name))
