"""Root administrative one-shot freeze. Never regenerate candidate authority."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from tools.qa import qa_harness as q

BASE = "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
REV = "TASK-0031-XR6-R1"
APPROVAL = "TASK31-OWNER-XR6-20261007"
AUTH = "Orchestrator approved TASK-0031 design-r1; explicit researcher XR Task6 request " + APPROVAL
OUT = Path(__file__).resolve().parent
MANIFEST = ROOT / "docs/tasks/active/TASK-0031-xr-task-06-lifecycle-controls.md"
ANCHOR = Path("C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task31-xr6-preqa-anchor.json")
CORE = "extension/llm_pda.simulator/llm_pda_simulator/"
TESTS = {
    "test_xr_lifecycle_receipts.py": ["v1_v2_exact_contracts_and_v3_pin", "command_receipt_matches_actual_service_and_terminal_observation", "all_v3_responses_remain_safe_and_correlated", "receipt_types_codes_clock_and_size_bounds"],
    "test_xr_command_audit.py": ["exclusive_bounded_journal_has_no_participant_or_secret_fields", "intent_flush_fsync_precedes_mutation_permission", "post_mutation_failure_preserves_truth_without_retry", "receive_clocks_precede_queue_delay_and_ignore_browser_clock", "before_trial_after_reset_abort_and_no_stage_audit", "writer_ticket_file_limits_and_close_failure_retains_ownership"],
    "test_xr_lifecycle_dispatcher.py": ["authenticated_replay_permission_rate_and_session_denials_are_audited", "ttl_revision_and_disconnect_during_intent_never_execute", "overload_reserves_denial_closes_and_preserves_admitted_records", "pending_reset_abort_and_stage_invalidation_convert_to_cancelled", "exactly_one_service_mutation_after_durable_intent", "untrusted_malformed_bytes_are_counters_not_audit_payloads"],
    "test_xr_lifecycle_session_cleanup.py": ["closing_receipt_and_outcome_drain_before_rotation", "reconnect_never_replays_unknown_or_completed_mutation", "fatal_audit_latch_and_shutdown_drain_are_bounded", "static_public_logging_factory_needs_no_second_service_or_desktop_writer"],
}
SCOPE = ["app_exts/llmpda.xr.gateway/llmpda_xr_gateway/" + n + ".py" for n in ("host", "protocol", "session", "dispatcher", "wss", "extension", "lifecycle")]
SCOPE += [CORE + n + ".py" for n in ("study_service", "experiment_logger", "xr_command_audit")]
SCOPE += ["clients/xr_gateway/protocol.js", "clients/xr_gateway/wss_transport.js", "clients/xr_gateway/lifecycle_client.js", "clients/xr_gateway/tests/lifecycle.test.mjs", "tools/create_xr_gateway_credentials.ps1", "tools/launch_xr_lifecycle.py", "docs/XR_LIFECYCLE_CONTROLS.md"]
SCOPE += ["tests/" + name for name in TESTS]
assert len(SCOPE) == 21
obligations = []
def add(kind, target, **kw):
    obligations.append(dict(requirement_id=f"XR6-{len(obligations)+1:03}", verification_type=kind, target=target, required=True, **kw))
for path in SCOPE:
    add("file_exists", path)
for filename, names in TESTS.items():
    for name in names:
        add("test_exists", "tests/" + filename + "#test_" + name)
    add("test_passes", "discover:tests/" + filename)
for prefix, suites in (("gateway", ("protocol", "host", "session", "dispatcher", "wss", "lifecycle")), ("participant", ("projection", "selection", "protocol", "transport", "lifecycle"))):
    for suite in suites:
        path = f"tests/test_xr_{prefix}_{suite}.py"
        add("path_unchanged", path, reference=BASE)
        add("test_passes", "discover:" + path)
protected = ["AGENTS.md", "PROJECT_RULES.md", "docs/XR_WEBXR_GOVERNANCE.md", "scenarios", "conditions", "scenes", "apps", "tools/qa", "tools/launch_xr_gateway.py", "tools/launch_xr_participant.py", "tools/launch_meta_xr_simulator.py", "clients/xr_gateway/participant_client.js", "clients/xr_gateway/tests/gateway.test.mjs", "clients/xr_gateway/tests/participant.test.mjs", "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/participant.py", "docs/XR_PROTOCOL_GATEWAY.md", "docs/XR_PARTICIPANT_STATUS.md", "docs/qa/evidence/TASK-0028", "docs/qa/evidence/TASK-0029", "docs/qa/evidence/TASK-0030", "docs/tasks/completed"]
protected += [CORE + n + ".py" for n in ("platform_runtime", "scenario_manager", "world_port", "omniverse_world_adapter", "trial_state", "hmi", "perception", "traffic_provider", "ego_controller", "warning_decision", "condition_manager")]
for path in protected:
    assert (ROOT / path).exists(), path
    add("path_unchanged", path, reference=BASE)
record = dict(schema="llm_pda_pre_qa_v1", task_id="TASK-0031", freeze_authority=AUTH, obligations=obligations)
anchor = dict(schema="llm_pda_pre_qa_anchor_v1", task_id="TASK-0031", task_revision=REV, trust_design_revision="PRE_QA_TRUST_V1", source_commit=BASE, researcher_approval_reference=APPROVAL, obligations=obligations)
assert not ANCHOR.exists() and not (OUT / "frozen_authority_handoff.json").exists()
ANCHOR.write_text(json.dumps(anchor, indent=2) + "\n", encoding="utf-8")
digest = q.sha256_json(anchor)
block = "### Frozen Pre-QA obligations\n\n" + "\n".join([
    "**pre_qa_schema:** `llm_pda_pre_qa_v1`", "**pre_qa_obligations_frozen:** YES", "**pre_qa_freeze_authority:** " + AUTH,
    "**pre_qa_task_revision:** `" + REV + "`", "**pre_qa_source_commit:** `" + BASE + "`",
    "**pre_qa_researcher_approval_reference:** `" + APPROVAL + "`", "**pre_qa_obligation_digest:** `" + q.pre_qa_obligation_digest(record) + "`",
]) + "\n\nApproved external read-only anchor: " + str(ANCHOR) + ". Root independently holds/supplies expected canonical SHA256 " + digest + "; never default authority from candidate-controlled files.\n\n```json\n" + json.dumps({k: record[k] for k in ("schema", "task_id", "obligations")}, indent=2) + "\n```\n"
text = MANIFEST.read_text(encoding="utf-8")
a = text.index("### Frozen Pre-QA obligations")
b = text.index("\n## 7.", a)
text = text[:a] + block + text[b:]
text = text.replace("**Status:** RESEARCHING", "**Status:** READY_FOR_IMPLEMENTATION", 1)
text = text.replace("**expected_file_scope:** Research must propose exact minimal source scope; Root freezes before Implementation. Task6 manifest/evidence and narrowly scoped Git byte-preservation metadata separately permitted. No speculative scientific/core lifecycle changes.", "**expected_file_scope:** Exact21 implementation paths in orchestrator/frozen_authority_handoff.json; Task6 manifest/evidence and Root append-only Git byte-preservation metadata separately allowed. No other source/test/accepted artifact changes.")
a = text.index("## 8. Orchestrator design decision")
b = text.index("\n## 9.", a)
text = text[:a] + """## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** TASK-0031-XR6-R1 / research/design-r1.md
**Acceptance criteria frozen:** YES

Approve explicit v3 lifecycle receipts and mandatory audit; v1/v2 exact schemas/defaults preserved. Existing StudyService/PlatformRuntime remain sole lifecycle authority. Add only static public StudyService/ExperimentLogger journal factories and typed operational audit module, without a second service/trial logger or scientific-file/schema changes. One bounded writer: durable intent before mutation, fresh owner admission recheck, durable outcome before receipt. Actual TLS final-frame receive clocks sampled before decode/queue, units/domains explicit. Truthful post-mutation audit failure reports actual accepted result and latches remote admission closed; no retry/rollback/automatic reenable.

Authenticated fully validated lifecycle audit admission is bounded34 attempts (32+2 reserved denials), tickets8, journal1024 attempts/4MiB, records1024 bytes. Retain admitted provenance through rejection/close/invalidation; unadmitted hostile/overflow bytes are bounded redacted counters with zero mutations and no false completeness guarantee. Queue/TTL/revision/replay/permission/public lifecycle checks remain fail closed. Synchronous owned shutdown drains cancellations/frozen outcomes on owner context within10s; incomplete drain/surviving writer is failure, not zero-resource success.

Root expressly admits unchanged diagnostic early_tor_fixture.json SHA2564995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2, saved fixed_visual_only SHA2566bc38a3f67e337cd6a0f1cf726d154170497a4d1b01e42f969e8227833a7cb94 and no_warning_control SHA25669077a68268736516ee488bef570c0d6d09c2993aa528c605d33215be1272089 for fresh Task6 native scientific/desktop regression, unique synthetic context, no changed definitions/forced TOR/end or prior waiver/PASS inheritance. QA-only invalid local bundle may test existing load rejection without executing a study. Fresh Node production LifecycleClient modules with exact HTTPS Origin/compression disabled/public ephemeral CA and verified TLS are admitted as native control-channel round-trip, not browser/headset/media evidence. Explicit bounded QA audit I/O injection may test pre/post-mutation durability failure only through the new audit test-constructor seam; never corrupt scientific logger/files or exhaust real disk. New current-task helpers/authority/input receipts required. Public same-context viewport next_frame_async render barrier and natural clean exit remain mandatory; no vendor/profile/assertion bypass.

Full fresh four-tier CLASS_C QA: frozen Pre-QA, required four repository commands, all old/new JS, native smoke, actual START/reset/abort/completion/TOR/HMI/desktop/logging, lifecycle receipt/journal correlation and fail-closed cases, full relevant WSS security/sentinel and three reconnect/re-enable/shutdown cycles including writer/file ownership. No Task6 merge before manual acceptance; initialQA0 and maximum3 repairs.
""" + text[b:]
MANIFEST.write_text(text, encoding="utf-8")
handoff = dict(task_id="TASK-0031", task_revision=REV, source_commit=BASE, approved_design="docs/qa/evidence/TASK-0031/research/design-r1.md", exact_source_scope=SCOPE, anchor=str(ANCHOR), expected_canonical_sha256=digest, obligation_digest=q.pre_qa_obligation_digest(record), obligation_count=len(obligations), test_names=TESTS, baseline_snapshot_sha256="b5afc46609c42f0f5bfb7bc7ad1c868c068a872a439b61c43a4a922413145aec")
(OUT / "frozen_authority_handoff.json").write_text(json.dumps(handoff, indent=2) + "\n", encoding="utf-8")
assert not q.validate_pre_qa_record(q.parse_pre_qa_manifest(MANIFEST))
attrs = ROOT / ".gitattributes"
original = attrs.read_bytes()
assert original == (OUT / "attributes_before_task6.txt").read_bytes()
existing = original.decode()
new_paths = [p for p in SCOPE if p + " -text" not in existing]
new_paths += ["docs/tasks/active/TASK-0031-xr-task-06-lifecycle-controls.md", "docs/qa/evidence/TASK-0031/**"]
append = "\n# Preserve exact QA candidate bytes for XR Integration Task 6.\n" + "".join(p + " -text\n" for p in new_paths)
attrs.write_bytes(original + append.encode())
(OUT / "attributes_approved_append.txt").write_bytes(append.encode())
print(json.dumps(dict(anchor_canonical_sha256=digest, obligation_count=len(obligations), exact_scope=len(SCOPE), handoff_raw_sha256=hashlib.sha256((OUT / "frozen_authority_handoff.json").read_bytes()).hexdigest())))
