"""Orchestrator authority for the evidence-backed owner override1 correction."""
import hashlib, json, re, stat, sys
from pathlib import Path

ROOT = Path('D:/ov/LLM-PDA-Simulator')
sys.path.insert(0, str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest, pre_qa_obligation_digest, validate_pre_qa_record
OUT = Path(__file__).resolve().parent
EXT = Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3')
MANIFEST = ROOT/'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(v): return hashlib.sha256(json.dumps(v, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()

old = json.loads((EXT/'xr-task-03-kit1103-profile1-preqa-anchor.json').read_text())
assert canonical(old) == '2b68f69478feae079d3f774b4f4e9fb1317bfdf03cf0f7cf44bde87b57b510d0'
assert len(old['obligations']) == 141
design = ROOT/'docs/qa/evidence/TASK-0028/owner_override_1_20261003/research/initial-view-production-design-r1.md'
assert sha(design) == '0d8908bddb0945589d256821081df1c22a9fae32862faf098f3eef2659cc5ec1'
scope = {
    'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py': '6c6c93c85fb357a1a06e913e36d155af4cba992e100620cf9af148d908a2b4d0',
    'tests/test_meta_xr_simulator.py': '8e1ffcb20df191e55449698906be0412250dd49966e63e808686cb7c36b1a3e8',
    'docs/XR_META_SIMULATOR.md': '4f176805ec6fe4c9f40f85f9f8ab7769f66db4781abe91940c97708c479e5674',
}
for path, expected in scope.items(): assert sha(ROOT/path) == expected, path
test_names = [
    'test_initial_driver_view_precedes_output_readiness_once',
    'test_output_readiness_is_separate_from_initialization',
    'test_initialized_view_connection_loss_requires_explicit_restart',
    'test_initial_view_failure_and_disable_clear_owned_anchor',
]
run = ROOT/'docs/qa/evidence/TASK-0028/owner_override_1_20261003/qa/initial_view_diagnostic_1/runs/20261003T231745989821Z-bd0f08120b214302b6b656abfcda1ac9'
authority = {
    'schema': 'task3_initial_view_override1_authority_v1', 'task_id': 'TASK-0028',
    'historical_automatic_cycles': '3/3 TRIPPED preserved', 'owner_extra_cycle': '1/1 ACTIVE',
    'approval_reference': '2026-10-03-researcher-approved-xr-task3-extra-cycle-1',
    'design_path': design.relative_to(ROOT).as_posix(), 'design_sha256': sha(design),
    'scope_before_sha256': scope, 'test_names': test_names,
    'evidence': {p: sha(run/p) for p in ('native_evidence.json', 'diagnostic_report.md', 'diagnostic_verdict.json', 'hmdLeft.png', 'hmdRight.png')},
    'evidence_run': run.relative_to(ROOT).as_posix(),
    'approved_correction': 'One owned public initial driver teleport on native XR/viewport/session/valid-head/source readiness; output confirmation is separate and never schedules a second teleport. Ownership is recorded before the call. Output loss after confirmation and native connection loss still require stop and explicit restart.',
    'explicit_test_reconciliation': 'The old assertion in test_native_calibration_and_driver_isolation forbidding initial teleport before displayTrue is replaced by independent assertions: initialization can occur before display, output-confirmation calibration_count remains0 until actual displayTrue, and exactly one total teleport occurs. This project-owned lifecycle contract correction follows observed actual stereo scene recovery. Preserve every existing test method and all invalid-input, source, isolation, one-call, loss, cleanup and helper-preservation assertions; mock display remains independently controlled. No QA acceptance exception or metadata-only rendering claim is authorized.',
    'status_contract': 'Existing helper counts successful initializations only. Public calibration_count counts actual native output confirmations separately; initial_view_count, initial_view_attempt_count and output_confirmed expose the distinction. Cumulative counters survive explicit re-enable; latches clear on stop. Missing readiness waits; no automatic reinitialization after connection loss.',
    'protected': 'Task2/helper/evidence/history; USD/authored camera ISO/physics/scenarios/TOR/HMI/logger/governance; apps/launchers/runtime/provenance/native packages/GPU/global settings; all19 transient-setting and source-routing contracts; prior141 obligation objects and all predecessor anchors/results.',
    'validation': 'Required validators/USD/full units/build/application validation; fresh frozen150 Pre-QA then independent native QA with zero QA teleport/set-anchor calls and one total candidate initialization. Actual both-eye scene and Meta frontend delivery, head/ego isolation, driver carry, source/ISO/settings/callback/reconnect/shutdown/desktop-after and outstanding applicable scientific regression remain required. Unsupported Meta MP4 does not waive visible delivery.',
}
ap = OUT/'initial_view_authority.json'
new = EXT/'xr-task-03-initial-view-override1-preqa-anchor.json'
assert not ap.exists() and not new.exists()
ap.write_text(json.dumps(authority, indent=2)+'\n', encoding='utf-8')
obligations = list(old['obligations']) + [dict(requirement_id='XR3-OVERRIDE1-INITIAL-VIEW-AUTHORITY', verification_type='value_equals', target=ap.relative_to(ROOT).as_posix(), expected=authority, required=True)]
for i, name in enumerate(test_names, 1):
    obligations += [dict(requirement_id=f'XR3-OVERRIDE1-TEST-EXISTS-{i}', verification_type='test_exists', target='tests/test_meta_xr_simulator.py#'+name, required=True), dict(requirement_id=f'XR3-OVERRIDE1-TEST-PASS-{i}', verification_type='test_passes', target='tests.test_meta_xr_simulator.MetaXRSimulatorTests.'+name, required=True)]
revision = 'xr-task-03-initial-view-override1'
anchor = dict(old, task_revision=revision, trust_design_revision=revision, researcher_approval_reference=authority['approval_reference'], obligations=obligations)
new.write_text(json.dumps(anchor, indent=2)+'\n', encoding='utf-8')
(OUT/'manifest_before_initial_view.md').write_bytes(MANIFEST.read_bytes())
for relative in scope:
    saved = OUT/'before_initial_view'/relative
    saved.parent.mkdir(parents=True, exist_ok=True)
    saved.write_bytes((ROOT/relative).read_bytes())
text = MANIFEST.read_text(encoding='utf-8')
start = text.index('### Frozen Pre-QA obligations'); end = text.index('\n## 7.', start)
section = text[start:end].replace('xr-task-03-kit1103-profile1', revision).replace('2026-10-03-researcher-approved-kit1103-runtime-migration', authority['approval_reference'])
section = section.replace('Orchestrator; explicit researcher Kit110.3 runtime migration approval 2026-10-03; original105 preserved', 'Orchestrator; explicit researcher Task3 extra cycle1 approval; all prior141 obligations preserved')
record = dict(schema='llm_pda_pre_qa_v1', task_id='TASK-0028', obligations=obligations)
section = re.sub(r'```json\s*\{.*?\}\s*```', lambda _: '```json\n'+json.dumps(record, indent=2)+'\n```', section, count=1, flags=re.S)
MANIFEST.write_text((text[:start]+section+text[end:]).replace('**Status:** RESEARCHING', '**Status:** IMPLEMENTING', 1), encoding='utf-8')
digest = pre_qa_obligation_digest(parse_pre_qa_manifest(MANIFEST))
text = re.sub(r'(\*\*pre_qa_obligation_digest:\*\*\s*`)[0-9a-f]{64}(`)', lambda m: m[1]+digest+m[2], MANIFEST.read_text(encoding='utf-8'), count=1)
MANIFEST.write_text(text, encoding='utf-8')
assert validate_pre_qa_record(parse_pre_qa_manifest(MANIFEST)) == []
assert obligations[:141] == old['obligations']
new.chmod(stat.S_IREAD)
receipt = dict(anchor_path=str(new), canonical_anchor_sha256=canonical(anchor), obligations=len(obligations), prior141_unchanged=True, authority_raw_sha256=sha(ap), obligation_digest=digest, historical_cycles='3/3 unchanged', owner_extra='1/1 active')
(OUT/'initial_view_freeze_receipt.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')
print(json.dumps(receipt, indent=2))
