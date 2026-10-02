from pathlib import Path
import hashlib,json,re
ROOT=Path.cwd();OUT=ROOT/'docs/qa/evidence/TASK-0025/environment_resumption/qa_cycle_3'
DESKTOP=OUT/'desktop_before/20261002T203354697Z-bcfebd80cad84ae0bf906b050adca38f'
XR=OUT/'xr_first/20261002T203433775Z-9622e8a59ee04a48aaac1695ed45c004'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n',encoding='utf-8')
dw=read(DESKTOP/'wrapper_evidence.json');da=read(DESKTOP/'task_local_exception_assessment.json');w=read(XR/'wrapper_evidence.json');a=read(XR/'task_local_exception_assessment.json');obs=read(XR/'foundation_observer_evidence.json');probe=read(XR/'kit_probe_evidence.json');life=read(XR/'kit_lifecycle_evidence.json');dg=read(DESKTOP/'extension_graph_and_settings.json');xg=read(XR/'extension_graph_and_settings.json')
oldg=read(ROOT/'docs/qa/evidence/TASK-0025/environment_resumption/qa_cycle_1/desktop_before/20261002T195023847Z-66df420f9606408ba3fd7af1098d4bc0/extension_graph_and_settings.json');assert dg['protected_base_settings']==oldg['protected_base_settings']
differences={k:{'desktop':dg['protected_base_settings'].get(k),'xr':xg['protected_base_settings'].get(k)} for k in xg['protected_base_settings'] if dg['protected_base_settings'].get(k)!=xg['protected_base_settings'].get(k)}
enabled=lambda g:[e for e in g['installed_extensions'] if e['enabled']]
desktop_names={e['name'] for e in enabled(dg)};xr_names={e['name'] for e in enabled(xg)}
lines=(XR/'kit_run.log').read_text(encoding='utf-8-sig',errors='replace').splitlines()
start=next(i for i,x in enumerate(lines) if "[Error] [carb.scripting-python.plugin] AttributeError: 'carb.eventdispatcher._eventdispatcher.ObserverGuard' object has no attribute 'unsubscribe'" in x)
end=next(i for i in range(start+1,len(lines)) if '[Error] [omni.ext.plugin] Failed while calling `shutdown_extensions`' in lines[i])
newvendor={'vendor_package':'omni.kit.scene_view.xr_utils-1.0.2+698af100','start_line_1based':start+1,'end_line_1based':end+1,'complete_raw_block':lines[start:end+1]}
write(OUT/'new_vendor_shutdown_failure.json',newvendor)
network=read(XR/'owned_process_network_snapshots.json');endpoints=sorted(set(e for s in network for e in s['endpoints']));listeners=[e for e in endpoints if 'LISTENING' in e];udp=[e for e in endpoints if e.strip().startswith('UDP')]
hist={p['pid']:p for s in network for p in s['observed_owned_history']};listener_processes=[{'line':e,'owner':hist.get(int(e.split()[-1]))} for e in listeners]
reg=[c for c in obs['checks'] if c['name'].startswith(('exact_genuine_xr_versions','one_existing_vendor_extension_owner_each','single_core_component_registration_set','single_stage_tool_and_gui_set'))]
profiles=[s for s in obs['samples'] if 'profiles' in s]
summary={'verdict':'FAIL','primary_classification_recommendation':'ENVIRONMENT_ERROR','additional_open_issue':'Protected base settings semantic comparison requires Research diagnosis; possible comparison assumptions or inheritance differences, not silently waived.','offline':'PASS_CURRENT','new_exact_probe_guard_verified':True,'exception_evaluator_selftests':12,'desktop_before_task_local':da,'XR_task_local':a,'XR_wrapper_failed_gates':[k for k,v in w['pass_gates'].items() if not v],'XR_original_checks':probe['checks'],'XR_probe_cleanup':probe['cleanup'],'XR_lifecycle':life,'XR_observer_checks':obs['checks'],'XR_actual_profile_samples':profiles,'protected_settings_differences':differences,'enabled_graph_added_names':sorted(xr_names-desktop_names),'enabled_graph_missing_desktop_names':sorted(desktop_names-xr_names),'actual_enabled_graph_desktop':enabled(dg),'actual_enabled_graph_XR':enabled(xg),'actual_registration_checks_before_abort':reg,'listeners':listener_processes,'owned_udp_samples':udp,'new_vendor_shutdown_error':newvendor,'repeat_reenable':'NOT_EXECUTED','desktop_after':'NOT_EXECUTED','manual_acceptance':'NOT_EXECUTED','hardware_frontend_gaze_remote_trials':'OUT_OF_SCOPE_NOT_EXECUTED','source_usd_sha256':sha(ROOT/'scenes/highway_v4_physics.usda'),'kit_log_sha256':sha(XR/'kit_run.log'),'kit_log_bytes':(XR/'kit_run.log').stat().st_size,'runtime_stopped':True,'no_additional_fix_or_retry':True}
write(OUT/'qa_verdict.json',summary)
(XR/'observer_used.py').write_bytes((OUT/'foundation_observer_probe.py').read_bytes())
guide='''# Exact profile-off manual launch / reproduction

These commands reproduce the tested guarded configuration; they are not an acceptance claim. Current cycle 3 is FAIL. No profile, headset, CloudXR client, remote commands or trial may be activated in this scoped review. Runtime defaults with saved user preferences have not been validated.

From `D:/ov/LLM-PDA-Simulator`, first inspect each production launcher argv without starting Kit:

```powershell
python tools/launch_simulator.py --kit-root "D:/ov/kit-app-template/_build/windows-x86_64/release" --mode desktop --dry-run
python tools/launch_simulator.py --kit-root "D:/ov/kit-app-template/_build/windows-x86_64/release" --mode xr --dry-run
```

For profile-off manual XR review, construct the original production launcher argv and append the exact approved guard values. Review this as a reproduction command, not a request to resume the failed QA tier:

```powershell
$xrArgv = @(python tools/launch_simulator.py --kit-root "D:/ov/kit-app-template/_build/windows-x86_64/release" --mode xr --dry-run | ConvertFrom-Json)
$xrGuardFlags = @(
  '--/app/extensions/registryEnabled=false',
  '--/app/settings/loadUserConfig=false',
  '--/app/settings/persistent=false',
  '--/app/extensions/generateVersionLock=false',
  '--/app/fastShutdown=false',
  '--/xr/persistence/enabled=false',
  '--/xr/profile/vr/enabled=false',
  '--/xr/profile/ar/enabled=false',
  '--/xr/profile/tabletar/enabled=false'
)
$xrArguments = @($xrArgv[1..($xrArgv.Count - 1)]) + $xrGuardFlags
& $xrArgv[0] @xrArguments
```

The argv supplies three `--ext-folder` locations: runtime `exts`, runtime `extscache`, repository `apps`, plus repository extension `devPaths` and `--enable llm_pda.simulator`. QA additionally pinned `--enable llm_pda.simulator-0.8.0`, set a unique per-run full log, and loaded an evidence-only observer. No normal production launcher changes were made.

To reproduce the exact observer run after appropriate Orchestrator routing, use the preserved strict wrapper with a fresh evidence directory (never overwrite prior runs):

```powershell
pwsh -NoProfile -File docs/qa/evidence/TASK-0025/environment_resumption/qa_cycle_3/run_foundation_smoke.ps1 -Experience "D:/ov/LLM-PDA-Simulator/apps/llmpda.sim.xr.kit" -EvidenceRoot "docs/qa/evidence/TASK-0025/environment_resumption/qa_cycle_3/manual_reproduction" -Mode xr
```

For visual review, keep every XR profile disabled. Open `scenes/highway_v4_physics.usda` from the normal file UI, inspect the saved driver camera, and do not save source USD, activate a profile/session or run a study trial. Close normally through the UI to exercise full shutdown. Record errors and do not convert exit code 0 into an error-free PASS. For desktop reproduction use the same guard flags with mode desktop / repository `apps/llmpda.sim.kit`. Current required repeat and desktop-after confidence were not executed because XR failed.
'''
(OUT/'manual_profile_off_launch.md').write_text(guide,encoding='utf-8')
report=f'''# TASK-0025 independent QA cycle 3 — 2026-10-02

Overall verdict: **FAIL**. Primary recommendation: **ENVIRONMENT_ERROR** for a newly executed genuine XR transitive vendor shutdown failure. Protected-setting interpretation is a separate open diagnosis. Runtime is stopped; no fixes, repeat/re-enable, desktop-after or later tier were run after failure. Orchestrator owns automatic routing under the separately authorized resumed allowance; historical cycle 2 FAIL remains unchanged.

The approved anchor, caller-supplied SHA-256 `3e8f502e4fd28e91e1b186a8250d09c8c7a566fb6eee358700f8fd7479ab73da`, exact approval tuple/candidate equality and all15 obligations passed independently. The corrected probe SHA-256 `7c7b4e7d7ddcb1a2411716a03cfee21c744f96662600f642313254799a52694e` differs from the preserved cycle2 probe only by the explicitly authorized string-type guard. Fresh application validation17, foundation tests17, project/USD validation, all347 unit tests, deterministic extension build and desktop/XR dry runs PASS_CURRENT. All12 exact-exception evaluator positive/negative self-tests pass. Exact command exits/argv/full offline logs: `offline_summary.json`; no prior automated PASS reused.

| Genuine runtime run | Task-local verdict | Raw strict wrapper | Result |
| --- | --- | --- | --- |
| desktop-before `{dw['run_id']}` | PASS | FAIL, exact approved4lines | Functional/observer PASS, 3stable frames, natural exit0, zero owned processes, unchanged source/runtime |
| XR-first `{w['run_id']}` | FAIL | FAIL, 7error lines | Protected-setting assertion, new vendor teardown error, natural exit1; stopped |
| Repeat/re-enable and desktop-after | NOT_EXECUTED | NOT_EXECUTED | Tier progression stopped on XR failure |

Both runs used Kit110.2.0+feature.342835.698af100.gl, source extension0.8.0, repository base `llmpda.sim-0.1.0`, the saved highway scene and the same explicit guarded flags with full shutdown. Each before/after SHA-256 set matches ({a['facts']['fingerprint_count']} records), including source/config/native XR package trees, the approved clean-main runtime identities, all212 package entries/manifests, all68 kernel configs, Kit executable, source USD, tracked repository artifacts and normal extension ZIP. No install/update, source/vendor/general-QA/governance edit or source USD save occurred. Only authorized QA-section append and task evidence were written after runtime.

XR reached app-ready at5.345s. It genuinely enabled the five declared NVIDIA packages: core, UI profile, UI viewport and UI stage109.0.0; CloudXR6.0.7 (`+109.0.2.wx64.r.cp312`). Transitive OpenXR and SimulatedXR109.0.0 are enabled; their availability is not hardware simulation/validation evidence. Full version/path/build metadata and all other transitive selections are preserved in `extension_graph_and_settings.json` and `qa_verdict.json`. Repository `apps/llmpda.sim.xr.kit`, base `apps/llmpda.sim.kit` and extension source were actually selected. In startup, stage-open and after-reset samples, actual profiles ar/tabletar/vr were disabled, current profile empty, XR/display/viewport inactive, systems OpenXR/SimulatedXR registered. No session/profile was activated. The guarded runtime does not establish saved-user normal defaults.

Every original required smoke check passed before the late observation assertion. Scene loaded; required prims were valid; timeline played/stopped; stage reopened/reset with stopped time0 and preserved driver-camera transform. Source USD SHA-256 remains `{summary['source_usd_sha256']}`. This proves timeline/stage operations, not full StudyService START/RESET/ABORT, trials, physics/hardware/scientific acceptance or participant logging.

Existing Python registration inspection found one instance each of the four vendor extension owners, one core component set (4), one stage tool set (6) and one GUI layer set (3); no Task1-added owner duplicates were observed in those inspected objects. The same checks were reached again during cleanup after the failed setting assertion. Complete three-frame registration/settings snapshots did not finish; repeat startup/re-enable was not performed. Native internal callback/handler cardinalities were not queried and are not asserted. Process-owned snapshots show only loopback TCP LISTENING ports3000 and49409 on the vendor Python child; established HTTP/telemetry connections are kept separate, with no UDP sampled. This does not prove CloudXR/control-listener or remote-command capability.

The failed assertion `no_unapproved_protected_base_override_stable_frame_1` found:

- `/app/font/file`: XR literal `${{fonts}}/OpenSans-SemiBold.ttf` versus resolved desktop font path. Effective token equivalence is not established by this literal comparison.
- `/app/environment/name`: XR `default` versus desktop `LLM PDA Simualator`.
- `/app/exts/enabled`: XR omits `omni.anim.curve.core-1.6.0` and moves the simulator pin to the beginning. Actual enabled graph and complete list differences are preserved for semantic diagnosis; string/list equivalence has not been silently assumed.
- `/app/window/title`: explicitly approved `LLM-PDA Simulator XR` versus original title.

Fresh desktop protected settings equal the cycle1 reference exactly. `/rtx/ecoMode/enabled` remains true in XR. Whether the non-title differences reflect intrinsic composed-app semantics or unacceptable inheritance requires Research diagnosis; QA does not waive them or repair production. Exact compared values and full enabled graph are in `qa_verdict.json`.

During full XR shutdown at20:36:36Z/run122.778s, new error: `AttributeError: 'carb.eventdispatcher._eventdispatcher.ObserverGuard' object has no attribute 'unsubscribe'`. Stack: installed `omni.kit.scene_view.xr_utils-1.0.2+698af100/omni/kit/scene_view/xr_utils/sceneview_manager.py(114): _shutdown_extension`, then `extension.py(29): on_shutdown`, kernel `_internal.py(261)/(375)`. Propagation names the same package. Exact complete block at loglines{start+1}–{end+1}: `new_vendor_shutdown_failure.json`. This is not one of the owner-approved signatures and independently blocks acceptance even if the protected comparison were later revised. Seven raw error lines are the probe failure, this new exception/propagation pair and the two previously approved exception/propagation pairs. The exact evaluator correctly rejects XR: failed functional finalization, natural exit1, new error and incomplete stable samples. No exception was broadened or globally suppressed.

RTX cold PSO compilation delayed rendering for approximately100s; it completed within the unchanged300s bound. There was no forced termination. XR stage closed, lifecycle pre/post markers observed, QA observers2→0, but timeline cleanup finalization is false because the same failed observation hook ran again. Delayed PID-plus-creation-time verification found zero remaining of{a['facts']['owned_identity_count']} recorded owned process identities. Graphics/resource warnings remain in the full raw logs; complete resource cleanup is not claimed. XR raw log `{XR.relative_to(ROOT).as_posix()}/kit_run.log`: {summary['kit_log_bytes']} bytes, SHA-256 `{summary['kit_log_sha256']}`.

Minimum next action: Research inspect the genuine scene-view teardown API/config/compatibility and the composed-app setting/lock semantics. No supported remedy is claimed yet; no vendor patch, package change, protected source change or further runtime is authorized by QA. Exact profile-off launch/guard/reproduction commands and limitations are in `manual_profile_off_launch.md`. Task1 acceptance, merge, release and Task2 remain unauthorized by this FAIL.
'''
(OUT/'qa_report.md').write_text(report,encoding='utf-8')
manifest=ROOT/'docs/tasks/active/TASK-0025-xr-task-01-app-foundation.md';old=manifest.read_bytes();marker=b'\n## 11. Orchestrator routing decision';assert old.count(marker)==1
addition=f'''\n### Explicit resumption: independent QA cycle 3 - 2026-10-02\n\n**Overall verdict: FAIL. Primary recommendation: ENVIRONMENT_ERROR.**\nIndependent anchored readiness, fresh application/project/USD checks, 17foundation\ntests, all347 tests, build/dry runs and 12exact-exception self-tests PASS.\nThe supplied cycle3 observer is independently verified as only the authorized\nstring-type guard; historical cycle2 artifacts remain unchanged.\n\nDesktop-before `{dw['run_id']}` qualified PASS\nunder the exact owner exception, with functional/observer PASS, 3stable frames,\nnatural exit0, unchanged fingerprints and zero owned processes. Raw strict FAIL\nwith the exact vendor4lines remains separately preserved.\n\nGenuine XR-first `{w['run_id']}` enabled the\nrepository XR/base/source extension and all5real vendors plus OpenXR/SimulatedXR\nat recorded versions. Actual ar/tabletar/vr profiles stayed disabled, current\nprofile empty and XR/display/viewport inactive through stage-open/reset. All\noriginal functional checks passed before protected-setting comparison failed\n(font token versus resolved path, environment name, enabled-lock list, approved\ntitle). Those semantics require diagnosis; no silent equivalence was assumed.\nOne each of4vendor Python extension owners, core components4, stage tools6/GUI3\nwere observed, but complete stable snapshots/repeat are unexecuted.\n\nFull XR shutdown exposed a new unapproved real vendor AttributeError:\n`ObserverGuard` has no `unsubscribe`, in `omni.kit.scene_view.xr_utils-1.0.2+698af100`\n`sceneview_manager.py:114` / `extension.py:29`. Natural exit1; seven raw errors;\nexception evaluator FAIL. This independently blocks acceptance. Stage closed,\nQA observers2->0, zero owned processes, all source/runtime fingerprints unchanged.\nRepeat/re-enable, desktop-after confidence and later tiers remain NOT_EXECUTED.\nNo further fix, install/update or runtime was attempted.\n\nDetails/actual graphs/settings, exact error stack, full logs and manual profile-off\nguard commands: `docs/qa/evidence/TASK-0025/environment_resumption/qa_cycle_3/qa_report.md`,\n`qa_verdict.json`, `new_vendor_shutdown_failure.json`, `manual_profile_off_launch.md`.\nOrchestrator owns automatic routing under the separate resumed allowance.\nThis FAIL grants no acceptance, merge, hardware capability, trial or Task2 claim.\n\n'''.encode()
new=old.replace(marker,addition+marker);assert new.replace(addition,b'',1)==old;manifest.write_bytes(new)
write(OUT/'manifest_section10_append_proof.json',{'only_section10_appended':True,'all_previous_manifest_bytes_preserved':True,'before_sha256':hashlib.sha256(old).hexdigest(),'after_sha256':sha(manifest)})
print(json.dumps({'verdict':'FAIL','classification':'ENVIRONMENT_ERROR','report':str(OUT/'qa_report.md'),'new_vendor_error_block':str(OUT/'new_vendor_shutdown_failure.json'),'manual_guard_commands':str(OUT/'manual_profile_off_launch.md'),'section10_only':True},indent=2))
