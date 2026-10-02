from pathlib import Path
import datetime,hashlib,json,subprocess,tomllib
ROOT=Path.cwd();OUT=ROOT/'docs/qa/evidence/TASK-0025/qa_cycle_0'
RUN=OUT/'desktop_smoke/20261002T191903154Z-4be4e2f56498445d823b80176e433e9a'
def sha(b):return hashlib.sha256(b).hexdigest()
def write(n,v):(OUT/n).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n',encoding='utf-8')
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
before=read(OUT/'candidate_fingerprints_before.json')
after={rel:sha((ROOT/rel).read_bytes()) for rel in before}
assert before==after,'candidate changed during runtime QA'
write('candidate_fingerprints_after_runtime.json',after)
wrapper=read(RUN/'wrapper_evidence.json');probe=read(RUN/'kit_probe_evidence.json');graph=read(RUN/'desktop_extension_graph.json')
assert wrapper['status']=='PASS' and all(wrapper['pass_gates'].values())
assert graph['registry_enabled'] is False
exts=graph['installed_extensions'];byname={e['name']:e for e in exts}
assert byname['llmpda.sim']['enabled'] and byname['llmpda.sim']['path'].lower()=='d:/ov/llm-pda-simulator/apps/llmpda.sim.kit'
assert byname['llm_pda.simulator']['enabled'] and byname['llm_pda.simulator']['path'].lower()=='d:/ov/llm-pda-simulator/extension/llm_pda.simulator'
assert not byname['llmpda.sim.xr']['enabled']
xr=tomllib.loads((ROOT/'apps/llmpda.sim.xr.kit').read_text())
required=[n for n in xr['dependencies'] if n.startswith('omni.kit.xr')]
missing=[n for n in required if n not in byname]
assert missing==required
folders=[f['path'].lower() for f in graph['folders']]
for name in ['kit/apps','kit/exts','kit/extscore','kit/extsphysics','exts','extscache']:
 assert ('d:/ov/kit-app-template/_build/windows-x86_64/release/'+name) in folders
assert 'd:/ov/llm-pda-simulator/apps' in folders
scope=read(OUT/'independent_scope_proof.json')
source=Path(scope['observed_external_app']['source_path']);built=Path(scope['observed_external_app']['built_path'])
assert sha(source.read_bytes())==scope['observed_external_app']['raw_sha256']==sha(built.read_bytes())
anchor=Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fdd8-fcf1-7f50-a466-f6613c798d40/xr-task-01-preqa-anchor.json')
assert sha(json.dumps(read(anchor),sort_keys=True,separators=(',',':'),ensure_ascii=False).encode())=='3e8f502e4fd28e91e1b186a8250d09c8c7a566fb6eee358700f8fd7479ab73da'
log=(RUN/'kit_run.log').read_bytes();assert len(log)==wrapper['log_copy_bytes']
findings={'overall_verdict':'FAIL','primary_failure_classification':'ENVIRONMENT_ERROR','tier1':'PASS','tier2_desktop_smoke':'PASS','tier2_xr_smoke':'NOT_EXECUTED','tier3_full_runtime_regression':'NOT_EXECUTED','tier4_runtime_edges':'NOT_EXECUTED','runtime_run_id':wrapper['run_id'],'runtime_scene':wrapper['scene'],'kit_version':graph['kit_version'],'missing_required_xr_packages':missing,'installed_extensions_count':len(exts),'enabled_extensions_count':sum(bool(e['enabled']) for e in exts),'repository_base_selected':byname['llmpda.sim'],'repository_simulator_selected':probe['extension'],'kernel_runtime_and_user_folders_preserved':True,'qa_only_adjustments':['registryEnabled=false; disable disallowed package downloads','accepted probe pins simulator extension ID llm_pda.simulator-0.8.0','read-only startup graph observer and accepted smoke --exec probe','hidden process window; no headless/render/profile override'],'normal_user_and_xr_defaults_claimed':False,'source_usd_saved':False,'participant_trial_or_recording_started':False,'candidate_source_fingerprints_stable':True,'external_app_source_and_built_stable':True,'external_anchor_verified_unchanged':True,'log_bytes':len(log),'raw_kit_log_sha256':sha(log),'no_forced_termination':True,'process_exit_code':0,'unexpected_errors':0,'scope_note':'separately QA-approved TASK-0026 catalog repair is present and unchanged; no additional catalog edit','failure_expected':'Genuine vendor XR dependency graph resolves; XR profile-off startup/base reuse/shutdown checks execute and pass','failure_observed':'All five direct vendor XR packages absent from actual registered desktop graph and observed runtime folders. XR application not launched because missing packages/defaults are unresolved and package installation/profile activation is outside scope.','next_route':'Orchestrator presents explicitly authorized source-branch review with runtime gap; do not claim QA approval or release readiness. Environment resolution requires separately scoped researcher direction.'}
write('qa_verdict.json',findings)
report='''FAIL — TASK-0025 XR Task 1, QA cycle 0.

Primary classification: ENVIRONMENT_ERROR. Tier 1 passed. Genuine repository desktop Tier 2 smoke passed.
Required XR dependency/default/profile-off startup/base-reuse/shutdown checks are NOT_EXECUTED: all five
declared omni.kit.xr vendor dependencies are absent from the actual installed extension graph and local
runtime package directories. No XR launch, package install, session, headset, or profile was attempted.
Required Tier 3 full runtime regression and Tier 4 runtime edge checks are NOT_EXECUTED; tier progression
stopped at the XR smoke availability gate. This is not a QA-approved XR feature or release candidate.

Independent checks newly executed: frozen Pre-QA (15 obligations, PRE_QA_READY); application validator;
17 foundation tests; project validator (42 modules, 8 scenarios, 5 conditions); USD validator (USDA text
fallback); all 347 tests; normal v0.8.0 extension build; desktop and XR actual-path dry runs. Every command
exited 0. Exact base source normalization and raw/source/built fingerprints independently matched.
No PASS reuse was employed. Existing production tests/harness/governance/scientific paths are unchanged.
Separately approved TASK-0026 catalog repair is retained unchanged. Candidate, external app and approved
anchor fingerprints remained stable. All previous failure evidence remains preserved.

Genuine desktop smoke run: 20261002T191903154Z-4be4e2f56498445d823b80176e433e9a, Kit
110.2.0+feature.342835.698af100.gl, repository apps/llmpda.sim.kit 0.1.0 and simulator 0.8.0.
Observed scene load and stable prims/camera path, exact repository extension/module provenance,
timeline advancing/play/stop, stage reopen/reset, awaited stage close, lifecycle post-quit/pre-shutdown,
observer ownership release 2->0, natural exit 0, stable copied full log, and zero unexpected errors.
The graph has 227 registered extensions, kernel/core/user search paths preserved; repo XR .kit was
registered but disabled. QA instrumentation retained the accepted probe extension-ID pin and added
only launcher search folders, a registryEnabled=false download guard, read-only graph observation,
and a hidden process window. Saved user preferences loaded normally. These observations do not verify
unmodified normal-user defaults, full deterministic trial behavior, or XR vendor defaults.
The log contains existing-style Fabric interface-version, conflicting physics-stage-update, and
no-simulation-registered warnings; these were not treated as evidence of full physics acceptance.
No participant trial/recording was started, and no source USD was saved.

Full evidence: adjacent offline_summary.json, qa_verdict.json, independent_scope_proof.json, candidate
fingerprints, runtime_wrapper_delta.diff, and desktop_smoke/<run ID>/wrapper_evidence.json,
kit_probe_evidence.json, kit_lifecycle_evidence.json, desktop_extension_graph.json, kit_run.log.
Raw Kit log: 918887 bytes. Normal package SHA-256:
584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4.

Recommended route: Orchestrator may deliver the explicitly authorized development branch for source
review, disclose missing XR environment and required unexecuted runtime checks, and obtain separate
scope for environment resolution. No production repair, commit, push, merge, tag, or manual acceptance
was performed by QA.
'''
(OUT/'qa_report.md').write_text(report,encoding='utf-8')
p=ROOT/'docs/tasks/active/TASK-0025-xr-task-01-app-foundation.md';original=p.read_bytes();start=original.index(b'## 10. QA record');end=original.index(b'## 11. Orchestrator routing decision',start)
section='''## 10. QA record

**QA Agent status:** Independent QA completed; runtime environment blocker  
**QA cycle:** 0  
**Overall verdict:** FAIL

### Automated/offline validation

Independent external anchor canonical SHA-256
`3e8f502e4fd28e91e1b186a8250d09c8c7a566fb6eee358700f8fd7479ab73da`, exact
approval tuple and all 15 frozen obligations verified; new gate result `PRE_QA_READY`.
All commands newly executed on Windows / Python 3.12; no PASS checkpoints reused:

- Application validator: exit 0, `PASS_OFFLINE`.
- Foundation unittest discovery: exit 0, 17 tests.
- `python tools/validate_project.py`: exit 0, 42 modules, 8 scenarios, 5 conditions.
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: exit 0, USDA text fallback.
- `python -m unittest discover -s tests -v`: exit 0, all 347 tests.
- `python tools/build_extension.py`: exit 0, normal direct-import v0.8.0 ZIP;
  SHA-256 `584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4`.
- Desktop and XR real-runtime-path dry runs: exit 0; no dependency/runtime validation claimed by dry run.

### Omniverse/runtime environment

Genuine desktop minimal smoke: PASS, repository `apps/llmpda.sim.kit` 0.1.0,
Kit `110.2.0+feature.342835.698af100.gl`, existing highway physics scene.
Run ID: `20261002T191903154Z-4be4e2f56498445d823b80176e433e9a`.
All accepted wrapper/probe gates passed: repository simulator 0.8.0 provenance, stage/prims/camera
path, timeline play/advance/stop, stage reopen/reset, awaited stage close, post-quit/pre-shutdown,
observer release 2 -> 0, natural process exit 0, stable complete log, zero unexpected errors.

Captured actual extension graph contains 227 registered entries. Repository base `.kit` and
simulator are enabled from their exact repository paths; repository XR app is discovered but disabled.
Kernel/core/user and all three appended launcher search folders are preserved. Graph confirms no
registered package for any of the five vendor XR dependencies.

QA-only wrapper under task evidence preserves the accepted production probe and all existing gates.
It adds the launcher folders, documented `registryEnabled=false` download guard, read-only startup
graph capture and hidden process window; the accepted probe pins extension ID `llm_pda.simulator-0.8.0`.
No production harness or defaults were changed. Saved user preferences loaded normally; this is not
verification of exact uninstrumented normal-user defaults or XR vendor defaults.

Required XR smoke: `NOT_EXECUTED`. No package install/download, fake XR, profile/session activation,
headset connection, participant trial/recording, or source USD save was performed.

### Regression tests

Offline full regression: 347 tests passed. Existing tests/harness and protected core/governance/
USD/scenario/condition paths have empty diffs against accepted Task 0.
Candidate fingerprints before/after offline and real desktop smoke are identical; observed external
source/built app and approved anchor remain unchanged. TASK-0026 separately approved catalog repair
is retained unchanged. Earlier Task 1 failed regression/diagnosis/proposal evidence is preserved.
Tier 3 full runtime regression: `NOT_EXECUTED`; progression stopped at required XR smoke availability.
Desktop timeline/reopen smoke does not establish full trial/reset/abort/re-enable/physics acceptance.
Fabric interface-version, physics-stage-update and no-simulation-registered warnings are retained in
full logs and are not treated as full physics validation.

### Feature tests

AC-1, static AC-2, AC-4, AC-5 offline, AC-6: passed within tested scope.
AC-3 source selection passed in genuine desktop smoke; XR resolution/base reuse/profile-off startup/
shutdown remain unverified. AC-7 commit/push is the Orchestrator's subsequent authorized development
handoff and was not performed or accepted by QA. No overall runtime feature readiness is established.

### Edge/adversarial tests

The 17 offline foundation tests cover config/provenance drift, unauthorized XR settings/dependencies,
mode isolation, missing runtime/app inputs, Unicode/space paths, dry-run non-execution and interrupted
launcher shutdown ownership. Tier 4 runtime edges: `NOT_EXECUTED` after required XR smoke block.

### Evidence/logs

`docs/qa/evidence/TASK-0025/qa_cycle_0/`: `offline_summary.json`, `pre_qa_independent.json`,
`independent_scope_proof.json`, `qa_verdict.json`, `qa_report.md`, source fingerprints and full offline logs.
Real smoke full log/evidence: `desktop_smoke/20261002T191903154Z-4be4e2f56498445d823b80176e433e9a/`.
Copied Kit log is complete/stable: 918887 bytes; wrapper/probe/lifecycle/graph evidence adjacent.
`runtime_wrapper_delta.diff` preserves exact test instrumentation; original QA harness unchanged.

### Failure details

Expected: genuine XR dependencies resolve; actual graph/defaults/base reuse/profile-off startup and
shutdown execute and pass. Observed: `omni.kit.xr.core`, `omni.kit.xr.ui.window.profile`,
`omni.kit.xr.ui.window.viewport`, `omni.kit.xr.ui.stage`, and `omni.kit.xr.cloudxr` are absent from
actual registered graph and inspected local runtime package directories. XR application was not launched
because resolving missing packages/vendor defaults would exceed the approved no-install scope.
Required XR smoke, full runtime regression and runtime edge criteria are `NOT_EXECUTED` and block PASS.

### Failure classification recommendation

`ENVIRONMENT_ERROR`. Recommended route: Orchestrator delivers the explicitly authorized development
branch for source review with this blocker and unexecuted runtime checks disclosed; no QA-approved
feature/release claim. Environment resolution requires separately scoped researcher direction.

'''
newline=b'\r\n' if b'\r\n' in original else b'\n';replacement=section.encode().replace(b'\n',newline);new=original[:start]+replacement+original[end:];p.write_bytes(new)
assert p.read_bytes()[:start]==original[:start] and p.read_bytes()[start+len(replacement):]==original[end:]
write('manifest_section10_edit_proof.json',{'only_section_10_edited':True,'prefix_sha256':sha(original[:start]),'suffix_sha256':sha(original[end:]),'original_sha256':sha(original),'updated_sha256':sha(new)})
print('FAIL ENVIRONMENT_ERROR; desktop smoke PASS; XR/Tier3/Tier4 NOT_EXECUTED; source fingerprints unchanged; only section10 updated')
