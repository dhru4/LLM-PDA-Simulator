"""One-time Orchestrator approval receipt; not a candidate anchor update tool."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from tools.qa import qa_harness as q

OUT = Path(__file__).resolve().parent
DESIGN = ROOT / 'docs/qa/evidence/TASK-0032/research/repair_15/native_warning_view_design.md'
assert hashlib.sha256(DESIGN.read_bytes()).hexdigest() == '25ae0f33c72f0a4399e514cf2979ff1722ea73e341c1a3576aff8d5d682c24b8'

def write(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(json.dumps(value, indent=2) + '\n')
    return hashlib.sha256(path.read_bytes()).hexdigest()

scope = json.loads((OUT / 'approved_scope_r1.json').read_text())
scope['authority'] = 'Orchestrator cycle15 warning design approval, 2026-10-09; owner implement missing path and bright HUD text approvals'
scope['modified'].append('extension/llm_pda.simulator/llm_pda_simulator/hmi.py')
scope['added'] += ['app_exts/llmpda.xr.participant/llmpda_xr_participant/warning_view.py', 'tests/test_xr_warning_view.py']
scope['warning_repair_paths'] = [
    'extension/llm_pda.simulator/llm_pda_simulator/hmi.py',
    'extension/llm_pda.simulator/llm_pda_simulator/study_service.py',
    'app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py',
    'app_exts/llmpda.xr.participant/config/extension.toml',
    'tests/test_xr_interface_composition.py',
    'app_exts/llmpda.xr.participant/llmpda_xr_participant/warning_view.py',
    'tests/test_xr_warning_view.py',
]
scope['prior_scope_preserved'] = 'approved_scope_r1.json'
scope['design_sha256'] = hashlib.sha256(DESIGN.read_bytes()).hexdigest()
scope_sha = write(OUT / 'approved_scope_cycle15_warning.json', scope)
names = [
    'test_visual_presentation_reads_executed_window_not_last_warning',
    'test_visual_presentation_clear_reset_and_teardown_are_fresh_copies',
    'test_warning_view_mirrors_exact_text_visibility_without_clock_or_trial_command',
    'test_warning_view_uses_camera_basis_units_and_bright_text_only',
    'test_warning_view_rejects_oversize_source_and_foreign_namespace',
    'test_warning_view_stage_service_viewport_loss_hides_and_releases_once',
    'test_warning_view_reenable_has_no_duplicate_frame_renderer_or_subscription',
    'test_warning_view_shutdown_attempts_all_release_steps_on_failure',
]
obligations = []
def obligation(kind, target):
    obligations.append({'requirement_id': f'T32-W{len(obligations)+1:03}', 'verification_type': kind, 'target': target, 'required': True})
for path in scope['added'][-2:]: obligation('file_exists', path)
for name in names: obligation('test_exists', 'tests/test_xr_warning_view.py#' + name)
for name in ('test_warning_view_uses_existing_owner_service_and_post_update', 'test_warning_view_preserves_media_settings_empty_gui_and_all_wire_contracts'):
    obligation('test_exists', 'tests/test_xr_interface_composition.py#' + name)
obligation('test_passes', 'discover:tests/test_xr_warning_view.py')
record = {'schema':'llm_pda_pre_qa_v1','task_id':'TASK-0032','frozen':True,
          'freeze_authority':'Orchestrator /root cycle15 native warning design 2026-10-09',
          'task_revision':'XR7-C15-WARNING-TEXT','source_commit':'a5d47674615134e88d353cd743f41386b336b79d',
          'researcher_approval_reference':'OWNER_IMPLEMENT_MISSING_WARNING_BRIGHT_HUD_20261009','obligations':obligations}
record['declared_digest'] = q.pre_qa_obligation_digest(record)
record_sha = write(OUT / 'warning_pre_qa_obligations.json', record)
anchor = {'schema':'llm_pda_pre_qa_anchor_v1', **{k:record[k] for k in ('task_id','task_revision','source_commit','researcher_approval_reference','obligations')},
          'trust_design_revision':'XR7-C15-WARNING-TEXT-ROOT', 'approved_scope_sha256':scope_sha, 'design_sha256':scope['design_sha256']}
anchor_path = Path('C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task32-cycle15-warning-anchor.json')
write(anchor_path, anchor)
anchor_path.chmod(0o444)
receipt = {'scope_sha256':scope_sha,'record_sha256':record_sha,'external_anchor':str(anchor_path),'expected_canonical_sha256':q.sha256_json(anchor),
           'original105_anchor_canonical_unchanged':'5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a',
           'supplemental_count':len(obligations),'cycle':15,'source_count':54,'original_obligations_weakened':False,
           'repair_source_before':{p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() if (ROOT/p).exists() else None for p in scope['warning_repair_paths']}}
write(OUT / 'cycle15_warning_design_approval.json', receipt)
print(json.dumps(receipt))
