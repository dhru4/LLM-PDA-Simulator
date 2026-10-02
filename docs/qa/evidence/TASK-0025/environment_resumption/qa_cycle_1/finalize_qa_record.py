from pathlib import Path
import datetime,hashlib,json,tomllib,subprocess
ROOT=Path.cwd();OUT=ROOT/'docs/qa/evidence/TASK-0025/environment_resumption/qa_cycle_1'
RUN=OUT/'desktop_before/20261002T195023847Z-66df420f9606408ba3fd7af1098d4bc0'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(b):return hashlib.sha256(b).hexdigest()
def write(n,v):(OUT/n).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n',encoding='utf-8')
offline=read(OUT/'offline_summary.json');wrapper=read(RUN/'wrapper_evidence.json');observer=read(RUN/'foundation_observer_evidence.json');cleanup=read(OUT/'post_failure_owned_cleanup_check.json');proof=read(OUT/'shutdown_failure_proof.json')
assert offline['tier1']=='PASS' and wrapper['status']=='FAIL' and wrapper['unexpected_error_count']==4
assert observer['status']=='PASS' and all(c['passed'] for c in observer['checks'])
before=read(OUT/'candidate_fingerprints_before.json');after={p:sha((ROOT/p).read_bytes()) for p in before};assert before==after
write('candidate_fingerprints_final.json',after)
kit=Path('D:/ov/kit-app-template/_build/windows-x86_64/release')
packages=[]
for p in sorted((kit/'extscache').glob('omni.kit.xr*')):
 manifest=p/'config/extension.toml'
 config=tomllib.loads(manifest.read_text())
 packages.append({'path':str(p),'resolved_path':str(p.resolve()),'version':config['package']['version'],'manifest_sha256':sha(manifest.read_bytes()),'dependencies':config.get('dependencies',{})})
write('actual_installed_xr_packages.json',packages)
anchor=Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fdd8-fcf1-7f50-a466-f6613c798d40/xr-task-01-preqa-anchor.json');assert sha(json.dumps(read(anchor),sort_keys=True,separators=(',',':'),ensure_ascii=False).encode())=='3e8f502e4fd28e91e1b186a8250d09c8c7a566fb6eee358700f8fd7479ab73da'
verdict={'schema':'llm_pda_task_0025_qa_cycle_1_verdict_v1','verdict':'FAIL','primary_failure_classification':'ENVIRONMENT_ERROR','tier1':'PASS','tier2_desktop_smoke':'FAIL','tier2_xr_startup':'NOT_EXECUTED','tier3_foundation_acceptance':'NOT_EXECUTED','tier4_repeat_and_desktop_after':'NOT_EXECUTED','failure_gate':'no_unexpected_python_or_kit_errors','unexpected_error_count':4,'failed_vendor_components':['omni.kit.dev.utilities.bundle-0.2.1','omni.kit.debug.python-1.0.2+698af100.wx64.r.cp312'],'actual_errors':['TypeError: remove_window_visibility_changed_callback(): incompatible function arguments; bound method supplied, native API requires int','RuntimeError: logging has already begun; debugger on_shutdown calls debugpy.log_to("") after startup configure ensures logging'],'run_id':wrapper['run_id'],'kit_version':'110.2.0+feature.342835.698af100.gl','runtime_started_utc':wrapper['started_utc'],'runtime_finished_utc':wrapper['finished_utc'],'process_exit_code':wrapper['process_exit_code'],'forced_termination':False,'raw_log_bytes':wrapper['log_copy_bytes'],'raw_log_sha256':sha((RUN/'kit_run.log').read_bytes()),'observational_smoke_checks':'accepted probe and11 observer checks pass; repository source/scene/timeline/reopen-reset/camera/sourceUSD guards pass; complete wrapper FAIL due full shutdown errors','listener_evidence':proof['runtime_owned_tcp_listeners'],'udp_endpoints':proof['runtime_owned_udp_endpoints'],'listener_scope':'loopback debugpy child listeners, not XR; established HTTPS/telemetry distinct; finite OS observation','delayed_remaining_owned_processes':cleanup['remaining_owned_processes'],'installed_genuine_xr_packages':packages,'xr_profiles_and_inactive_state':'NOT_EXECUTED; genuine XR app never launched after desktop required-tier failure','headset_frontend_gaze_remote_scientific_trials':'OUT_OF_SCOPE / NOT_EXECUTED','source_candidate_and_anchor_unchanged':True,'source_usd_saved':False,'minimum_external_action':'Resolve both installed baseline vendor full-shutdown incompatibilities through an Orchestrator-approved supported environment remedy, then new frozen gate and independent QA. No safe configuration-only remedy established by QA; do not remove full shutdown, ignore errors, silently drop baseline dependencies, or patch vendor code in this QA task.','report':str((OUT/'qa_report.md').relative_to(ROOT))}
write('qa_verdict.json',verdict)
report='''FAIL — TASK-0025 QA cycle 1 (2026-10-02).

ENVIRONMENT_ERROR. Required desktop full-shutdown smoke failed before XR startup.
Fresh independent frozen gate PRE_QA_READY (15 obligations), app validator,17 foundation tests,
project/USD validators, all347 regressions,normal extension build,and both actual-path dryruns passed.
No reused PASS checkpoint. Independent source normalization/protected scope/anchor checks passed.
Genuine XR packages now exist (core/UI109.0.0,CloudXR6.0.7); package resolution is not this failure.

Run20261002T195023847Z-66df420f9606408ba3fd7af1098d4bc0 used actual repository desktop0.1.0,
Kit110.2.0+feature.342835.698af100.gl,simulator0.8.0. Accepted probe plus11 extra observational checks
passed: repo app/module paths, scene/camera/stable prims,timeline play/stop,stage reopen/reset,
camera local-transform parity,sourceUSD unchanged,all approvedguardflagsfalse,desktopXRdisabled.
Normal full shutdown was exercised (app.fastShutdown=false), natural main exit0,stage close,
postquit/preshutdown andQAobserverrelease2->0 passed; this alone does not establish clean shutdown.

The unchanged wrapper no_unexpected_python_or_kit_errors assertion failed with4 unexpected lines:
1. Installed omni.kit.dev.utilities.bundle0.2.1 on_shutdown extension.py:88 passes a bound method
   into remove_window_visibility_changed_callback; native API requires an integer handle.
   TypeError: remove_window_visibility_changed_callback(): incompatible function arguments.
2. Installed omni.kit.debug.python1.0.2 on_shutdown python.py:184 calls debugpy.log_to("").
   debugpy.configure already began logging at startup; server/api.py:71 explicitly rejects another
   log_to call. RuntimeError: logging has already begun.
Each exception also generated an omni.ext.plugin shutdown_extensions failure line. Full raw log,
1015668bytes,is preserved. Graphics live-device refcount9 and existing vendor object-reference
warnings also remain; QA did not dismiss those as proof of complete resource release.

Sampled OS owned-process/network evidence distinguishes loopback LISTENING sockets of the genuine
baseline debugpy child (127.0.0.1:3000 and51730) from established HTTPS/telemetry connections.
No UDP endpoints were sampled. Immediate parent-exit snapshot included a transient owned telemetry
child; delayed identity-checked observation found0remaining among34observed owned process identities.
No forced termination or cleanup of unrelated processes occurred. This is finite listener/process
observation, not an XR/world-command capability or native-handler isolation claim.

Strict tier progression stopped. XR startup, all5XRenabled/base/runtime-settings reuse, actual profile
states/current-profile/XRinactive, XR native shutdown, repeated startup and desktop-after checks are
NOT_EXECUTED. No XRprofile/session/headset, scientifictrial/recording, frontend/gaze/remoteTask2,
sourceUSDsave, packageinstall, productionrepair or sourcecode change was performed byQA.
This controlled preference/profile-off QA run does not validate saved-user defaults or hardware.
Candidate source/accepted baseline and external anchor fingerprints stayed unchanged.

Evidence: offline_summary.json; independent_scope_proof.json; candidate_fingerprints_final.json;
qa_verdict.json; actual_installed_xr_packages.json; shutdown_failure_proof.json;
minimum_failure_excerpt.log; runtime_wrapper_delta.diff; and desktop_before/<runID>/full wrapper,
probe,lifecycle,foundation observer,graph/settings,network snapshots and stable completekit_run.log.
Only a dated cycle1 resumption subsection was appended to task manifest section10; cycle0failure
and earlier implementation evidence remain intact.

Minimum external action: resolve both installed baseline vendor full-shutdown incompatibilities with
a supported environment remedy approved by the Orchestrator, then new anchored gate and independent
QA. QA has established no safe setting-only remedy. Do not weaken shutdown/error gates,silently
removebaseline dependencies or patchvendorcode. Root owns investigation/routing and researcher handoff.
'''
# Normalize human-readable spacing in the report.
report=report.replace('app validator,17','app validator, 17').replace('all347','all 347').replace('passed: repo','passed: repo').replace('Run2026','Run 2026').replace('plus11','plus 11').replace('with4','with 4').replace('1015668bytes','1,015,668 bytes').replace('refcount9','refcount 9').replace('and51730','and 51730').replace('0remaining','0 remaining').replace('among34observed','among 34 observed').replace('all5XRenabled','all 5 XR enabled')
(OUT/'qa_report.md').write_text(report,encoding='utf-8')
manifest=ROOT/'docs/tasks/active/TASK-0025-xr-task-01-app-foundation.md';original=manifest.read_bytes();pos=original.index(b'## 11. Orchestrator routing decision')
appendix='''### Environment acceptance resumption QA - 2026-10-02 (cycle 1)

**QA Agent status:** Independent cycle 1 completed; stopped at desktop full-shutdown failure  
**QA cycle:** 1  
**Overall verdict:** FAIL  
**Failure classification recommendation:** `ENVIRONMENT_ERROR`

The independently received canonical anchor digest
`3e8f502e4fd28e91e1b186a8250d09c8c7a566fb6eee358700f8fd7479ab73da`, exact tuple and
all 15 frozen obligations verified; fresh `PRE_QA_READY`. All offline checks independently rerun:
application validator, 17 foundation tests, project/USD validation, all 347 tests, normal extension
build and desktop/XR actual-path dry runs exited 0. Normal ZIP SHA-256 remains
`584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4`. No PASS reused.

Real desktop run `20261002T195023847Z-66df420f9606408ba3fd7af1098d4bc0` selected the repository
base app 0.1.0 and simulator 0.8.0 on Kit `110.2.0+feature.342835.698af100.gl`.
Accepted probe and 11 additional observer checks passed: source provenance, scene/prims/camera,
timeline play/stop, stage reopen/reset, camera transform parity, source USD bytes, approved false
guards and desktop XR isolation. Full shutdown (`app.fastShutdown=false`) was actually executed.
Stage close, lifecycle events, QA observers 2 -> 0 and natural main exit 0 passed.
The overall wrapper is FAIL because `no_unexpected_python_or_kit_errors=false` (4 unexpected lines).

Two installed baseline vendor shutdown exceptions are independently confirmed:

- `omni.kit.dev.utilities.bundle-0.2.1`, `extension.py:88`: a bound method is passed to
  `remove_window_visibility_changed_callback`; the actual native API requires an integer handle.
  `TypeError: remove_window_visibility_changed_callback(): incompatible function arguments`.
- `omni.kit.debug.python-1.0.2+698af100.wx64.r.cp312`, `python.py:184`:
  `debugpy.log_to("")` runs after startup `debugpy.configure` has begun logging.
  `debugpy/server/api.py:71` raises `RuntimeError: logging has already begun`.
- Each emitted an additional `omni.ext.plugin` `shutdown_extensions` failure line.

The complete stable raw log (1,015,668 bytes) and minimum tracebacks are retained. Graphics live-device
refcount 9 and vendor extension-object reference warnings are retained without claiming clean resource
release. Sampled process-owned TCP LISTENING endpoints belong to baseline debugpy on loopback ports
3000 / 51730; ESTABLISHED HTTPS/telemetry and loopback connections are separate observations.
No UDP endpoints were sampled. A transient telemetry child remained at immediate main exit; a later
creation-time/identity-checked observation found no remaining process among 34 observed owned identities.
No forced termination, unrelated process cleanup, or XR/world-command listener inference occurred.

Genuine XR packages now exist; their actual paths/manifest SHA-256s/dependencies are recorded.
Strict QA stopped at required desktop Tier 2 failure. XR startup, genuine five-enabled/base reuse,
actual disabled profiles/current-profile/XR-inactive state, native XR shutdown, foundation Tier 3,
repeat/desktop-after Tier 4 checks are `NOT_EXECUTED`. Missing XR dependencies no longer describe this
cycle's failure. No profile/session/hardware, participant/scientific trial/recording, frontend/gaze/
remote Task 2, source USD save or package installation was attempted by QA.
Controlled QA preferences/guards do not validate normal saved-user defaults. Full StudyService trial
or physics/hardware acceptance is not claimed. Candidate source, protected domains, external app and
approved anchor remain unchanged; earlier cycle 0 and implementation evidence is preserved.

Evidence: `docs/qa/evidence/TASK-0025/environment_resumption/qa_cycle_1/` with `qa_verdict.json`,
`qa_report.md`, `offline_summary.json`, `shutdown_failure_proof.json`, `minimum_failure_excerpt.log`,
`actual_installed_xr_packages.json`, exact wrapper delta, source fingerprints and real-run full logs.
Minimum external action: resolve both installed vendor shutdown incompatibilities through an
Orchestrator-approved supported environment remedy, then a new frozen gate and independent QA.
No safe configuration-only remedy is established by QA. Do not ignore errors, remove full shutdown,
silently drop baseline dependencies, or patch vendor code within this QA cycle. Orchestrator owns routing.

'''
newline=b'\r\n' if b'\r\n' in original else b'\n';insert=appendix.encode().replace(b'\n',newline);updated=original[:pos]+insert+original[pos:];manifest.write_bytes(updated);assert manifest.read_bytes()[:pos]==original[:pos] and manifest.read_bytes()[pos+len(insert):]==original[pos:]
write('manifest_append_proof.json',{'only_dated_subsection_in_section_10_appended':True,'all_prior_manifest_bytes_preserved':True,'original_sha256':sha(original),'updated_sha256':sha(updated),'prefix_sha256':sha(original[:pos]),'suffix_sha256':sha(original[pos:])})
print('FAIL ENVIRONMENT_ERROR; two distinct vendor shutdown exceptions; new cycle1 subsection only; XR/later checks NOT_EXECUTED')
