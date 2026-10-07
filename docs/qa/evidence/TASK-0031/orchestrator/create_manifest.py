"""Root administrative task-template instantiation, before Research/Implementation."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
target = ROOT / "docs/tasks/active/TASK-0031-xr-task-06-lifecycle-controls.md"
assert not target.exists()
text = (ROOT / "docs/tasks/TEMPLATE.md").read_text(encoding="utf-8")
text = text.replace("TASK-XXXX", "TASK-0031").replace("Short descriptive title", "XR Integration Task 6: remote lifecycle controls and command audit")
text = text.replace("**Status:** DRAFT", "**Status:** RESEARCHING").replace("YYYY-MM-DD", "2026-10-07")
text = text.replace("v0.8.0 unless superseded by an accepted release", "v0.8.0; accepted xr-integration de8f3f4d84645aa5ed1cfa5752a4c542fef28793")
text = text.replace("Preserve the request faithfully. Do not reinterpret scientific intent.", """Researcher explicitly accepts Task5 source2489e40 despite not having manually inspected everything. Acceptance-only de8f3f4 records that limitation, preserves original manifest/evidence, and is fast-forwarded/pushed to xr-integration. New working branch codex/xr-task-06-lifecycle-controls starts from de8f3f4, matching recent XR branch naming. This is XR Integration Task6, not repository/main Task6. Preserve all accepted Task5 evidence, QA, source history and architecture decisions. Do not merge Task6 until manual acceptance.

Safely allow XR/WebXR START, RESET and ABORT through existing StudyService/PlatformRuntime. Never directly manipulate vehicle state, ScenarioManager internals, physics or USD. Existing lifecycle remains authoritative. Fail closed on invalid lifecycle; duplicate/replayed START must not execute twice. Structured results contain requested command, accepted/rejected, resulting simulator state and safe rejection reason. Record command audit through existing logging architecture: XR session ID, command, request/sequence ID, server receive time, accepted/rejected and resulting lifecycle state. Do not require or expose unnecessary participant identity.

Focused valid/invalid START, duplicate/replayed START, RESET, ABORT, repeated commands, structured rejection, audit logging and reconnect/session safety tests. Normal implementation -> initialQA (zero repairs) -> up to3 automatic repair cycles -> PASS or HUMAN_REVIEW_REQUIRED. PASS: exact changed files/tests, commit/push Task6 feature branch and stop for manual acceptance. No Task6 merge.""")
text = text.replace("Why this change is needed for the simulator/research workflow.", "Provide explicit authoritative remote lifecycle outcomes and traceable XR command provenance without introducing another simulator/lifecycle or bypassing scientific safeguards.")
text = text.replace("`CLASS_A | CLASS_B | CLASS_C`", "`CLASS_C`")
text = text.replace("**classification_rationale:** ...", "**classification_rationale:** Lifecycle mutations, replay protection, receipt schema evolution and durable audit touch interacting security/runtime/recording boundaries; full applicable design and independent native QA required.")
text = text.replace("**allow_list_pattern_id:** `N/A` or exact ID", "**allow_list_pattern_id:** `N/A`").replace("**allow_list_pattern_version:** `N/A` or exact version", "**allow_list_pattern_version:** `N/A`")
text = text.replace("**affected_domains:** ...", "**affected_domains:** Narrow XR command admission/receipt/protocol/client and existing service/logging audit seam, exact scope pending Research approval.")
text = text.replace("**protected_domains:** ...", "**protected_domains:** Task5/4/3/1 accepted evidence and source history; unaccepted Task2; governance; USD/physics/vehicle/traffic/perception/HMI/Conditions/scenario/provider semantics; deterministic lifecycle/reset/shutdown; participant data/privacy; existing v1/v2 contracts and desktop operation.")
text = text.replace("**expected_file_scope:** ...", "**expected_file_scope:** Research must propose exact minimal source scope; Root freezes before Implementation. Task6 manifest/evidence and narrowly scoped Git byte-preservation metadata separately permitted. No speculative scientific/core lifecycle changes.")
text = text.replace("**known_pattern_reused:** `None` or exact ID/version", "**known_pattern_reused:** `None`")
text = text.replace("### In scope\n\n- ...", "### In scope\n\n- Existing WSS control channel, explicit compatible versioned lifecycle receipts and allowed typed commands.\n- Existing service/logger narrow audit integration, no independent XR research logger.\n- Focused Python/JS tests, full applicable native safety/regression/security/reconnect/shutdown evidence.")
text = text.replace("### Out of scope\n\n- ...", "### Out of scope\n\n- New transport, media/headset/gaze transport, generic Kit dispatch, vendor/private APIs.\n- Second lifecycle/service owner; direct world/ScenarioManager mutation; research-definition changes.\n- Governance changes, accepted evidence reinterpretation, participant identity invented for audit, Task2 acceptance or Task6 merge.")
text = text.replace("List current behavior that must remain unchanged.\n\n- ...", "Accepted Task5 minimal status/catalog/selection and exact v1/v2 schemas/defaults remain. Existing WSS TLS/authentication/allowlist/bounds/replay/queues/rates/ownership and same editor-owned service remain. Preserve all accepted evidence bytes and history, never overwrite participant data, never alter science/USD/physics or existing deterministic lifecycle. Existing remote command implementation is reused and hardened/augmented only where needed; do not pretend Task5 lacked its existing methods.")
text = text.replace("List any decisions that require explicit researcher approval. If none: `None identified`.", "None identified beyond this task's explicitly authorized lifecycle/receipt/audit scope. Any actual scientific/governance/architecture-invariant conflict must be reported, not silently resolved.")
text = text.replace("- [ ] AC-1 ...\n- [ ] AC-2 ...", """- [ ] AC-1 START/RESET/ABORT route only validated authenticated allowlisted intent through existing StudyService/PlatformRuntime, preserving lifecycle/permission/preparation/freshness checks.
- [ ] AC-2 Invalid/stale/duplicate/replayed commands mutate zero times; an admitted START executes at most once; reset/abort/reconnect never replay a mutation.
- [ ] AC-3 Explicit versioned bounded structured result/rejection identifies requested command, accepted/rejected, authoritative resulting state and safe reason; accepted v1/v2 contracts stay exact.
- [ ] AC-4 Existing logging architecture durably records bounded typed XR session/command/request/sequence/server receive clock-domain/outcome/resulting-state provenance, including relevant rejection paths; no unnecessary participant identity or raw/secret/error leakage.
- [ ] AC-5 Audit failure/queue/TTL/shutdown/resource handling is explicit and fail closed, never falsely claims durable success or duplicates a lifecycle.
- [ ] AC-6 Focused requested tests, legacy/new JS, four required repository commands and independently anchored frozen Pre-QA pass.
- [ ] AC-7 Independent full applicable native/client QA proves actual START, deterministic RESET, ABORT, structured outcomes/audit correlation, replay/reconnect and cleanup with scientific/desktop regression intact.
- [ ] AC-8 Accepted Task5/earlier evidence/history/decisions and unaccepted Task2 preserved; PASS candidate committed/pushed only; Task6 merge/manual acceptance pending.""")
text = text.replace("**pre_qa_obligations_frozen:** `NO | YES`", "**pre_qa_obligations_frozen:** `NO`")
text = text.replace("**Route:** PENDING", "**Route:** Research proposes minimal integration; Root approves/freeze authority before Implementation.")
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(text, encoding="utf-8", newline="\n")
print(str(target))
