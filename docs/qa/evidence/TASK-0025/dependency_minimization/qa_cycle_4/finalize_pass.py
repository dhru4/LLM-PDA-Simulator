from pathlib import Path
import datetime,hashlib,json,re,subprocess,tomllib
ROOT=Path.cwd();OUT=ROOT/'docs/qa/evidence/TASK-0025/dependency_minimization/qa_cycle_4'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,v):p.write_text(json.dumps(v,indent=2,sort_keys=True)+'\n',encoding='utf-8')
labels=['desktop_before','xr_first','xr_repeat','desktop_after'];runs={};first=None
for label in labels:
 paths=[p for p in (OUT/label).iterdir() if p.is_dir()];assert len(paths)==1;run=paths[0]
 before=read(OUT/label/'fingerprints_before.json');after=read(OUT/label/'fingerprints_after.json');assert before==after
 if first is None:first=before
 assert first==before==after
 w=read(run/'wrapper_evidence.json');a=read(run/'task_local_exception_assessment.json');o=read(run/'foundation_observer_evidence.json');g=read(run/'extension_graph_and_settings.json');s=read(run/'stable_registration_samples.json');c=read(run/'delayed_owned_cleanup.json');p=read(run/'kit_probe_evidence.json')
 assert a['verdict']=='PASS' and w['status']=='FAIL' and w['unexpected_error_count']==4 and len(a['matched_signatures'])==2 and w['process_exit_code']==0
 assert o['status']=='PASS' and p['status']=='PASS' and len(s)==3 and not c['remaining_owned_processes']
 network=read(run/'owned_process_network_snapshots.json');endpoints=sorted(set(e for n in network for e in n['endpoints']));history={item['pid']:item for n in network for item in n['observed_owned_history']}
 listeners=[{'endpoint':e,'owner':history.get(int(e.split()[-1]))} for e in endpoints if 'LISTENING' in e];udp=[e for e in endpoints if e.strip().startswith('UDP')]
 enabled=[e for e in g['installed_extensions'] if e['enabled']]
 source_start_count=sum('[ext: llm_pda.simulator-0.8.0] startup' in x for x in (run/'kit_run.log').read_text(encoding='utf-8-sig',errors='replace').splitlines());assert source_start_count==1
 core_events={text:sum(text in line for line in (run/'kit_run.log').read_text(encoding='utf-8-sig',errors='replace').splitlines()) for text in ['creating XRCore singleton','deleting XRCore singleton']}
 runs[label]={'run_id':w['run_id'],'directory':run.relative_to(ROOT).as_posix(),'task_local_verdict':a['verdict'],'raw_strict_wrapper_verdict':w['status'],'raw_error_count':4,'exact_existing_exception_blocks':2,'natural_exit_code':0,'forced_termination':False,'source_runtime_fingerprints_equal':True,'fingerprint_count':len(before),'remaining_owned_processes':0,'owned_identity_count':c['owned_identity_count'],'functional_probe_checks':p['checks'],'observer_check_count':len(o['checks']),'stable_snapshot_count':3,'actual_enabled_package_count':len(enabled),'actual_enabled_packages':enabled,'profile_samples':[x for x in o['samples'] if 'profiles' in x],'single_source_extension_startup_log_count':source_start_count,'core_singleton_log_counts':core_events,'registration_owners_samples':[x['existing_vendor_registration_owners'] for x in s],'omitted_package_enabled_ids':s[0]['omitted_package_enabled_ids'],'font_comparison':s[0]['font_comparison'],'actual_runtime_services':s[0].get('available_runtime_services',[]),'listeners':listeners,'owned_udp_samples':udp,'full_log_sha256':sha(run/'kit_run.log'),'full_log_bytes':(run/'kit_run.log').stat().st_size,'raw_error_lines':w['unexpected_error_lines'],'assessment':a,'lifecycle':w['lifecycle']}
 (run/'observer_used.py').write_bytes((OUT/'foundation_observer_probe.py').read_bytes())
fresh={p:sha(Path(p)) for p in first};assert fresh==first
write(OUT/'final_source_runtime_fingerprints.json',fresh)
assert subprocess.check_output(['git','branch','--show-current'],cwd=ROOT).decode().strip()=='xr/task-01-app-foundation'
assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT).decode().strip()=='f34eecfd766dad50f2775a24645e18f7e5e0e1f0'
protected=['extension','scenes','scenarios','conditions','tools/qa','tools/memory','AGENTS.md','docs/XR_WEBXR_GOVERNANCE.md','PROJECT_RULES.md','docs/DEVELOPMENT_WORKFLOW.md','docs/TEST_MATRIX.md','docs/RELEASE_PROCESS.md']
assert not subprocess.check_output(['git','diff','ed505ed37ea917c95188d1f9576020e803150406','--',*protected],cwd=ROOT)
assert not subprocess.check_output(['git','diff','f34eecfd766dad50f2775a24645e18f7e5e0e1f0','--','apps/llmpda.sim.kit','apps/application_provenance.json','tools/launch_simulator.py'],cwd=ROOT)
spec=read(OUT.parent/'orchestrator/approved_application_spec.json');actual=tomllib.loads((ROOT/'apps/llmpda.sim.xr.kit').read_text());assert {k:actual[k] for k in ('dependencies','settings')}==spec
before_desktop=read(Path(runs['desktop_before']['directory'])/'extension_graph_and_settings.json');after_desktop=read(Path(runs['desktop_after']['directory'])/'extension_graph_and_settings.json');assert before_desktop['protected_base_settings']==after_desktop['protected_base_settings']
selection=lambda graph:{e['name']:{'id':e['id'],'package_id':e['package_id'],'path':str(Path(e['path']).resolve()).lower()} for e in graph['installed_extensions'] if e['enabled']}
assert selection(before_desktop)==selection(after_desktop) and len(selection(before_desktop))==205
x1=read(Path(runs['xr_first']['directory'])/'extension_graph_and_settings.json');x2=read(Path(runs['xr_repeat']['directory'])/'extension_graph_and_settings.json');assert selection(x1)==selection(x2) and len(selection(x1))==209
additions={n:v for n,v in selection(x1).items() if n not in selection(before_desktop)};assert set(additions)=={'llmpda.sim.xr','omni.kit.xr.core','omni.kit.xr.system.openxr','omni.kit.xr.cloudxr'}
hashes={n:sha(ROOT/n) for n in ['apps/llmpda.sim.kit','apps/llmpda.sim.xr.kit','apps/application_provenance.json','tools/launch_simulator.py','tools/validate_applications.py','tests/test_xr_application_foundation.py','dist/llm_pda.simulator-0.8.0.zip','docs/XR_WEBXR_GOVERNANCE.md','scenes/highway_v4_physics.usda']}
facts={'verdict':'PASS','task':'TASK-0025 / XR workstream Task1 r2 bounded minimal profile-off application foundation','branch':'xr/task-01-app-foundation','pre_existing_HEAD':'f34eecfd766dad50f2775a24645e18f7e5e0e1f0','owner_anchor_canonical_sha256':'eac7b49a814f460f73532f1ae6cd81380d1aafc6e62033e216c89d9eb0da14e5','frozen_obligations':20,'offline_status':'PASS_CURRENT','no_reused_offline_checks':True,'runtime_runs':runs,'all_four_runs_before_after_final_fingerprints_equal':True,'runtime_fingerprint_records':len(first),'cache_package_count':212,'kernel_config_count':68,'desktop_package_parity':205,'current_lock_selection_parity':26,'XR_enabled_total':209,'XR_actual_additions_over_desktop':additions,'desktop_before_after_protected_settings_and_selection_equal':True,'XR_first_repeat_selection_equal':True,'source_artifact_sha256':hashes,'all_protected_git_diffs_empty':True,'approved_exact_spec_equal':True,'existing_exception_scope_unchanged':True,'in_process_extension_hot_reenable':'NOT_EXECUTED; separate application startup/full shutdown/restart is applicable to this app-only Task1','native_handler_callback_cardinalities':'NOT_QUERIED_NOT_ASSERTED','normal_saved_user_configuration':'NOT_TESTED','future_version_lock_enforcement':'NOT_ESTABLISHED; current IDs/paths validated','loaded_font_face_and_consumer_timing':'NOT_TESTED; canonical referenced path/file bytes validated','full_NVIDIA_five_extension_streaming_deployment':'NOT_VALIDATED; approved r2 bounded inference only','hardware_stereo_frontend_gaze_participant_remote_trials':'OUT_OF_SCOPE_NOT_EXECUTED','reference_109_0_3_environment':'NOT_PERFORMED; optional UI dependency excluded under owner-approved A scope','manual_researcher_acceptance':'PENDING','merge_release_Task2':'NOT_AUTHORIZED_BY_QA','runtime_stopped':True}
write(OUT/'qa_verdict.json',facts)
guide='''# Manual profile-off Task1 foundation review

Independent cycle4 PASS applies only to the approved minimal app foundation under the explicit guarded configuration and the two exact existing owner exceptions. Manual researcher acceptance remains pending. No merge, Task2, headset/session, frontend, gaze, participant controls, remote lifecycle or trial is authorized by this document. Saved-user normal defaults, streaming deployment and hardware were not validated.

From `D:/ov/LLM-PDA-Simulator`, inspect paths without starting Kit:

```powershell
python tools/launch_simulator.py --kit-root "D:/ov/kit-app-template/_build/windows-x86_64/release" --mode desktop --dry-run
python tools/launch_simulator.py --kit-root "D:/ov/kit-app-template/_build/windows-x86_64/release" --mode xr --dry-run
```

For guarded manual XR review, use the unchanged production launcher's argv construction and validation, append the exact tested guard flags, and wait for normal shutdown:

```powershell
@'
from pathlib import Path
import json, subprocess, sys
sys.path.insert(0, str(Path("tools").resolve()))
from launch_simulator import build_command, validate_paths
kit_root = Path("D:/ov/kit-app-template/_build/windows-x86_64/release")
mode = "xr"
validate_paths(kit_root, mode)
guards = [
    "--/app/extensions/registryEnabled=false",
    "--/app/settings/loadUserConfig=false",
    "--/app/settings/persistent=false",
    "--/app/extensions/generateVersionLock=false",
    "--/app/fastShutdown=false",
    "--/xr/persistence/enabled=false",
    "--/xr/profile/vr/enabled=false",
    "--/xr/profile/ar/enabled=false",
    "--/xr/profile/tabletar/enabled=false",
]
argv = build_command(kit_root, mode) + guards
print(json.dumps(argv, indent=2))
raise SystemExit(subprocess.call(argv, shell=False))
'@ | python -
```

The executable is release `kit/kit.exe`; positional app is repository `apps/llmpda.sim.xr.kit`. The unchanged launcher supplies runtime `exts`, runtime `extscache`, repository `apps`, repository extension `devPaths`, and `--enable llm_pda.simulator`. QA pinned `llm_pda.simulator-0.8.0`, used unique per-run full logs and an evidence-only observer; these are documented harness differences, not production changes. For desktop review change `mode = "desktop"` and retain guards.

Verify app reaches ready, source/base paths are correct and the minimal graph includes core109.0.0, OpenXR109.0.0 and CloudXR6.0.7. Profile/viewport/stage XR UI, SceneView XR/xr_utils and SimulatedXR are intentionally absent in this bounded foundation. Keep profiles disabled. Open `scenes/highway_v4_physics.usda` through the normal file UI, inspect the saved driver camera, and do not save source USD, activate XR or run a study trial. Close normally through the UI; retain logs. Repeat startup/full shutdown, then review desktop usability. The existing exact vendor exceptions remain conditional; any changed trace/new error/abnormal exit/process leak or mutation fails.

Exact automated observer reproduction, when Orchestrator routing authorizes another run, with a fresh evidence root:

```powershell
pwsh -NoProfile -File docs/qa/evidence/TASK-0025/dependency_minimization/qa_cycle_4/run_foundation_smoke.ps1 -Experience "D:/ov/LLM-PDA-Simulator/apps/llmpda.sim.xr.kit" -EvidenceRoot "docs/qa/evidence/TASK-0025/dependency_minimization/qa_cycle_4/manual_reproduction" -Mode xr
```

That wrapper still reports its raw strict FAIL for the approved vendor errors; the task-local post-run assessment additionally requires all functional/lifecycle gates, exact full traces at shutdown, exact Kit, unchanged fingerprints, natural exit0, delayed identity-verified zero owned processes and no other error. Do not treat raw exit0 alone as QA PASS. Manual inspection is foundation acceptance, not scientific trial or streaming/hardware acceptance.
'''
(OUT/'manual_profile_off_launch.md').write_text(guide,encoding='utf-8')
rows='\n'.join(f"| {label} | `{runs[label]['run_id']}` | PASS | strict FAIL / exact4lines | 0 / 0 |" for label in labels)
report=f'''# TASK-0025 independent QA cycle4 — 2026-10-02

Overall verdict: **PASS**, limited to owner-approved r2 **minimal profile-off Task1 application foundation**, using the two exact previously approved vendor shutdown exceptions. Ready for researcher manual foundation acceptance; acceptance/merge/release and Task2 remain separate and unexecuted. Historical cycle0–3 failures and raw evidence are preserved.

Current branch `xr/task-01-app-foundation`, starting HEAD `f34eecfd766dad50f2775a24645e18f7e5e0e1f0`. Owner attachment was read exactly. NEW r2 anchor SHA-256 `eac7b49a814f460f73532f1ae6cd81380d1aafc6e62033e216c89d9eb0da14e5`, exact approval tuple, candidate obligations and all20 checks were independently verified; PRE_QA_READY. Old r1 digest was not reused. Approved application dependency/settings spec matches actual TOML exactly. Source review confirms only the three UI roots removed, exact base environment metadata echoed, strict validator expectations adjusted and all17 tests retained with stronger negative cases. Every protected source/policy/general-QA path, base/provenance/launcher and old general test remain unchanged.

Fresh independently executed commands, all exit0: `python tools/validate_applications.py` (17checks), foundation unittest discovery17, `python tools/validate_project.py`, `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`, full unittest discovery347, `python tools/build_extension.py`, both production launcher dry runs, and independent anchored pre-QA. Exact argv/exits/hashes/full outputs: `offline_summary.json` and individual `.log` files. No reused PASS. Exact owner-exception evaluator semantic code and12 positive/negative self-tests remain unchanged; only its approval-file location was adapted. Type guard from the authorized prior observer is retained. All observer/runner deltas are evidence-local.

| Run | ID | Task-local assessment | Raw strict wrapper | Natural exit / remaining owned processes |
| --- | --- | --- | --- | --- |
{rows}

Every run passed all original functional/lifecycle checks plus its added read-only observations and three stable late frames. Full saved scene/required prims/source extension selected; timeline play/stop, deterministic stage reopen reset, stopped time0, driver-camera transform parity and awaited stage close passed. Actual source extension0.8.0 logged startup once per run. Lifecycle pre/post-shutdown markers observed, QA observers released2→0, natural exit0, no timeout/forced termination, delayed PID-plus-creation-time remaining owned processes0 of34 per run. These are timeline/stage foundation tests, not complete StudyService START/RESET/ABORT, physics or scientific-trial acceptance.

The genuine runtime remains Kit `110.2.0+feature.342835.698af100.gl`; actual XR core and OpenXR `109.0.0+698af100.wx64.r.cp312`, CloudXR `6.0.7+109.0.2.wx64.r.cp312`. Base `llmpda.sim-0.1.0`, XR app `llmpda.sim.xr-0.1.0` and simulator source0.8.0 were selected from intended repository/cache paths. XR enabled count209 equals all205 unchanged desktop selections plus only the XR app/core/OpenXR/CloudXR. Actual package IDs/canonical paths for all205 desktop selections and all26 current locked selections match in both XR runs; desktop-after selection and protected settings match desktop-before exactly. Raw `/app/exts/enabled` arrays remain recorded; parity does **not** prove future version-lock enforcement.

All six omitted packages stayed disabled in every stable sample: profile/viewport/stage XR UI, `omni.kit.scene_view.xr`, `omni.kit.scene_view.xr_utils`, SimulatedXR. No cache file/package was removed or force-disabled. Actual installed metadata identified the previous sole chain `llmpda.sim.xr -> omni.kit.xr.ui.stage -> omni.kit.scene_view.xr_utils`; the approved changed requested feature set does not include that out-of-scope UI/tooling. Classification **A: optional dependency problem for this bounded Task1 scope** is supported. The unchanged vendor defect remains a failure whenever that tooling runs. Reference109.0.3 environment test was NOT_PERFORMED; B/C/full-UI compatibility remains unresolved. This minimal subset is an owner-approved foundation inference, **not** NVIDIA's full five-extension guide-conformant streaming deployment or a validated Task2 client subset.

Actual ar/tabletar/vr profiles remain disabled; current profile empty, XR/display/viewport inactive across startup, stage-open, reset and all3 late stable frames per XR run. OpenXR is the registered system; exposed instance/session handles0. Read-only shipped `get_available_runtime_services()` reports exactly one native `cloudxr` registration (`CloudXR 6.0 (Native)`) plus `cloudxr-webrtc` (`CloudXR 6.0 (WebRTC)`). No profile helper, runtime activation, client connection, session or remote command was invoked. Registration metadata establishes retained runtime path availability, not transport/streaming operation.

Existing Python inspection found one core extension owner and one4-component set: depth, AR, matte-object settings and FSD warning. The core singleton creation/deletion logs each occur once in XR runs. No UI owner/tool/GUI set is claimed for intentionally absent modules. Observed owner/selection sets remain stable across frames and restart. Separate fresh application startup/full shutdown/restart is the applicable rerun edge for this app-only change; **in-process simulator/core hot re-enable NOT_EXECUTED**, no unexecuted check marked PASS. Native internal callback/handler cardinalities were not queried and are not asserted.

Process-owned network snapshots show only baseline loopback Python/debugger TCP LISTENING sockets (port3000 plus ephemeral debugger port), separate from established local/HTTPS/telemetry connections; no owned UDP sampled and no added XR/CloudXR listener observed in bounded snapshots. This is sampled observation, not proof against a transient/unqueried native listener or remote-handler capability. No frontend/gaze/participant/remote-lifecycle handler was introduced by project code.

The original font literal and resolved desktop path are retained. Actual installed `carb.tokens.get_tokens_interface().resolve` maps both to canonical `D:/packman-repo/chk/kit-kernel/110.2.0+feature.windows-x86_64.release/resources/fonts/OpenSans-SemiBold.ttf`, identical referenced bytes SHA-256 `5e8d9e1a89083cd1b0849993fe2f3acc9aa33b7f439f7e8616872f6897f30684`. Loaded font face/consumer timing was not tested. Environment name exactly `LLM PDA Simualator`; protected settings equal after independently validated font/graph semantics, with only intentional XR window-title difference. EcoMode remains true. No science/renderer/profile defaults were overridden by app code. Saved-user normal defaults were NOT_TESTED; registry/user/persistence/version-lock/XR profile guards are explicit QA configuration.

Each raw strict wrapper remains FAIL on exactly four lines: the two complete owner-approved vendor shutdown exception/propagation blocks. Task-local assessment PASS requires complete trace equality, shutdown after functional PASS, exact Kit, all other strict gates, natural exit0, no forced termination, identity-verified zero remaining owned processes, unchanged source/runtime and no other error. All conditions passed in all4 runs. No xr_utils error or new exception occurred; no new waiver or global gate suppression. Graphics/resource warnings remain in raw logs; no blanket native/GPU resource cleanup claim is made beyond tested lifecycle/observed process ownership.

Before/after for every run, cross-run and final hashes match for all{len(first)} recorded artifacts (212package directory names/manifests, 68kernel config files, direct XR and SceneView source/config/native files, approved clean-main runtime/vendor identities, Kit executable, external base, referenced font, tracked repository artifacts and normal extension ZIP). Source USD SHA-256 `{hashes['scenes/highway_v4_physics.usda']}`, unchanged ZIP `{hashes['dist/llm_pda.simulator-0.8.0.zip']}`. Full final records: `final_source_runtime_fingerprints.json`; artifact hashes, full graph/settings/profile/registration/network facts and per-run full-log hashes: `qa_verdict.json`. Full raw logs stay in each run directory. No source USD save, participant overwrite, vendor/cache/runtime edit, fake package, install/update, production repair, commit/push/merge or Task2 was performed by QA.

Hardware, stereo, headset/hand/gaze, browser/frontend, participant controls, remote lifecycle, timing and trials are OUT_OF_SCOPE/NOT_EXECUTED, not PASS. Exact manual profile-off production argv/guard flags and strict observer reproduction instructions: `manual_profile_off_launch.md`. Researcher manual acceptance remains PENDING; root owns task status, source push and any later merge decision.
'''
(OUT/'qa_report.md').write_text(report,encoding='utf-8')
manifest=ROOT/'docs/tasks/active/TASK-0025-xr-task-01-app-foundation.md';old=manifest.read_bytes();marker=b'\n## 11. Orchestrator routing decision';assert old.count(marker)==1
addition=f'''\n### Owner-approved r2 minimal foundation: independent QA cycle4 - 2026-10-02\n\n**Overall verdict: PASS**, limited to approved minimal profile-off Task1 foundation\nunder the two exact existing owner vendor exceptions. Independent new-r2 anchor\n`eac7b49a814f460f73532f1ae6cd81380d1aafc6e62033e216c89d9eb0da14e5`,\napproval tuple and all20 frozen obligations verified; fresh offline17foundation/\n347regression, application/project/USD/build/dryruns PASS_CURRENT, evaluator12\npositive/negative checks PASS. Old histories/evidence remain authoritative.\n\nDesktop-before `{runs['desktop_before']['run_id']}`, XR-first\n`{runs['xr_first']['run_id']}`, XR-repeat\n`{runs['xr_repeat']['run_id']}` and desktop-after\n`{runs['desktop_after']['run_id']}` all task-local PASS. Each raw strict\nFAIL retains only the exact approved4lines; functional/observer/stable3frame and\nfull lifecycle conditions PASS, natural exit0, zero owned processes and unchanged\nsource/runtime fingerprints. No unapproved xr_utils error occurred.\n\nActual minimal XR enabled209 selections = all205 unchanged desktop selections\nplus XR app/core/OpenXR/CloudXR. All26 current lock IDs/paths preserved. All6\nomitted UI/SceneView/SimulatedXR packages disabled. One core owner/components4\nobserved, profiles disabled/current empty/XRdisplay inactive, OpenXR handles0,\nread-only native CloudXR and WebRTC runtime services registered. Resolved font\npath/file bytes, exact base environment name, protected settings/ecoMode and\nsourceUSD/camera/reset intact. Desktop-after matches before.\n\nApp-only separate restart/full-shutdown edge executed; in-process hot re-enable\nNOT_EXECUTED. Native callback/handler cardinality unqueried; network observations\nbounded; future lock enforcement/loaded font face/saved-user defaults/fullstreaming/\nhardware/gaze/participant/remote controls/trials unvalidated. Classification A\noptional tooling for this bounded foundation; reference109.0.3 NOT_PERFORMED.\nNot a NVIDIA complete five-extension streaming or Task2 acceptance claim.\n\nFull report, all actual facts/log hashes/fingerprints, exact exception audits and\nmanual profile-off guard commands: `docs/qa/evidence/TASK-0025/dependency_minimization/qa_cycle_4/`\n(`qa_report.md`, `qa_verdict.json`, `final_source_runtime_fingerprints.json`,\n`manual_profile_off_launch.md`). QA changed only evidence and this section10\nappend, preserving all previous bytes. Ready for researcher manual foundation\nacceptance; manual acceptance PENDING. Root owns status/push/routing. No automatic\nmerge, validated release or Task2 is approved by this scoped QA PASS.\n\n'''.encode()
new=old.replace(marker,addition+marker);assert new.replace(addition,b'',1)==old;manifest.write_bytes(new)
write(OUT/'manifest_section10_append_proof.json',{'only_section10_appended':True,'all_previous_bytes_preserved':True,'before_sha256':hashlib.sha256(old).hexdigest(),'after_sha256':sha(manifest),'runtime_fingerprints_proven_stable_before_authorized_QA_append':True})
print(json.dumps({'verdict':'PASS','scope':'r2 minimal profile-off Task1 app foundation','report':str(OUT/'qa_report.md'),'all_runtime_runs':labels,'actual_XR_selections':209,'desktop_parity':205,'lock_parity':26,'fingerprint_count':len(first),'manual_commands':str(OUT/'manual_profile_off_launch.md'),'section10_only':True},indent=2))
