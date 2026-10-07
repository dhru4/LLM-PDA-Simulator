"""Orchestrator-only administrative freeze; never production or candidate authority."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from tools.qa import qa_harness as q

BASE = "3d071404066b6849c418d2b956b7f9f753851a9f"
AUTH = "Orchestrator approved TASK-0030 design-r1; researcher Task5 request TASK30-OWNER-XR5-20261007"
MANIFEST = ROOT / "docs/tasks/active/TASK-0030-xr-task-05-status-scenario-selection.md"
ANCHOR = Path("C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task30-xr5-preqa-anchor.json")
TESTS = {
    "projection": ["terminal_trial_state_overrides_runtime_running", "ready_and_action_flags_share_admission_and_permissions", "artifact_context_sources_and_local_changes_fail_closed", "live_external_and_unknown_device_health_are_not_fabricated", "unknown_unavailable_and_disconnected_views_are_safe"],
    "selection": ["valid_selection_calls_existing_prepare_once", "unknown_id_and_invalid_state_preserve_binding_without_mutation", "partial_load_failure_clears_binding_and_false_readiness", "repeated_selection_reprepares_and_invalidates_warning", "catalog_unique_ids_optional_description_and_utf8_budget"],
    "protocol": ["v1_shapes_remain_exact_and_v2_profile_is_pinned", "every_v2_response_rejects_researcher_fields_paths_and_exceptions", "v2_structured_outcomes_match_correlated_requests", "v2_text_duplicate_keys_types_and_size_boundaries"],
    "transport": ["subprotocol_envelope_and_session_cannot_mix_or_downgrade", "v2_permissions_replay_queue_and_closing_results", "v2_error_projection_uses_cached_owner_snapshot"],
    "lifecycle": ["v2_projection_reads_only_same_owner_on_post_update", "local_completion_reset_abort_reconnect_and_stage_loss_freshness", "participant_helper_chooses_v2_and_legacy_defaults_stay_v1"],
}
SCOPE = ["app_exts/llmpda.xr.gateway/llmpda_xr_gateway/" + n + ".py" for n in ["host", "protocol", "session", "dispatcher", "wss", "extension", "participant"]] + [
    "clients/xr_gateway/protocol.js", "clients/xr_gateway/wss_transport.js", "clients/xr_gateway/participant_client.js", "clients/xr_gateway/tests/participant.test.mjs", "tools/create_xr_gateway_credentials.ps1", "tools/launch_xr_participant.py", "docs/XR_PARTICIPANT_STATUS.md",
] + [f"tests/test_xr_participant_{suite}.py" for suite in TESTS]
obligations = []
def add(kind, target, **kwargs):
    obligations.append(dict(requirement_id=f"XR5-{len(obligations)+1:03}", verification_type=kind, target=target, required=True, **kwargs))
for path in SCOPE:
    add("file_exists", path)
for suite, names in TESTS.items():
    path = f"tests/test_xr_participant_{suite}.py"
    for name in names:
        add("test_exists", path + "#test_" + name)
    add("test_passes", "discover:" + path)
for suffix in ["protocol", "host", "session", "dispatcher", "wss", "lifecycle"]:
    path = f"tests/test_xr_gateway_{suffix}.py"
    add("path_unchanged", path, reference=BASE)
    add("test_passes", "discover:" + path)
for path in ["AGENTS.md", "PROJECT_RULES.md", "docs/XR_WEBXR_GOVERNANCE.md", "exts", "scenarios", "conditions", "scenes", "apps", "tools/qa", "tools/launch_xr_gateway.py", "tools/launch_meta_xr_simulator.py", "clients/xr_gateway/tests/gateway.test.mjs", "docs/XR_PROTOCOL_GATEWAY.md", "docs/qa/evidence/TASK-0029", "docs/qa/evidence/TASK-0028", "docs/tasks/completed/TASK-0029-xr-task-04-protocol-gateway.md"]:
    # Existing Task4 test filename is checked below rather than guessed.
    if (ROOT / path).exists():
        add("path_unchanged", path, reference=BASE)
record = dict(schema="llm_pda_pre_qa_v1", task_id="TASK-0030", freeze_authority=AUTH, obligations=obligations)
anchor = dict(schema="llm_pda_pre_qa_anchor_v1", task_id="TASK-0030", task_revision="TASK-0030-XR5-R1", trust_design_revision="PRE_QA_TRUST_V1", source_commit=BASE, researcher_approval_reference="TASK30-OWNER-XR5-20261007", obligations=obligations)
assert not ANCHOR.exists(), "Do not replace an existing trust anchor"
ANCHOR.write_text(json.dumps(anchor, indent=2) + "\n", encoding="utf-8")
block = "### Frozen Pre-QA obligations\n\n" + "\n".join([
    "**pre_qa_schema:** `llm_pda_pre_qa_v1`",
    "**pre_qa_obligations_frozen:** YES",
    "**pre_qa_freeze_authority:** " + AUTH,
    "**pre_qa_task_revision:** `TASK-0030-XR5-R1`",
    "**pre_qa_source_commit:** `" + BASE + "`",
    "**pre_qa_researcher_approval_reference:** `TASK30-OWNER-XR5-20261007`",
    "**pre_qa_obligation_digest:** `" + q.pre_qa_obligation_digest(record) + "`",
]) + "\n\nIndependent read-only external anchor and Root-supplied expected canonical SHA256 are required; candidate files cannot supply/default authority.\n\n```json\n" + json.dumps({k: record[k] for k in ("schema", "task_id", "obligations")}, indent=2) + "\n```\n"
text = MANIFEST.read_text(encoding="utf-8")
start = text.index("### Frozen Pre-QA obligations")
end = text.index("\n## 7.", start)
text = text[:start] + block + text[end:]
text = text.replace("**Status:** RESEARCHING", "**Status:** READY_FOR_IMPLEMENTATION", 1)
text = text.replace("**expected_file_scope:** PENDING Research design; narrow existing gateway/client modules, focused tests and Task5 documentation/evidence. Do not edit accepted evidence/manifests or protected simulator behavior.", "**expected_file_scope:** Exact19 implementation paths frozen in orchestrator/frozen_authority_handoff.json; Task5 manifest and evidence only outside those paths. No accepted artifact/core/science/governance change.")
start = text.index("## 8. Orchestrator design decision")
end = text.index("\n## 9.", start)
text = text[:start] + """## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** TASK-0030-XR5-R1 / research/design-r1.md
**Acceptance criteria frozen:** YES

Pinned participant v2 on the accepted transport; legacy v1 explicit compatibility profile unchanged. Minimal exact status/result/error dictionaries, host-approved bounded text, shared admission predicates and existing prepare/start/reset/abort only. Core/Task4 evidence/protected behavior remain unchanged. LIVE_EXTERNAL participant START conservatively unavailable; do not infer device health. Current startAllowed means supported public gateway admission, not guaranteed future I/O. No default profile downgrade or raw state on v2.

Root expressly admits the unchanged existing diagnostic early_tor_fixture.json SHA2564995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2 and fixed_visual_only Condition SHA2566bc38a3f67e337cd6a0f1cf726d154170497a4d1b01e42f969e8227833a7cb94 for fresh Task5 native completion/reset/HMI regression, using new synthetic context. No saved definition edit, forced TOR/end, prior task waiver or prior PASS inheritance. Node production participant/client modules over verified TLS into native Kit are admitted as control-channel round-trip evidence, explicitly not browser/headset/media validation. Native invalid local bundle for load rejection is QA input only, never an executed new study. QA must retain exact bounded helpers and current-task input/authority receipts.

Fresh independent four-tier CLASS_C QA required: all repository/JS checks, native smoke, all participant response/privacy/catalog/selection/repeat/loadfailure/terminal/permission/action cases, relevant existing simulator and WSS security/resource/lifecycle regression including live Kit sentinel and three reconnect/re-enable/shutdown cycles. InitialQA0 then at most3 repairs. Only PRE_QA_READY permits delegation. Task5 never merges before manual acceptance.
""" + text[end:]
MANIFEST.write_text(text, encoding="utf-8")
handoff = dict(task_id="TASK-0030", task_revision=anchor["task_revision"], source_commit=BASE, approved_design="docs/qa/evidence/TASK-0030/research/design-r1.md", exact_source_scope=SCOPE, anchor=str(ANCHOR), expected_canonical_sha256=q.sha256_json(anchor), obligation_digest=q.pre_qa_obligation_digest(record), obligation_count=len(obligations), test_names=TESTS)
(ROOT / "docs/qa/evidence/TASK-0030/orchestrator/frozen_authority_handoff.json").write_text(json.dumps(handoff, indent=2) + "\n", encoding="utf-8")
assert not q.validate_pre_qa_record(q.parse_pre_qa_manifest(MANIFEST))
print(json.dumps(handoff))
