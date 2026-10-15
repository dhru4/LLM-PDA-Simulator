# TASK-0035 - XR Task 8 Quest HTTPS reachability



**Status:** USER_ACCEPTED

**Created:** 2026-10-13  

**Owner:** Orchestrator  

**Baseline version:** Task34 installed candidate; previous XR evidence retained



Current approved scope and acceptance are sections35-38; sections28-31 remain historical. Earlier campus-network

scope/exclusions below are preserved historical findings, superseded only where

the later hotspot continuation explicitly says so.



## 1. Researcher request



The researcher reports that the packaged demo loads, opens and starts streaming,

but Quest Browser on the same campus/work Wi-Fi reports the address unreachable.

One additional investigation/repair cycle is authorized. Later explicit direction:

**Pause for campus IT**. Commit/push remain held. Reopening behavior remains out of scope.



## 2. Purpose / user value



Establish trusted HTTPS access to the existing participant page from the Quest.



## 3. Classification and scope



**task_class:** `CLASS_B`  

**classification_rationale:** Uncertain physical-network ingress requires investigation.  

**allow_list_pattern_id:** N/A  

**allow_list_pattern_version:** N/A  

**affected_domains:** Participant HTTPS reachability and deployment prerequisites.  

**protected_domains:** All simulator/scientific behavior, Task7, CloudXR, TLS/authentication.  

**expected_file_scope:** This manifest and new TASK-0035 diagnostic evidence only until design approval.  

**known_pattern_reused:** None



### In scope



- Read-only network/interface/effective-firewall inspection and bounded Quest reachability probes.

- Evidence-based diagnosis; a demonstrated repair would require frozen design and normal gates.



### Out of scope



- Reopening/restart investigation, stopping during scene loading, unrelated Task7 tests.

- Trial START, scientific/USD/physics changes, another gateway/protocol, CloudXR redesign.

- TLS bypass, campus-policy bypass, blanket firewall changes, public tunnels or DNS redesign.

- Commit, push, merge, tags or release acceptance.



## 4. Protected baseline behavior



Preserve all prior XR source, evidence, hashes, checkpoints and QA history. Task34 local

HTTPS/WSS PASS remains scoped to the checks actually performed; it is not remote Quest PASS.

Task7 post-ABORT/reconnect START Confirm/look-focus remains unresolved, cause UNKNOWN;

second pinch/START blocked or unexecuted. This task neither fixes nor reinterprets it.



Installed candidate: `D:/ov/XR Demo/LLM-PDA-XR-Demo.exe`, prior verified SHA-256

`b57a2cf4dfb8f202c2f72be85ef245cd9c427dc5bbf52451b3d430b021dadf63`.

No production, executable, private profile/certificate, firewall or Git-index mutation

was performed by this investigation. Existing staged changes remain staged.



## 5. Researcher-controlled decisions



Campus network changes require its authorized administration. Researcher explicitly chose

to pause for campus IT instead of moving both devices to a private peer network.



## 6. Acceptance criteria



- [x] Record exact endpoint, current PC/Quest addresses, network type and read-only findings.

- [ ] Resolve the demonstrated ingress obstacle without weakening TLS/authentication.

- [ ] Physical Quest loads the current trusted HTTPS enrollment page without bypass or trial START.

- [ ] Applicable implementation validation, Pre-QA and independent QA, if a repair is needed.

- [x] Preserve prior evidence and do not commit/push.



### Frozen Pre-QA obligations

Current authority is section36 explicit extra cycle4, four-file scope. Historical
repair3 FAIL and all earlier anchors remain preserved.

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator /root section36 approved one expressly authorized additional cycle4
**pre_qa_task_revision:** `XR8-RESTART-REPAIR4-20261014`
**pre_qa_source_commit:** `e3a8cf46954c83e4850311e64327fd55605ca451`
**pre_qa_researcher_approval_reference:** `XR8-EXPLICIT-ONE-EXTRA-CYCLE4-20261014`
**pre_qa_obligation_digest:** `956f1695c93dc042a79194568122ef4dcd09b5069026ce2e73a1f2c0396e3ac2`

Approved anchor: C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task35-xr8-restart-repair4-20261014-anchor.json
Independently supplied expected canonical SHA256: 78f55ab7ced4c10348c498d9b9f33cbbe258b9f34e025162df9ee84310f5aed6.
Never derive expected digest from candidate-controlled contents.

```json
{
  "schema": "llm_pda_pre_qa_v1",
  "task_id": "TASK-0035",
  "freeze_authority": "Orchestrator /root section36 approved one expressly authorized additional cycle4",
  "obligations": [
    {
      "requirement_id": "XR8-HOTSPOT-001",
      "verification_type": "file_exists",
      "target": "tools/xr_demo_hotspot.py",
      "required": true
    },
    {
      "requirement_id": "XR8-HOTSPOT-002",
      "verification_type": "file_exists",
      "target": "tools/xr_demo_runtime.py",
      "required": true
    },
    {
      "requirement_id": "XR8-HOTSPOT-003",
      "verification_type": "file_exists",
      "target": "tools/xr_demo_launcher.py",
      "required": true
    },
    {
      "requirement_id": "XR8-HOTSPOT-004",
      "verification_type": "file_exists",
      "target": "tools/build_xr_demo_exe.py",
      "required": true
    },
    {
      "requirement_id": "XR8-HOTSPOT-005",
      "verification_type": "file_exists",
      "target": "tests/test_xr_demo_hotspot.py",
      "required": true
    },
    {
      "requirement_id": "XR8-HOTSPOT-006",
      "verification_type": "file_exists",
      "target": "tests/test_xr_demo_launcher.py",
      "required": true
    },
    {
      "requirement_id": "XR8-HOTSPOT-007",
      "verification_type": "file_exists",
      "target": "tests/test_xr_demo_packaging.py",
      "required": true
    },
    {
      "requirement_id": "XR8-HOTSPOT-008",
      "verification_type": "file_exists",
      "target": "docs/XR_DEMO_EXE.md",
      "required": true
    },
    {
      "requirement_id": "XR8-HOTSPOT-009",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_demo_hotspot.py",
      "required": true
    },
    {
      "requirement_id": "XR8-HOTSPOT-010",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_demo_launcher.py",
      "required": true
    },
    {
      "requirement_id": "XR8-HOTSPOT-011",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_demo_lan.py",
      "required": true
    },
    {
      "requirement_id": "XR8-HOTSPOT-012",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_demo_packaging.py",
      "required": true
    },
    {
      "requirement_id": "XR8-HOTSPOT-013",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/extension.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-014",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/scenario_editor.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-015",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/study_service.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-016",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-017",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/xr_command_audit.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-018",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/protocol.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-019",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/participant.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-020",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/session.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-021",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/dispatcher.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-022",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/lifecycle.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-023",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/host.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-024",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/extension.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-025",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/wss.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-026",
      "verification_type": "path_unchanged",
      "target": "clients/xr_gateway/protocol.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-027",
      "verification_type": "path_unchanged",
      "target": "clients/xr_gateway/wss_transport.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-028",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/hmi.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-029",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.participant/config/extension.toml",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-030",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.participant/llmpda_xr_participant/__init__.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-031",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-032",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-033",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/package.json",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-034",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/index.html",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-035",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/style.css",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-036",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/enroll.html",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-037",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/enroll.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-038",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/copy.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-039",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/client.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-040",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/app.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-041",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/interaction.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-042",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/panel.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-043",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/media.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-044",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/dependencies.json",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-045",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/README.md",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-046",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/vendor/cloudxr.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-047",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/vendor/CLOUDXR-LICENSE",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-048",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/vendor/cloudxr-package.json",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-049",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/vendor/iwer.min.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-050",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/vendor/IWER-LICENSE",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-051",
      "verification_type": "path_unchanged",
      "target": "tools/launch_xr_interface.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-052",
      "verification_type": "path_unchanged",
      "target": "tools/serve_xr_participant.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-053",
      "verification_type": "path_unchanged",
      "target": "tools/fetch_xr_participant_dependencies.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-054",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_interface_protocol.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-055",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_interface_preparation.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-056",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_interface_audit.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-057",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_interface_composition.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-058",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_interface_web_host.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-059",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_interface_launch.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-060",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/tests/app.test.mjs",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-061",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/tests/input.test.mjs",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-062",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/tests/media.test.mjs",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-063",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/tests/security.test.mjs",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-064",
      "verification_type": "path_unchanged",
      "target": "docs/XR_PARTICIPANT_INTERFACE.md",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-065",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.participant/llmpda_xr_participant/warning_view.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-066",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_warning_view.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-067",
      "verification_type": "path_unchanged",
      "target": "docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-068",
      "verification_type": "path_unchanged",
      "target": "docs/XR_WEBXR_GOVERNANCE.md",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-069",
      "verification_type": "path_unchanged",
      "target": "scenes/highway_v4_physics.usda",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-070",
      "verification_type": "path_unchanged",
      "target": "tools/launch_kit1103.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-HOTSPOT-071",
      "verification_type": "path_unchanged",
      "target": "tools/qa/qa_harness.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-REPAIR1-071",
      "verification_type": "file_exists",
      "target": "tools/xr_demo_kit_bootstrap.py",
      "required": true
    },
    {
      "requirement_id": "XR8-REPAIR1-072",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_dead_legacy_lease_archived_without_changing_run",
      "required": true
    },
    {
      "requirement_id": "XR8-REPAIR1-073",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_live_reused_or_unqueryable_owner_blocks_recovery",
      "required": true
    },
    {
      "requirement_id": "XR8-REPAIR1-074",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_ambiguous_child_or_listener_blocks_recovery",
      "required": true
    },
    {
      "requirement_id": "XR8-REPAIR1-075",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_recovery_rechecks_lease_under_os_mutex",
      "required": true
    },
    {
      "requirement_id": "XR8-REPAIR1-076",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_abandoned_mutex_does_not_prove_stale_lease",
      "required": true
    },
    {
      "requirement_id": "XR8-REPAIR1-077",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_new_lease_records_process_creation_and_child_identity",
      "required": true
    },
    {
      "requirement_id": "XR8-REPAIR1-078",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_cleanup_never_deletes_archived_lease_or_prior_run",
      "required": true
    },
    {
      "requirement_id": "XR8-REPAIR1-079",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_native_readiness_waits_original_render_completion",
      "required": true
    },
    {
      "requirement_id": "XR8-REPAIR1-080",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_render_wait_timeout_or_target_change_blocks_ready",
      "required": true
    },
    {
      "requirement_id": "XR8-REPAIR1-081",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_stop_cancels_only_wrapper_render_wait",
      "required": true
    },
    {
      "requirement_id": "XR8-REPAIR1-082",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_drain_failure_records_bounded_original_public_facts",
      "required": true
    },
    {
      "requirement_id": "XR8-REPAIR2-083",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_render_initial_missing_target_waits_without_starting_task",
      "required": true
    },
    {
      "requirement_id": "XR8-REPAIR2-084",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_render_initial_handle_zero_is_valid",
      "required": true
    },
    {
      "requirement_id": "XR8-REPAIR2-085",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_render_initial_target_becomes_available_starts_once",
      "required": true
    },
    {
      "requirement_id": "XR8-REPAIR2-086",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_render_initial_target_timeout_remains_not_ready",
      "required": true
    },
    {
      "requirement_id": "XR8-REPAIR2-087",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_render_foreign_context_or_stage_is_terminal",
      "required": true
    },
    {
      "requirement_id": "XR8-REPAIR2-088",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_render_target_change_after_admission_is_terminal_without_retry",
      "required": true
    },
    {
      "requirement_id": "XR8-REPAIR2-089",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_render_coroutine_failure_records_finite_target_diagnostic",
      "required": true
    },
    {
      "requirement_id": "XR8-REPAIR2-090",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_render_stop_during_initial_wait_creates_no_task",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART1-001",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_windows_paired_status_reader_and_original_publisher_replace_held_snapshot",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART1-002",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_windows_ordinary_reader_blocks_replacefile_without_fallback",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART1-003",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_snapshot_first_publish_is_no_overwrite_and_replacement_failure_is_terminal",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART1-004",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_status_reader_closes_handle_and_preserves_strict_validation",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART1-005",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_gui_receipt_writer_supports_live_shared_reader",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART1-006",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_failure_diagnostic_is_persisted_before_failed_status_publish",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART1-007",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_gui_three_same_window_cycles_create_fresh_controller",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART1-008",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_gui_terminal_event_keeps_start_disabled_until_exact_worker_exits",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART1-009",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_gui_stale_generation_events_do_not_change_current_controls",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART1-010",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_old_qa_timer_cannot_stop_new_generation",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART1-011",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_stop_close_terminal_events_cancel_owned_qa_timer",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART1-012",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_no_qa_timer_schedules_no_stop_callback",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART1-013",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_failed_cleanup_retains_current_owner_and_blocks_restart",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART1-014",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_stopping_reason_distinguishes_cancel_child_expiry_and_health",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART1-015",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_stopping_reason_is_decided_before_cleanup_and_redacts_payloads",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART4-001",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_status_open_reacquires_only_windows_missing_and_sharing_errors",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART4-002",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_status_open_access_denied_and_other_codes_fail_fast",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART4-003",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_status_open_attempt_limit_and_monotonic_deadline_fail_closed",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART4-004",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_status_open_late_success_closes_handle_and_is_rejected",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART4-005",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_status_post_open_read_and_parser_errors_are_not_retried",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART4-006",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_status_after_acquisition_keeps_five_second_freshness_and_identity",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART4-007",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_status_acquisition_closes_handles_on_conversion_and_validation_failure",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART4-008",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_bounded_status_acquisition_preserves_ordinary_stop_reason",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART4-009",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_original_snapshot_publisher_concurrent_acquisition_has_no_false_invalid",
      "required": true
    },
    {
      "requirement_id": "XR8-RESTART4-010",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_launcher.py#test_exact_status_rejection_reaches_finite_existing_receipt_before_cleanup",
      "required": true
    }
  ]
}
```

## 7. Research / Solution Design



**Research Agent status:** Investigation recorded; external network obstacle unresolved.



See `docs/qa/evidence/TASK-0035/research/quest_https_reachability_r1.md` and

`docs/qa/evidence/TASK-0035/orchestrator/network_findings.md`.



Initial page uses launcher-owned TCP19444. Existing direct authenticated WSS uses Kit-owned

TCP19443. CloudXR signaling loopback49100 must not be exposed to repair page access.

The confirmed URL is correct. Current firewall evidence does not justify adding rules.

With Quest awake, the PC reports its Wi-Fi neighbor Unreachable and returns local

destination-host-unreachable responses. Campus isolation/routing is strongly suspected;

the exact organizational policy is not independently confirmed. No source defect demonstrated.



Recommended next step: campus IT verifies authorized peer communication and the two ingress

ports. After that, record fresh addresses and validate actual Quest HTTPS access. Do not infer

remote success from local GETs. Primary technical sources are recorded in the research report.



**Research handoff:** `BLOCKED_TECHNICAL_UNCERTAINTY`



## 8. Orchestrator design decision



**Decision:** No production/firewall repair justified by current evidence.  

**Approved design revision:** Read-only investigation only  

**Acceptance criteria frozen:** NO



## 9. Implementation record



**Implementation Agent status:** NOT_DISPATCHED  

**Files changed:** New Task35 manifest/research/diagnostic records only.  

**Tests added/updated:** None.  

**Deviations / blockers:** Await campus IT; researcher explicitly paused.  

**Implementation handoff:** `READY_FOR_QA: NO`



### Approved hotspot r2 implementation (current; historical investigation above retained)



**Implementation Agent status:** COMPLETE.

**Implementation handoff:** READY_FOR_PRE_QA: YES. Native QA pending.



Implemented exact eight-file allowlist: tools/xr_demo_hotspot.py NEW,

tests/test_xr_demo_hotspot.py NEW; tools/xr_demo_runtime.py,

tools/xr_demo_launcher.py, tools/build_xr_demo_exe.py,

tests/test_xr_demo_launcher.py, tests/test_xr_demo_packaging.py,

docs/XR_DEMO_EXE.md. Before source/build receipts and prior b57a2cf4... EXE are

retained under implementation/hotspot_r2 and ignored build/xr-demo-task35-before.exe.

No LAN helper/tests, bootstrap, original Task7/server/gateway/media/scientific

source, Task33/34 history, governance or externally owned anchor was changed.

Source receipt explicitly verifies unchanged LAN helper/bootstrap raw hashes.



Fixed hidden standard-token System32 Windows PowerShell5 encoded command collects

only read-only modern default-uplink WinRT tethering state/GUID and current kernel

adapter/address plus WinRT IPv4/prefix scalars. It never collects SSID/password,

uses legacy ICS/UAC, mutates networking or launches another service. A10s process

bound, capped arrays/JSON/file read, strict versioned schema/types/duplicate-key

checks, sanitized frozen DLL/environment and redacted finite errors contain failures.

Exactly one Up Microsoft Wi-Fi Direct component/PnP/provider/driver with wireless

virtual type71/medium9 must match native GUID/index/preferred private IPv4/prefix

and WinRT. Upstream Ethernet/physical Wi-Fi, name/subnet guesses, multiple candidates,

invalid/transient/off state and inconsistent metadata cannot become fallbacks.

This is the approved bounded joint inference, not a universal ICS-private proof.



Explicit v2 windows_mobile_hotspot mode is additive; v1 static and v2 physical LAN

routing stay intact. Immediately before native spawn the hotspot GUID/index/LUID/

IP/prefix is rediscovered and locally bindable. Missing or changed data fails before

Kit; no live rebind or stale-IP fallback. Unchanged lan.issue_leaf/rewrite_endpoints,

pinned external mkcert, original trusted CA/TLS/config validation and fresh private

credentials produce coherent specific-IP HTTPS/WSS/origin/origins/IP-SAN/URL copies.

Only narrow operator GUI note/scalar diagnostic fields changed; owned normal

launcher cleanup/lifecycle and bootstrap remain untouched. No automatic START.



Actual current read-only normal-token qualification PASS: tethering On with Ethernet

upstream present; dynamically selected hotspot192.168.137.1/prefix24, interface5,

GUID1a2eab90-eb7a-441f-bd52-89c780cec042, LUID19985273135824896, standard_token true.

These are observations, never selection constants. Native/WinRT agreement and fresh

identity/address recheck/local bind PASS; actual_hotspot_snapshot.json retained.

Real selected-IP SAN/key/trusted chain/hostname validation passed for HTTPS19444 and

WSS19443, actual private ACLs passed, and original copied interface/control validators

admitted coherent endpoints with original approved scientific/catalog fields.

No CA/trust/firewall/profile or physical network changes by Implementation. Changed

IP/prefix tests are injected metadata fixtures only, not host adapter changes.



All final checks exit0: focused89 tests7.465s; full606 tests177.723s; project validation

43 Python modules/8 scenarios/5 conditions; approved USD paths (USDA text fallback);

normal extension build; actual onefile/windowed EXE build/inventory. Full suite

completed with no timeout/failure; its longer elapsed host run required no repair.

Host tests use verified canonical external TEMP/TMP. New tests cover all ten frozen

named selector/probe cases plus real normal-token/TLS/config qualification, explicit

mode routing/no Ethernet fallback, failed pre-spawn recheck, GUI note/secret redaction,

and actual bundled helper/no private or external script/tool assets. Old physical LAN

and static tests preserved. An early standalone read-only property command had outer

PowerShell quoting noise; fixed encoded-command production probe and final tests pass.

No native app was launched by Implementation; no installed EXE/profile or Git mutation.



Final artifact dist/xr-demo/LLM-PDA-XR-Demo.exe,12,948,342bytes, SHA256

9b8cf26b287e54d1d48432f46c0934f0587fe369f51f5a64236e8be810b7685b.

Actual PYZ212 modules, required20 present, forbidden external modules empty; no CA,

key, mkcert or external PS1 bundled. Existing Python/Tk/PyInstaller pins unchanged.

All eight source hashes and exact collection/build receipt retained under this record.

No design blocker/deviation or further manual help needed for host-side qualification.



Root admits the exact candidate/private mode migration and independently anchored

71-obligation gate before delegating native QA. Current QA requires actual hotspot

native readiness/trusted HTTPS/WSS/original public authenticated session with no trial,

normal owned cleanup and second fresh launch, plus changed-IP/prefix fixtures. No

stop-during-load, Task7 Confirm repair/interpretation or physical Quest reachability/

trust/EnterXR/stereo claim. Task7 Confirm/look-focus remains UNKNOWN/unfixed. No

self-approval, commit/push/merge/tag or manual researcher acceptance by Implementation.



### Approved hotspot repair1 implementation (current; previous records retained)



**Implementation Agent status:** COMPLETE.

**Implementation handoff:** READY_FOR_PRE_QA: YES. Independent native QA pending.



Implemented only the five files authorized in section22: tools/xr_demo_runtime.py,

tools/xr_demo_kit_bootstrap.py, tests/test_xr_demo_launcher.py,

tests/test_xr_demo_packaging.py and docs/XR_DEMO_EXE.md. Source before-copies and

before receipts are retained in implementation/hotspot_repair1; the previous

9b8cf26b candidate is preserved in ignored build/xr-demo-task35-repair1-before.exe.

Hotspot/LAN helpers/tests, GUI/build tool and original Task7/scientific/lifecycle/

media/gateway source were unchanged. No installed EXE/profile, actual retained

private lease/run, networking, trust, Git or native application mutation occurred.



Acquisition now uses a finite process-owned Windows named mutex keyed by canonical

private run root. Typed Win32 handle/creation-FILETIME probes, bounded process

inventory, wildcard exclusive IPv4/IPv6 port checks and two exact lease identity

checks admit only confirmed dead owners. Missing/malformed child evidence, PID

reuse, access denial, live/unqueryable owners, listeners and conflicting pinned

processes remain blocked. An abandoned mutex grants acquisition ownership only;

it never establishes stale process ownership. Only the exact stale lease is

archived create-new with a finite receipt; the previous run stays byte-identical.

New leases record current launcher creation and atomically add owned child creation.

Current cleanup matches the exact current lease; archives/prior runs are untouched.

The frozen own onefile bootloader parent is excluded only after exact image and

live creation/parent identity checks. Other launchers and the actual pinned

kit_root/kit/kit.exe remain conflicts; no adoption, signaling or force termination.



Native readiness borrows the unchanged original media.render_completion() once

through a wrapper-owned task bounded by the launcher's startup deadline. Stop and

status handling continue; the exact native viewport/context targeted two-frame

contract and fresh readiness observations must succeed. Timeout/target change

blocks readiness. Stop cancels only this wrapper task. Existing owned extension

disable, combined original drain, owned stage close, updates and quit order/core

timeouts stay intact. Diagnostics copy only bounded original public scalar/enums

and distinct predicate codes. The first failed phase survives successful failure

cleanup; diagnostic history is capped at32 samples. Prior native assertion/drain

causes remain UNKNOWN and are not reclassified by these offline tests.



All11 frozen named cases were added with faithful process/lease and original

render-contract fixtures. Extra regressions cover the verified packaged parent,

unrelated launcher, actual pinned Kit path and real Windows process/mutex behavior.

Actual standard-token qualification on safe private TEMP fixtures passed current

creation consistency, confirmed absent PID, cross-thread bounded mutex exclusion/

release and bounded process inventory. Existing real hotspot/IP-SAN/trusted TLS/

original configuration admission tests passed in final focused/full checks; no

physical network change was performed. Actual old-lease/native recovery remains

for independent QA, with the retained real case left untouched.



Initial launcher run retained in launcher-initial.log failed one existing assertion:

runtime_identity was overwritten by stage_closed_quit during failure cleanup. The

production callback now preserves the first failure rather than relaxing the test.

A timeout warning exposed coroutine creation after an exhausted budget; remaining

budget is checked before creating close/update coroutines. Final launcher61 tests

PASS, final focused103 tests9.123s PASS, and full620 tests170.263s PASS, all exit0.

Project validation (43 modules/8 scenarios/5 conditions), approved USD interfaces

(USDA text fallback), normal extension build and pinned executable build also exit0.

Host checks use verified external private TEMP/TMP; no native Kit launch by Implementation.



Final candidate: dist/xr-demo/LLM-PDA-XR-Demo.exe,12,957,013bytes, SHA256

48b231a085a3db59a855f0f7ee4921e10465de9e890a534588be79bb682a1136.

Actual inventory contains212 PYZ modules and all20 required modules, no forbidden

external modules or private lease/certificate/archive material. Build pins unchanged.

Exact five-source hashes, build receipt, actual inventory, qualification and checks

are retained under implementation/hotspot_repair1. Source is frozen. No blocker or

design deviation; no QA self-approval, commit/push/merge/tag or manual acceptance.

Root owns the renewed83-obligation gate, candidate install and independent native QA.

Task7 Confirm/look-focus remains UNKNOWN/unfixed; no Quest/stereo claim.



### Approved hotspot repair2 implementation (current; all earlier records retained)



**Implementation Agent status:** COMPLETE.

**Implementation handoff:** READY_FOR_PRE_QA: YES. Independent native QA pending.



Changed only tools/xr_demo_kit_bootstrap.py, tests/test_xr_demo_launcher.py and

docs/XR_DEMO_EXE.md, exactly section25 scope. Before copies/source/build receipts

are retained under implementation/hotspot_repair2; previous48b231 EXE is preserved

in ignored build/xr-demo-task35-repair2-before.exe. Runtime/lease recovery, hotspot/

LAN selectors/tests, GUI/build tool and original Task7/media/gateway/science stayed

unchanged. No native application, actual retained run/archive, private profile,

installed artifact, physical network/trust or Git mutation by Implementation.



NativeBindings borrows the same pinned default-context viewport getter as the

unchanged original render_completion(). Initially absent viewport/context/id/handle

stays pending only within the existing startup deadline; handle0 is valid. Plain

string ID, integer handle/stage ID, exact default context and retained owned stage/

approved root admission reject malformed/getter/foreign targets. Once coherent,

the exact viewport/context/id/handle/stage ID is retained. Task-entry recheck occurs

without an await before the one original coroutine invocation. Actual original

targeted two-frame completion and fresh native facts are still required; failure,

cancellation, unexpected result, timeout and admitted-target change are terminal,

with no retry/relatching. Original media implementation/cleanup limits are unchanged.



Diagnostic samples contain fixed phase/exception enums, attempt0/1 and before/after

presence/default-context/owned-stage/path-match/retained-equality booleans only.

No raw object, ID/handle, path, settings, exception message or secret is serialized.

A failing diagnostic getter remains failure and preserves the original coroutine

exception class. Existing sticky first failure, wrapper-only cancellation and

strict original disable/drain/owned-close/quit sequencing remain intact. Prior

repair1 exact failed target condition remains UNKNOWN, not retroactively inferred.



All eight frozen named cases and two additional getter/malformed/unexpected-result/

redaction/diagnostic-getter task-consumption regressions added. Faithful fixtures

execute the actual protected original coroutine: empty frame_info becomes a real

integer handle, default target is rechecked, next_frame_async receives the retained

viewport and n_frames2, and its targeted frame future must complete. These are

offline contract tests, not claims of observed native rendered frames. Existing

original-coroutine, cancellation, cleanup-order and Windows process/ACL/TLS tests

remain passing. Initial70 tests and final71 launcher tests PASS; no failed attempt

or production fix outside the approved design. All logs retained.



Final focused113 tests9.309s and full630 tests62.762s PASS, all exit0; project

validation43 modules/8 scenarios/5 conditions, approved USD interfaces (USDA text

fallback), normal extension build and pinned EXE build also exit0. Host checks use

verified external private TEMP/TMP; existing real normal-token hotspot/IP-SAN/TLS/

original-config checks pass without physical network changes. Three-source hashes,

build receipt, actual module inventory and command/exit/log receipts are retained.



Final dist/xr-demo/LLM-PDA-XR-Demo.exe is12,957,390bytes, SHA256

992b2df5006919ea20db446e37595a1487ba2bfcf1286ffa0e343a60125fb447.

Actual inventory remains212 PYZ modules/all20 required, forbidden external modules

empty, no private lease/archive/certificate material bundled. Sources frozen; no

blocker/deviation, QA self-approval or manual acceptance. Root owns renewed91 gate,

exact candidate install and independent fresh native/auth/cleanup/second-launch QA.

No START, stale-lease recreation or physical Quest/stereo claim. Task7 Confirm/

look-focus remains UNKNOWN/unfixed; no commit/push/merge/tag by Implementation.



### Approved restart reliability cumulative repair3/3 implementation

**Implementation Agent status:** COMPLETE.
**Implementation handoff:** READY_FOR_PRE_QA: YES; independent same-window QA pending.
**Counter:** Original cumulative3/3, per researcher correction/section31. The existing
implementation/restart_repair1_20261014 folder name is a retained historical miscount,
not a new allowance or reset. Earlier source/evidence/repair records are unchanged.

Changed exactly five approved files: tools/xr_demo_launcher.py,
tools/xr_demo_runtime.py, tools/xr_demo_kit_bootstrap.py,
tests/test_xr_demo_launcher.py and docs/XR_DEMO_EXE.md. Before copies/source/build
receipts and previous992b2df5 EXE (ignored build/xr-demo-task35-restart-repair1-before.exe)
preserved. No other production/test/Task7/media/protocol/science/network/selector/
build-method change; no native, private profile/run/archive, installed EXE or Git
mutation by Implementation. Root independently owns install/gate/QA.

Live native status now uses bounded strict JSON through read-only noninheritable
CreateFileW share7 handles, always closed. Existing destinations use ReplaceFileW
flags0 with a fully closed same-directory temporary snapshot; initial Windows
rename cannot overwrite. No fallback/retry/deletion/truncation after failure.
Bootstrap duplicates only this tiny writer to preserve standalone Kit imports;
actual GUI.record uses runtime's writer. Config/lease readers, five-second exact
run/PID/schema/type health checks and all expiry/timeout/cleanup policies remain.
Failure diagnostic persists first, independently of failed-status publication,
with sticky first fixed phase and bounded samples; errors remain terminal.

GUI allocates a generation only on actual controller/worker creation. Queue and
timer callbacks capture that generation, old events are ignored, and queued old
timers cannot stop a later owner. Stop/close/terminal/before-next-start cancel owned
timers. A terminal event leaves Start/Choose disabled until that exact worker exits
and lease is None; failed cleanup retains owner and blocks restart. Auto-start and
timer=None behavior preserved. Existing optional receipt includes bounded generation
and fixed cleanup reason; cancellation intent cannot overwrite a decided native/
child/expiry branch. No new logger, file, UI, policy, retry or lifecycle system.

All15 frozen named tests added. Actual Windows candidate bootstrap.publish and
GUI.record both replace successfully under held share7 readers; held readers see
complete old JSON and fresh readers complete new JSON. Ordinary-reader negatives,
terminal/no-fallback replacement, first-publication race, fd closure/noninheritability,
strict validation, diagnostic-first failure, original GUI methods with faithful
worker/timer transitions, three fresh owners, retained cleanup and finite/redacted
reasons pass. Initial/final launcher86 PASS; focused128 tests8.477s and full645
tests64.339s PASS, all exit0. Project43 modules/8 scenarios/5 conditions, approved
USD interfaces (USDA fallback), normal extension and pinned EXE build exit0. Verified
external private TEMP/TMP used. No failed implementation check or design deviation.

Frozen candidate dist/xr-demo/LLM-PDA-XR-Demo.exe is12,961,212bytes, SHA256
e0d68a6172f951839a8e769700e1b553f04d7d5edccc4256fce96f6d785c9db2.
Exact five-source/build/inventory/check receipts retained in the implementation
folder; PYZ212/all20 required modules, no forbidden external modules/private assets.
Root uses corrected cumulative3/3 anchor canonical
d08945aeccfb479260c35bdb2ba754ad33b9f528bdeab350a914c74baaa715ea
for106 obligations; Implementation never modified/generated/run that anchor/gate.
The owner's physical-Quest incident cause remains UNKNOWN. Same-window live QA,
not these offline fixtures, establishes current acceptance. Task7 Confirm/look-focus
remains UNKNOWN/unfixed. No automatic extra repair, commit/push/merge/tag or QA
self-approval by Implementation; final disposition remains with root/researcher.

### Explicit additional cumulative cycle4 implementation

**Implementation Agent status:** COMPLETE.
**Implementation handoff:** READY_FOR_PRE_QA: YES; independent same-window QA pending.
This is the single additional researcher-authorized cumulative cycle4, not a reset
or a new three-repair allowance. No further actual repair authorization is inferred.

Changed only tools/xr_demo_runtime.py, tools/xr_demo_launcher.py (diagnostic import/
allowlist only), tests/test_xr_demo_launcher.py and docs/XR_DEMO_EXE.md. Before copies,
build/source receipts and previous e0d68 candidate (ignored
build/xr-demo-task35-restart-repair4-before.exe) preserved. Before-based delta and all
new implementation evidence are in implementation/restart_repair4_20261014. Bootstrap
remains rawSHA f643863558af072e90fd011c18c3a7af3acfddd1b8f64f0c1b90c756d042a98a;
publisher, GUI controls/timers, lease, network/selectors, TLS/auth/media/protocol/
science/Task7 and previous evidence stayed unchanged. No native/private profile/
retained run/archive/installed artifact/network/Git mutation by Implementation.

Only failed Windows CreateFileW opens2/32 may reacquire within one25ms perf_counter
QPC budget, at most8 attempts and waits up to2ms. Every extra attempt/wait checks
remaining time; a late successful handle is closed/rejected. First-attempt success
keeps original semantics. No retries of code5/other opens, conversion/inherit/fdopen,
read, UTF8/JSON/duplicate/size or validation failures. No old healthy snapshot cache.
Fresh bounded complete status still passes exact identity/schema/types/state and
wall age0..5s. Existing expiry/Stop/health/cleanup policies remain unchanged.

Exact rejected operation retains only fixed stage/rejection/age-category and bounded
native code/attempt/exhaustion/QPC elapsed/finite-age scalars. Existing stopping event
includes these facts before cleanup; optional generation-correlated GUI receipt adds
only this finite allowlist. First terminal reason survives later Stop/cleanup.
No new logger/file/UI or raw path/JSON/exception/credentials. read_status still returns
the original value/None contract. Startup uses the same exact-read metadata if relevant.

All10 named tests added and all prior regressions retained. Injected native sequences
cover2/32-only recovery, access/other-code fail-fast, max8, high-resolution deadline,
oversleep/no additional call, late-success closure, post-open error32 no retry,
conversion/fd ownership, stale-during-acquisition and unchanged strict validation,
ordinary Stop intent and finite exact-rejection receipt before cleanup. Actual
unchanged bootstrap publisher+candidate reader concurrency passed disposable private
TEMP qualification3.001s:517 writes/6696 reads/323 reacquisitions, max2 attempts and
4.568ms observed acquisition, no invalid or writer errors, QPC verified. These are
controlled file tests, not native runtime acceptance or hard real-time guarantees.

Initial launcher96 tests4.619s PASS; final focused138 tests10.541s and full655
tests61.649s PASS, all exit0. Actual concurrent qualification also passed in focused
and full runs. Project43 modules/8 scenarios/5 conditions, approved USD interfaces
(USDA fallback), normal extension and pinned EXE build exit0. External private
TEMP/TMP verified. No failed check, design deviation or blocker; source frozen.

Final dist/xr-demo/LLM-PDA-XR-Demo.exe is12,965,176bytes, SHA256
32406038a75a310a73383c3549871e63d38c7e3dfb28c55a63cee9d1d45cf7e4.
Four source/build/module/check receipts retained; PYZ212/all20 required modules,
no forbidden external/private assets. Root owns independently anchored116 gate,
exact admission/install and live three SAME-window connected holds60/240/120s,
normal final close and owned cleanup. Implementation did not edit/generate/run
the external anchor. Prior native exact2vs32 remains unrecorded/UNKNOWN; controlled
causal open-failure path is proven. Owner physical-Quest incident and Task7 Confirm/
look-focus remain UNKNOWN/unfixed. No QA self-approval/commit/push/merge/tag or
manual acceptance by Implementation; actual cycle4 FAIL returns to human review.

## 10. QA record



### Historical campus-network investigation (preserved)



**QA Agent status:** NOT_DISPATCHED  

**QA cycle:** 0  

**Overall verdict:** PENDING



Read-only network probes are investigation, not independent QA. No native application was

launched/stopped in this cycle. Physical Quest trusted page success is NOT_EXECUTED.

No new automated suite/rebuild is warranted absent production changes. Historical Task34

checks are preserved and are not substituted for this task's new remote-ingress acceptance.



### Current hotspot r2 independent QA (Orchestrator recorded receipt)



Independent QA cycle1 issued **FAIL** in qa_hotspot_r2/final_verdict.json for the

exact9b8cf26b candidate. All offline checks and hotspot/TLS/page readiness passed;

full public-route acceptance failed at an unlocated bare assertion, and ordinary

shutdown separately timed out in drain. Second launch NOT_EXECUTED. The observed

save prompt/manual recovery triggered the user's stop-if-help instruction.

See section20 and orchestrator/hotspot/RESUME_HANDOFF.md for exact retained ownership.

Root stopped the QA agent after its final machine verdict and ownership messages

were saved; no further runtime action or repair is authorized during this stop.

Implementation repair count0/3; pre-native TEST_ERROR remains uncounted.



### Hotspot repair1 independent QA cycle2 — COMPLETE, FAIL



Primary classification recommendation UNKNOWN. New immutable evidence is under docs/qa/evidence/TASK-0035/qa_hotspot_repair1; final_verdict.json and report.md are the formal handoff. Root owns current status/routing and repair counter1/3.



Independent83 anchored gate/focused103, all four newly executed normal checks/full620, exact installed48b231a085a3db59a855f0f7ee4921e10465de9e890a534588be79bb682a1136/package/source receipts and pre-native raw14731 preservation PASS. Explicit section22 bootstrap delta checked against retained before hash. Instrumented public helper qualified happy/empty-catalog and eight negative cases offline, with finite phases/labels/basename-function-line failures and no credential/session/client/body/header serialization. Actual public helper not reached during native failure.



Actual legacy lease was left untouched for EXE recovery. Final in-memory comparisons prove old run85709d7d0a95b6f856b248afdabe2fa2 byte-identical, exact archived old lease retained, prior archives unchanged. New Kit19792/run e97ff3da874ccdef55b534fe87629ef2 opens approved highway on dynamically observed normal-token hotspot192.168.137.1/24 with Ethernet Up. It fails before native/HTTPS/participant readiness with sticky render_target_failed. QA finite traceback native_one.py/module/line61 is the no-GUI-error guard while waiting for native render readiness. Specific borrowed targeted-frame exception/target identity condition unknown; raw XR failed-frame10/11 messages do not prove a GPU/API cause. Prior r2 bare assertion/drain causes remain UNKNOWN.



Automatic startup-failure cleanup succeeds2.807s: sampled original_resources_drained then stage_closed_quit, ownership free/native inactive/worker0/journal writer inactive/pending0; new owned Kit/launcher/run/lease/listeners absent, old run/archive preserved, sentinel alive. Scene/CA/key/templates unchanged; secret scan zero. This is failure-path cleanup, not normal-connected cleanup acceptance. Direct new-v2 live identity checkpoint, fresh native trusted HTTPS/assets/public enrollment/v4 connection/GUI connected, normal connected close and second fresh launch NOT_EXECUTED after first failing tier. No deliberate stop during load, Save prompt action, forcedkill/preclear/product repair/Git/network/profile/trust/core-timeout/trial/Task7 action. Physical Quest/EnterXR/stereo not required or claimed. Root directed final documentation without additional checks; global14731 was checked pre-native, native scene/private input final preservation captured. No third launch/manual browser request. Conditional commit/push remains blocked by FAIL.



### Hotspot repair2 independent QA cycle 3 — PASS



Independent Omniverse QA completed the required host-side scope in sections 24–26 with **PASS**; implementation repair counter remains 2/3. Exact installed/dist EXE SHA-256: `992b2df5006919ea20db446e37595a1487ba2bfcf1286ffa0e343a60125fb447`.



Independent frozen admission passed 91 obligations and 113 focused tests using the externally supplied expected anchor digest. All four normal checks passed, including 630 full tests. Both fresh packaged launches selected the currently observed hotspot `192.168.137.1/24` with Ethernet active, verified trusted IP-SAN HTTPS/WSS and six original assets, completed the original public enrollment/bootstrap/authenticated v4 hello/status/catalog route, and showed connected EMPTY/paused. Each original render task started and completed once. Readiness took 34.455/33.633 seconds; ordinary launcher-close cleanup took 1.621/1.835 seconds, with no Save-prompt interaction or forced termination. Owned processes/listeners/current leases and generated run resources are absent; unrelated sentinels and old run/archive bytes were preserved.



Final independent preservation passed 14,810 protected files, required unchanged sources, approved scene, HEAD, and main. Actual legacy recovery is PASS_REUSED from repair1 with unchanged runtime fingerprints; no old lease was recreated. Prior UNKNOWN causes and Task7 unresolved Confirm/look-focus findings remain unchanged. Physical second-device/browser/Quest/EnterXR/stereo acceptance is unverified. QA performed no third launch, trial commands, production repairs, network changes, or Git actions. Root owns task-state disposition and researcher manual acceptance.



Evidence: `docs/qa/evidence/TASK-0035/qa_hotspot_repair2/final_verdict.json`, `report.md`, `preservation_final.json`, and both generation receipts/raw logs. Earlier QA records remain preserved.



### Same-window unchanged baseline diagnostic 2026-10-14 — FAIL (TEST_ERROR)



Independent admission passed 91 anchored obligations and complete 14,923-file preservation. Exact992b2df5 installed/dist/source/dependency fingerprints permit PASS_REUSED of the prior four normal commands/630-test checkpoint; original public-route helper freshly qualified happy/empty-catalog/eight negatives. Expected anchor digest was independently received, not derived from candidate data.



Observer preflight failed before native launch: unchanged bootstrap.publish cannot replace status.json while the disposable destination reader holds GENERIC_READ with sharing flags7 (PermissionError/WinError5); closing the handle restores publication. Independently reviewed Research's direct MoveFileExW/ReplaceFileW controlled evidence: share7 alone does not qualify the current Path.replace writer; ReplaceFileW completes new JSON against the held share7 handle. This proves a controlled publication boundary, not the owner's historical shutdown cause.



Root held live baseline to avoid observer-induced faults. Required same-window60/240/120-second cycles are NOT_EXECUTED; native launches/UI/private-runtime actions0. Overall diagnostic verdict FAIL, primary TEST_ERROR, new continuation actual repair counter0/3. Previous UNKNOWN/Task7 findings remain unchanged. Final14,923-file preservation/HEAD/main PASS. No source/network/trust/profile/Git changes. Route to Orchestrator for narrow demonstrated-boundary design; QA stopped.



Evidence: `docs/qa/evidence/TASK-0035/qa_restart_baseline_20261014/final_verdict.json`, `report.md`, `observer_preflight_test_error.json`, `preservation_final.json`; failed fixtures retained. Root owns task status/routing.



### Cumulative repair3 same-window independent QA — FAIL

Original cumulative repair3/3 candidate `e0d68a6172f951839a8e769700e1b553f04d7d5edccc4256fce96f6d785c9db2` independently passed106 anchored obligations,128 focused and645 full tests, all four required normal commands, actual bootstrap/GUI share7 producer qualification, public-helper negatives, and protected/source/package admission. Initial cached-before-ready observer assertion was TEST_ERROR: fresh shared allready proved healthy, ordinary Stop/Close clean; preserved initial and resume_1 evidence. No production change or repair-count increment for QA corrections.

Actual resume_1 product FAIL in generation1: ready32.996s, original public enrollment/bootstrap/authenticatedv4 hello/status/catalog connected (catalog2), native EMPTY/paused. Without any intended GUI Stop,0.769s after connected the launcher recorded stopping reason status_invalid generation1, then native error. Last neighboring external status was valid age0.034s/allready/connected/failedfalse; exact lower-level parent read rejection remains UNKNOWN. First stop marker/childexit0/rawlogs/finite ordered timestamps retained. Required60s hold failed; same-window cycles2/3 NOT_EXECUTED, stop-first-product-failure honored. No fourth repair/native retry.

Automatic failure cleanup1.728s removed owned Kit/run/lease/listeners; exact remaining launcher closed normally via Computer Use. Final owned resources absent, no Save/forced kill/manualhelp. Used proof/grant/cookie scan over current QA tree/copied raw logs zero matches. Final14,982 protected files/current five sources/installed+distEXE/scene/HEAD/main PASS. Private profiles/CA/key/templates direct raw-byte comparisons PASS. Legacy run/archive identity/predating metadata valid; exact old-private before/after bytecheck NOT_VERIFIED due separate preserved bytes-versus-digest QA comparison error, no evidence of mutation.

Formal verdict FAIL, primaryUNKNOWN, actual product status_invalid trigger established. Root owns HUMAN_REVIEW_REQUIRED after original3/3 exhaustion. No physical Quest/browser/stereo claim, trial/Task7 retest, production/network/trust/profile/Git changes. Evidence: `docs/qa/evidence/TASK-0035/qa_restart_repair3_20261014/final_verdict.json`, `report.md`, `ordered_failure_facts.json`, `cleanup_final.json`, `preservation_final.json`, initial/resume_1 rawlogs and receipts. Prior UNKNOWN findings preserved; QA stopped.

### Explicit additional cumulative cycle4 independent QA — PASS

Candidate `32406038a75a310a73383c3549871e63d38c7e3dfb28c55a63cee9d1d45cf7e4` independently passed116 anchored obligations/focused138, full655 and all four required normal commands, exact source/before/package admission, and15,118-file protected preservation. Actual concurrent unchanged publisher/candidate reader qualification:19,807 reads/799 writes/465 reacquired reads, max2 attempts/4.322ms, invalid0/writer-errors0. Actual bootstrap/GUI producers, finite rejection allowlist/redaction, post-ready sampling, hash-to-hash private comparison and original public-flow positive/negative contracts qualified before native. Initial two offline QA expectation errors are preserved/uncounted; no product repair by QA.

Actual installed untimed normal-token GUI completed THREE SAME-window Start/public-connect/hold/Stop cycles. Ready33.639/32.223/31.926s; connected holds60.110/240.016/120.219s; ordinary Stop cleanup1.693/1.677/1.577s, exact operator_stop reasons/generations1/2/3. Current hotspot192.168.137.1/24 observed with Ethernet active; correct GUI URL/specific bindings/fresh IP-SAN trusted HTTPS/WSS/six assets200 each run. Original enrollment/cookie/bootstrap/v4hello/status/catalog accepted, fresh proof/grant/session each cycle, WSS kept open with11/46/23 periodic status responses, connected EMPTY/paused/allready/failedfalse. No unexpected shutdown or trial command. GUI window263788 stayed open between runs; final Close normal.

After each Stop exact owned native/run/lease/listeners gone; same GUI/sentinel survived. Final launcher also gone. In-memory correctly compared expected/current hashes prove preexisting private run/archive bytes+inventory unchanged; direct profiles/CA/key/templates bytes unchanged. No private/key expected hashes exported. Actual proof/grant/cookie scan of new evidence/copied raw Kit logs0 matches. Final15,118/current-source/before/bootstrap/EXE/scene/HEAD/main confidence PASS. No Save/forced kill/manualhelp, production/network/trust/profile/Git changes or extra launch.

Scope remains host control/protocol only: physical Quest/browser/EnterXR/stereo not tested/claimed. Prior native exact2vs32 remains unrecorded/UNKNOWN despite demonstrated controlled causal path; earlier FAIL/TEST_ERROR and Task7 Confirm/look-focus UNKNOWN records remain intact. One expressly additional cumulativecycle4 only. Root owns task-state/conditional commit/push/manual acceptance; QA stopped.

Evidence: `docs/qa/evidence/TASK-0035/qa_restart_repair4_20261014/final_verdict.json`, `report.md`, `preservation_final.json`, `concurrency_qualification.json`, same-window GUI/actions/status/bootstrap samples and complete raw native logs.

## 11. Orchestrator routing decision





**Route:** BLOCKED; explicit researcher pause for campus IT.  

**QA-triggered repair/retry cycles used:** 0 / 3  

**Retry circuit breaker:** OPEN



No implementation repairs or QA runs consumed. QA/test harness errors must not count as

repair cycles. Preserve the original Task33/34 counts. Do not start another authorized cycle

or resume work during this pause without researcher direction.



## 12. Researcher handoff



**Ready for researcher:** NO



Existing EXE unchanged. IT should check peer access between PC10.251.41.98 and

Quest10.251.48.69, including Quest-to-PC TCP19444 (HTTPS page) and TCP19443 (control).

Addresses may change; use newly detected addresses when work resumes. No certificate

weakening or firewall disabling is requested. Exact AP/VLAN/routing policy remains unknown.



## 13. Researcher decision



`PENDING`



Explicit latest direction: **Pause for campus IT**. Commit/push hold remains effective.



## 14. Current continuation - Windows Mobile Hotspot, 2026-10-14



This section supersedes the historical campus-IT pause and previous scope exclusions

above. Continue the same Task8 branch and manifest. Researcher requests removing

the abandoned transport plan and selecting an already-active Windows Mobile Hotspot

downstream interface, with Ethernet supplying internet. The EXE must select the

hotspot IPv4/subnet and generate coherent HTTPS/WSS authorities, origins and IP SAN.

Never hardcode the prior address or a presumed hotspot subnet; never fall back to

Ethernet, ordinary upstream Wi-Fi, VPN, loopback or unrelated virtual adapters.

Do not enable, configure, disable or modify the Windows hotspot automatically.

No suitable active hotspot must produce a clear setup error before native startup.



Preserve non-hotspot Task8 functionality and all earlier XR records. Existing

explicit LAN/static profile behavior remains available; the installed demo profile

will explicitly select hotspot mode. No USD/physics/scientific/CloudXR architecture

changes, protocol duplication, TLS/auth bypass or Task7 Confirm issue changes.



**Researcher confirmation:** Hotspot is active now. Windows inspection and proof of

its downstream identity are required; description/name/address-pattern guesses alone

are insufficient. Windows may expose the actual hotspot through a Wi-Fi Direct

virtual interface; admitting that positively identified endpoint is different from

selecting unrelated virtual adapters.



**Acceptance criteria:**



- [ ] Detect active hotspot and its current usable IPv4/prefix.

- [ ] Ignore simultaneous Ethernet and unrelated interfaces; absence/ambiguity fails clearly.

- [ ] Existing HTTPS/WSS bind, displayed participant URL, origin and trusted IP SAN use hotspot IP.

- [ ] Changed hotspot IP is handled on fresh startup without configuration edits.

- [ ] Normal EXE launch, normal stop/close and subsequent fresh launch succeed.

- [ ] Existing authenticated enrollment/control and native media readiness remain functional;

      no trial START or unrelated Task7 runtime revalidation.

- [ ] All applicable normal checks, focused tests, raw preservation, Pre-QA and independent QA pass.

- [ ] Rebuild EXE, commit/push only after full required PASS, then stop for manual acceptance; no merge/tag.



Restart validation is now explicitly authorized by this request, superseding the

older exclusion. Extreme stop-during-scene-loading remains excluded. Changed-IP

fixtures may validate derivation without changing host networking. Physical headset

streaming/trust is not inferred from local checks; report actual validation scope.



**Classification:** CLASS_B. Research design pending, implementation not yet dispatched.

**Expected scope:** Task8 network discovery/runtime/build/documentation and focused tests;

exact allowlist/anchor to be frozen before Implementation. Bootstrap/protocol/server/media

and prior Task33/34 evidence remain protected. Repair cycles0/3; QA/test errors uncounted.



**Cleanup completed:** 19 abandoned planning/approval/snapshot files removed as expressly

requested; original implementation/tests/docs were unchanged and had no transport dependency.

The pre-plan manifest was restored before adding this scope. Removal inventory is under

`docs/qa/evidence/TASK-0035/orchestrator/hotspot/removed_plan_inventory.json`.



Fresh independent baseline protects14,639 prior files:

`C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task35-hotspot-preservation-baseline.json`.

Raw SHA256 `d772bef9f23dfe684f0e341be6ea65cd1f5d1c90e94171067b982ef27844873f`.

Production source and installed EXE matched the previous candidate before cleanup;

prior source snapshots and non-hotspot manifest retained under orchestrator/hotspot.



## 15. Current stop - Windows detection permission, 2026-10-14



Researcher explicitly instructed: if completion needs manual intervention/help,

stop and report what is needed. Orchestrator stopped Research and further work.

No hotspot Implementation or QA was dispatched; no hotspot design/anchor approved.



Read-only Windows PowerShell5 WinRT probe reports tethering On. Host observation

shows the likely Wi-Fi Direct downstream192.168.137.1/24 and Ethernet10.31.60.196/24.

These are observations, not source constants. The documented ICS private-connection

getter returned E_ACCESSDENIED0x80070005 with the current normal Windows token.

Sandbox escalation did not supply a Windows UAC administrator token. Adapter-name,

usual-subnet or two-argument tethering-manager guesses were not accepted as proof

of the actual downstream interface. No authoritative alternative was qualified.



**Next required human action:** authorize/approve a narrowly scoped read-only Windows

administrator probe to establish whether the ICS private-interface getter can be

used on this host. This is not yet a verified fix, and no UAC probe was launched.

If elevated access is required for every launch, the deployment/design decision

must be made explicitly; do not elevate the simulator or add a privileged helper

without approval. The hotspot itself is already enabled; no additional hotspot

configuration or firewall/certificate change is requested at this point.



Research evidence: `docs/qa/evidence/TASK-0035/research/hotspot_design_r1.md`.

Cleanup succeeded; no USB/ADB requirement remains in production or the active

manifest scope. Original Task8 production source, installed EXE and prior XR

evidence remain unchanged. No rebuild, runtime QA, commit or push occurred.

Repair count remains0/3. This is an environment/design qualification blocker,

not a production defect or QA FAIL. Resume only on researcher direction.



## 16. Authorized read-only administrator diagnostic result



Researcher authorized executing the Windows UAC prompt. The fixed read-only probe

ran as administrator at2026-10-14T10:47:09-07:00, owned process20084, and saved

`orchestrator/hotspot/admin_probe_result_01.json`. Script SHA256:

`cfc27893c0c191760ca2202357829c0d33ebd74ba59db18396c3fa94884c062c`.

It read sharing, tethering and adapter/IP metadata only; no network/service/firewall,

trust/certificate, launcher or simulator settings were changed.



WinRT reports tethering On and Ethernet upstream GUID

e9ebadcf-e0b3-4969-881d-df3e5db72b5a. The active wireless virtual interface GUID

1a2eab90-eb7a-441f-bd52-89c780cec042 has preferred192.168.137.1/24; Ethernet has

preferred10.31.60.196/24. Addresses remain observations, not configuration constants.



Administrator access made ICS EnumEveryConnection nonnull, but all five returned

connections report SharingEnabled=false, including both of those interfaces.

The separate private-enumeration attempt returned HRESULT0x8007000E. That error

does not establish a host memory shortage or a production bug; COM invocation/API

compatibility remains unqualified. No enabled ICS private connection was established.

Therefore elevation alone does not resolve the approved selector's qualification

blocker. Do not require the whole launcher/Kit to run as administrator or ask the

researcher to alter sharing settings on this evidence.



Task remains BLOCKED with no approved implementation, rebuild, runtime QA, commit

or push. Next technical work, if resumed, must revisit the legacy ICS assumption

and qualify a suitable modern hotspot identification method; another UAC prompt

is not presumed necessary or authorized by this single diagnostic consent.



## 17. Alternative automatic detection - researcher resume



Researcher explicitly requested another automatic method and continuation of Task8,

without hardcoding an address or selecting Ethernet. Stop if additional manual help

is required. No additional UAC/admin helper or Windows sharing configuration is

authorized by this resume. The cited192.168.137.1/27 is not a configuration directive:

actual host evidence reports /24; startup must use the current reported IP/prefix.



Revisit the disproven legacy ICS design assumption. Research may qualify joint

read-only modern tethering state and current unique Wi-Fi Direct interface identity

with native address validation. Missing/off/transitional/ambiguous state must fail

clearly, without Ethernet or name/subnet guesses. A supported bounded combination

of independent Windows facts is acceptable; the previous ICS private-GUID method

is not a researcher-imposed requirement. Record limitations and actual evidence.



All section14 acceptance and protected domains remain. HTTPS/WSS/certificate/origin

use the detected hotspot endpoint; unchanged CloudXR media behavior is not replaced

by a subnet hardcode. Research r2 pending; no implementation or QA yet.0/3 repairs.



## 18. Approved alternative hotspot design and exact handoff



**Decision:** APPROVED XR8-HOTSPOT-R2; research/hotspot_design_r2.md.

Current hotspot design supersedes r1's mandatory ICS identity requirement. Use

standard-token fixed hidden Windows PowerShell5 to collect fresh WinRT tethering On,

upstream GUID, current kernel Wi-Fi Direct component/PnP/provider/wireless metadata,

and native plus WinRT address/prefix. Admit exactly one matching Up wireless virtual

candidate with one Preferred usable private IPv4, coherent GUID/index/address/prefix,

not the upstream. Reject zero/multiple candidates, disagreements and invalid/off state.

This joint inference is documented and bounded; no universal private-GUID claim.

No hardcoded host IP/prefix, adapter GUID/index/name selection, metric ranking, ICS,

UAC, network mutator, Ethernet/physical-Wi-Fi fallback or public/private network changes.

Use bounded JSON/timeout, absolute Windows PowerShell5 and existing frozen child

DLL/environment sanitization. Recheck identity/current IP/prefix before native spawn.



Add explicit existing v2 network_mode windows_mobile_hotspot; preserve v1 and v2

dynamic_lan_ipv4 semantics. Reuse unchanged lan.issue_leaf/rewrite_endpoints and

private CA workflow for selected IP SAN/origin/URL. Existing HTTPS/WSS and CloudXR

architecture/bootstrap remain unchanged; no automatic START or live rebind.

Normal launcher stop and subsequent fresh launch are required; no stop during load.



Exact implementation/test/doc allowlist:

- tools/xr_demo_hotspot.py

- tools/xr_demo_runtime.py

- tools/xr_demo_launcher.py

- tools/build_xr_demo_exe.py

- tests/test_xr_demo_hotspot.py

- tests/test_xr_demo_launcher.py

- tests/test_xr_demo_packaging.py

- docs/XR_DEMO_EXE.md



Unchanged LAN helper, bootstrap, Task7 source/server/gateway/media/scientific files,

Task33/34 records and raw14,639-file baseline are protected. Administrative scope:

current Task35 manifest/evidence and ignored build/dist. At eventual commit, root

may add narrow nested .gitattributes entries only for Task8 source/evidence to preserve

recorded raw bytes; root .gitattributes and unrelated staged/dirty work stay unchanged.



Implementation runs focused suites, current normal-token detection, real selected-IP

TLS/config admission, all four normal required checks, rebuild with pinned environment

and audited helper collection. Preserve old dist EXE/build receipt in ignored build

before rebuild. No installed EXE/private profile mutation or native app launch by

Implementation. Return READY_FOR_PRE_QA with source/EXE hashes and logs. Root admits

private mode migration/candidate install and runs independently anchored gate.



Independent QA must verify normal-token actual hotspot with Ethernet connected,

native scene/gateway/media readiness, trusted HTTPS/WSS/current URL, original public

enrollment/bootstrap/authenticated control session without trial commands, normal

cleanup and a second fresh packaged launch, plus changed-IP/prefix fixtures. These

are the current requested hotspot/package checks. Physical Quest page/EnterXR/stereo

is not a newly added requirement in the superseding hotspot scope; preserve its

unverified status and do not claim it from local checks or require manual headset

help to complete this host-side scope. CloudXR preservation plus native readiness

does not establish actual media connectivity on Quest. No Task7 revalidation.



Only PRE_QA_READY permits QA; only full current-scope QA PASS permits conditional

commit/push. Stop for manual acceptance afterward; no merge/tag. If manual help is

needed, stop and report. Max3 automatic implementation repairs; QA/test errors uncounted.



**Hotspot Implementation:** PENDING.

**Hotspot QA:** PENDING; repair counter0/3.



## 19. Orchestrator candidate admission and independent QA handoff



Implementation r2 complete; implementation/hotspot_r2/handoff.md and source/build

receipts freeze the exact eight-file candidate. Full606 and focused89 tests pass;

project/USD/extension/EXE checks pass. Source remained frozen after those checks.

Root independently ran all71 frozen obligations: PRE_QA_READY, no failed required

IDs, orchestrator/hotspot/pre_qa_r2_initial.json. Independently supplied canonical

anchor digest fc077647bd4fa3dbc7cfbf79756350541e07679a761e0427e6ec1eba1406158a.

All14,639 protected files plus unchanged LAN helper/tests pass preservation in

orchestrator/hotspot/preservation_r2_implementation.json; main/HEAD unchanged.



Root admitted installed D:/ov/XR Demo/LLM-PDA-XR-Demo.exe SHA256

9b8cf26b287e54d1d48432f46c0934f0587fe369f51f5a64236e8be810b7685b,

12,948,342bytes. Previous b57a2cf4 candidate remains task34-preserved.exe; both

private profile originals backed up externally. Only private profile network_mode

became windows_mobile_hotspot. No CA/trust/firewall/hotspot settings changed.

Admission receipt: orchestrator/hotspot/installed_candidate.json.



Independent QA now authorized for section18 host scope, same exact artifact and

approved authority. Preserve prior logs; fresh TASK0035 qa_hotspot_r2 evidence only.

No physical Quest claim, trial command, stop during load, Task7 issue change or

manual assistance request. A need for manual assistance is a stop/report condition.

Only QA PASS permits later exact-scope commit/push. Repair counter remains0/3.



## 20. Orchestrator disposition â€” stopped for manual recovery



Independent qa_hotspot_r2/final_verdict.json is FAIL. Offline/current hotspot

selection/native readiness/IP-SAN/trusted HTTPS/WSS/six page-asset GETs passed.

An initial public-route bare assertion is UNKNOWN because the failing assertion

line/frame was not retained; do not assert a product authentication root cause.

Separate normal launcher cleanup failed at59.933s in drain phase, retaining owned

process/run/lease. No second launch was executed. No deliberate stop during scene

loading or Task7 behavior retest was added.



One ordinary exact-owned Kit close showed Save/Don't Save/Cancel; QA clicked no

prompt button and stopped per the researcher's manual-help instruction. A later

bounded read found Kit19440 absent (exit origin UNKNOWN), launcher bootstrap8500

alive, no19443/19444/49100 listeners, and run85709d7d0a95b6f856b248afdabe2fa2/lease

retained. No forced kill or deletion occurred. If the prompt remains, researcher

should choose Don't Save; otherwise close any remaining demo-launcher window

normally. Leave run/lease untouched and do not relaunch before verified recovery.



All work/evidence is saved; orchestrator/hotspot/RESUME_HANDOFF.md is the exact

resume record. Final root preservation r2_stopped_manual confirms14,639 protected

files and LAN helper/tests unchanged; HEAD/main unchanged. No commit/push/merge/tag

or manual acceptance. No repair dispatched:0/3. The corrected pre-native evidence

lookup TEST_ERROR consumes no repair. Do not begin another automatic attempt while

manual recovery is pending. Task7 Confirm/look-focus remains UNKNOWN/unfixed.



## 21. Researcher resume â€” startup and cleanup repair1/3



Researcher reports that opening the EXE shows the launcher but does not open

Omniverse, explicitly authorizes required QA and the three-cycle repair counter,

and offers a second device on the same hotspot for a later manual browser check.

This resumes the stopped work on the same branch and supersedes the manual-stop

hold for authorized investigation/repair/QA. No new task/branch, trial START,

Task7 Confirm fix, scientific change, USB, insecure TLS or media architecture change.



Root read-only current inspection finds no running kit/demo processes or listeners

on19443/19444/49100, but the prior run85709d7d0a95b6f856b248afdabe2fa2 and exact

launcher.lease.json remain (launcher_pid28052). Existing prepare unconditionally

rejects an existing lease with busy. The previous native assertion cause and drain

failure remain UNKNOWN pending investigation, not silently reclassified.



Route research-required UNKNOWN investigation plus concrete retained-lease startup

block to Research. This is the first specialist dispatch in repair1/3 (previously

0/3); one Research->Implementation->QA chain counts once. QA-only harness errors

do not consume repairs. Preserve all previous candidates, receipts and raw evidence.

Research is read-only; production scope changes require root approval and renewed

anchored obligations before Implementation. Existing launcher-owned bootstrap may

be examined; Task7/core lifecycle/scientific/media implementations remain protected.

Root will verify exact dead ownership before any private recovery and preserve the

old private run rather than delete evidence. No force-kill or global cleanup.



Required result: packaged normal startup, dynamic hotspot endpoint/certificate,

trusted page/control readiness and authenticated public route, ordinary cleanup,

second fresh launch, safe retained-state handling, and independent QA PASS before

manual second-device browser acceptance. Report live URL only after verified ready;

do not conflate another-device page access with CloudXR/Quest stereo validation.

Commit/push only after current required QA succeeds; no merge/tag before acceptance.



IP clarification: researcher briefly requested192.168.137.2, then answered "keep1"

after root verified only192.168.137.1/24 is assigned to the PC hotspot. Continue

automatic current hotspot detection; do not hardcode either address or configure

Windows networking. The other device is a later manual browser client, not a server.



## 22. Approved repair1/3 and exact implementation handoff



APPROVED research/hotspot_repair1_design.md. Five-file production/test/doc scope:

tools/xr_demo_runtime.py; tools/xr_demo_kit_bootstrap.py;

tests/test_xr_demo_launcher.py; tests/test_xr_demo_packaging.py; docs/XR_DEMO_EXE.md.

This explicitly authorizes narrow launcher bootstrap changes previously protected

by the r2 boundary; no original participant/media/gateway/core lifecycle changes.

Hotspot/LAN selectors/tests, build tool, launcher GUI and all prior evidence stay

unchanged. Parent owns current manifest/evidence, immutable new anchor and install.



Implement OS process-owned acquisition mutex keyed by canonical private run root;

no stale lockfile or new lifecycle system. Strict dead-ownership checks permit

archival of only an exact stale lease; retain the previous private run byte-for-byte.

Live/reused/unqueryable PID, contradictory/missing child identity, access denial,

listener/conflicting pinned process or changed lease remains blocked. Atomically

record new launcher/child creation identities. No forced termination or adoption.

Do not manually clear the current old lease: the repaired EXE must exercise actual

safe recovery during independent QA. No private setup/profile mutation by Implementation.



Reuse original participant.media.render_completion() before readiness through one

bounded wrapper-owned task, preserving its exact target validation and rechecking

current scene/service/gateway/native facts. Cancel only the wrapper task on stop.

Original shutdown ordering, core timeout limits, quarantine/ownership checks and

owned-stage-only discard remain strict. Add bounded original public diagnostic facts

and distinct failure predicate codes; never raw exceptions, settings or secrets.

The prior drain/assertion root causes stay UNKNOWN until new evidence establishes them.



Implementation adds all11 named frozen cases, preserves existing focused regressions,

runs four normal required checks, rebuilds pinned EXE and returns exact hashes and

READY_FOR_PRE_QA. Preserve current9b8cf26b EXE/build/source receipts before rebuilding.

No native launch, Git or installed artifact mutation by Implementation. Root checks

83 renewed obligations and admits candidate before independent QA. QA uses a NEW

instrumented harness with finite phase/line and allowlisted response diagnostics;

old failed harness/evidence stay immutable. Test harness errors remain uncounted.



Independent QA must demonstrate actual retained legacy recovery without altering old

run, normal-token dynamic hotspot/render/HTTPS/WSS readiness, original authenticated

public route with no trial, normal cleanup without save dialog, and second fresh

launch/cleanup. Unrelated sentinel/protected evidence remain unchanged. No deliberate

load-stop or Task7 retest. Only after host QA PASS offer current URL for the researcher's

other-device browser acceptance. Three-cycle budget: repair1/3 active, no other repair

dispatched. No successful-commit claim/merge/tag without applicable gates.



## 23. Repair1 candidate admission and independent QA



Implementation repair1 complete, five sources frozen in implementation/hotspot_repair1/source-receipt.json.

Full620, focused103 and all four normal checks PASS. Root independently ran all83

frozen obligations with supplied canonical30a106352e80af4a28b01681112e38af1612e22b5cd59e400e17e3b686a9036d:

PRE_QA_READY, orchestrator/hotspot_repair1/pre_qa_initial.json. Preservation14731 PASS,

corrected_scope receipt; initial preservation harness scope error is retained and uncounted.



Installed candidate D:/ov/XR Demo/LLM-PDA-XR-Demo.exe is12,957,013bytes, SHA256

48b231a085a3db59a855f0f7ee4921e10465de9e890a534588be79bb682a1136. Prior9b8cf26b

candidate preserved as LLM-PDA-XR-Demo.task35-r2-preserved.exe. Both private profiles

and actual legacy lease/run remain untouched; no native launch by root/Implementation.



Independent QA is authorized for section22 with new qa_hotspot_repair1 evidence,

exact candidate and independently supplied anchor/baseline digests. It must instrument

public-route failures and test actual legacy recovery before normal cleanup/second

launch. Stop at first failing tier, preserve all evidence, no product repair by QA.

No manual second-device browser request before host QA PASS. Repair counter1/3;

QA/test errors uncounted. Conditional commit/push stays behind current QA PASS.



## 24. Repair2/3 routing: native rendered-frame startup qualification



Independent repair1 QA FAIL is retained in qa_hotspot_repair1/final_verdict.json:

installed48b231a0 candidate opens approved scene but sticky render_target_failed

blocks readiness. Exact coroutine exception/target condition remains UNKNOWN.

Root accepts UNKNOWN research routing; no GPU/auth/protocol diagnosis inferred.

Actual dead legacy lease archival, old run byte preservation and automatic failed

startup cleanup2.807s passed. New child/run/lease/listeners are gone; normal connected

cleanup/public flow/second launch are NOT_EXECUTED, not passes.



Dispatch Research for only the startup rendered-frame uncertainty. This increments

repair counter2/3 once; the Research->Implementation->QA chain is this one repair.

Do not rerun unrelated Task7 features or change original media/render/cleanup limits.

Investigate pinned startup viewport/target API ordering and propose a qualified bounded

readiness approach with enough finite evidence to distinguish unavailable initial

viewport from a target change/failure. No broad retry/masked failure or frame-tick

substitute. Research may inspect current pinned source/logs; no production edits or

native launch without a concrete approved diagnostic. Production design/scope and

renewed frozen gate must be approved before Implementation. Preserve current five

source bytes,48b231 EXE and all completed repair1 evidence. Lease recovery/runtime,

hotspot/LAN selector, protocol/server/media/science remain protected unless new

concrete evidence requires an explicit approved boundary.



No new user intervention is required now. Only current-scope independent QA PASS

permits a manual browser acceptance offer and conditional commit/push. No merge/tag.



## 25. Approved repair2/3: initial native viewport qualification



APPROVED research/hotspot_repair2_design.md. Exact three-file production scope:

tools/xr_demo_kit_bootstrap.py; tests/test_xr_demo_launcher.py; docs/XR_DEMO_EXE.md.

Protect all other sources, especially runtime lease recovery/hotspot/LAN/GUI/build

and original participant/media/gateway/science; preserve all completed evidence.



Wait only for genuinely absent initial viewport/context/id/handle before the one

original targeted-frame task, under existing startup deadline. Handle zero is valid.

Require coherent default context and owned stage/object/root, then retain target

and recheck at task entry. Getter/malformed/foreign/admitted-target-change/task

failure remains terminal; never retry or relatch after task admission. Readiness

still requires actual two targeted NEW_FRAME events and fresh native facts.

Finite presence/equality/phase/allowlisted exception diagnostics only; no raw

objects/IDs/handles/paths/exception text/settings/secrets. Keep sticky failure and

strict original cleanup, timeout and quarantine semantics unchanged.



Add eight named frozen original-coroutine tests plus faithful late-initialization,

handle-zero, getter failure and redaction coverage. Run normal four checks/focused

tests, preserve48b231 candidate before rebuilding, return exact receipts and frozen

sources. Implementation may not launch native, mutate profiles or install the EXE.

Root independently gates91 obligations and admits candidate for independent QA.



QA reuses eligible proven legacy recovery from repair1 (actual old lease now

archived) and verifies old run/archive preservation; do not recreate a stale lease.

Required fresh native target/readiness/IP-SAN/HTTPS/WSS/public auth/EMPTY/paused,

normal cleanup and second launch remain live obligations. No trial or Task7 retest,

stop-during-load, manual intervention, forced shutdown or architecture change.

Repair counter2/3. QA harness errors uncounted; no third repair without a new FAIL

and root routing. Commit/push conditional on full current QA PASS; no merge/tag.



## 26. Repair2 candidate admission and QA handoff



Three approved sources frozen; implementation/hotspot_repair2 records630 full and

113 focused tests plus normal checks/build PASS. Root independently passed91

obligations with expected canonical2586639e426a86cc08571150e3e34ac62169d310426e194adef3d414799e13f4,

pre_qa_initial.json, and protected14810-file preservation. Installed candidate

D:/ov/XR Demo/LLM-PDA-XR-Demo.exe is12,957,390bytes, SHA256

992b2df5006919ea20db446e37595a1487ba2bfcf1286ffa0e343a60125fb447.

Previous48b231 candidate preserved as LLM-PDA-XR-Demo.task35-repair1-preserved.exe;

all private profiles, retained runs and archived leases unchanged by admission.



Independent QA authorized for current section25, new qa_hotspot_repair2 evidence.

Actual old lease is already archived; reuse eligible repair1 recovery evidence and

preserve oldrun/archive rather than recreating a stale lease. Verify live new v2

identity, one initial target-qualified originalframe completion, trusted hotspot

HTTPS/WSS/public enrollment/authenticated connection, ordinary cleanup, second fresh

launch/cleanup. Prior UNKNOWNs remain; no inference from offline PASS to runtime.

Only current fullQA PASS permits conditional commit/push/manualbrowseracceptance.

Repair counter2/3; test errors uncounted. No merge/tag/trial/Task7 change.



## 27. Orchestrator acceptance handoff and commit authorization



Independent current-scope QA PASS is final in qa_hotspot_repair2/final_verdict.json

and report.md, exact992b2df5006919ea20db446e37595a1487ba2bfcf1286ffa0e343a60125fb447.

Root accepts this gate: full630/focused113,91 anchored obligations,14810 protected

files, two fresh normal-token hotspot launches/public authentication/normal cleanup.

Ready times34.455s/33.633s, cleanup1.621s/1.835s. No owned process/port/currentlease

remains. Old private run/archive retained. Counter2/3, no repair3 dispatched.



User's conditional commit/push authorization is now satisfied; root will stage

only audited Task8 source/manifests/evidence with raw byte preservation, commit on

existing branch and push that branch. Main, unrelated dirty files and prior XR

checkpoints remain unchanged; no merge/tag/release acceptance. Git result is

reported directly to researcher and may be independently verified from branch log.



Manual acceptance instructions are saved in

orchestrator/hotspot_repair2/MANUAL_ACCEPTANCE_HANDOFF.md. Root may open one fresh

QA-passed session for the offered other-device browser check, leaving original

credential expiry and normal Stop behavior intact; never auto-START. Current URL

must be read from that session, not assumed. If not open, double-click installedEXE.

Physical other-device/Quest/EnterXR/stereo and browser trust remain unverified.

Prior UNKNOWN failures and unresolved Task7 Confirm/look-focus are preserved.



Commit administration note: initial exact-path staging rejected ignored *.log QA

receipts and partially staged nonignored paths. No production/test/QA change. Root

preserved the initial staging script and uses force-add only for the same audited,

secret-scanned exact path inventory to retain authorized evidence. This administrative

correction consumes no repair cycle; excluded private/binary/local files stay excluded.

Raw-index verification also detected cached line-normalized Task33/34 blobs from

prior staging. Root reapplies the approved narrow -text attributes to only the

same audited paths, then verifies every indexed blob against the preserved raw

bytes. Working files and their historical hashes remain unchanged. This is commit

administration only, not another implementation/QA repair.



## 28. Researcher continuation: EXE Start/Stop restart and connectivity reliability



Researcher reports repeatable unexpected demo-stack shutdown after second run and

connection, while using the EXE's own Start/Stop controls without closing its window.

Same Task8/task manifest/branch; do not create another task or branch. Preserve all

accepted evidence, manifests, hashes, working features and Task7 UNKNOWN Confirm

limitation. Before-manifest saved under orchestrator/restart_reliability_20261014.

Source baseline e3a8cf46954c83e4850311e64327fd55605ca451; main remains ed505ed37ea917c95188d1f9576020e803150406.



First inspect existing GUI/controller/runtime, recent changes and retained logs.

Scope: Start/Stop re-entrancy and callbacks, process/child ownership, stale state,

leases/ports, health/readiness, same-window second-run initialization/cleanup races,

current hotspot selection and matching HTTPS/WSS/SAN/session state. Do not assume

cause. Only smallest concrete defects may be repaired after design approval.

No features, UI redesign, USB/ADB, DNS/hostname, transports/retry systems, original

CloudXR architecture/protocol/science changes, TLS bypass or Task7 issue fixes.



Required targeted live acceptance is THREE sequential Start/connect/Stop cycles,

including Stop and Start in the SAME EXE window so prior independent-fresh-process

QA does not substitute for the reported path. Reconnect original public authenticated

HTTPS/WSS each cycle, observe stable current ownership/native state, then verify all

owned children/listeners/run/lease released. Confirm detected hotspot, not Ethernet,

and matching current endpoint/SAN. Also fresh EXE startup and final close. No trial

START or manual Quest/browser re-test; use eligible existing evidence for unrelated

behavior. Known manual-test limitations consume no repair cycles.



Researcher explicitly authorizes up to THREE automatic actual implementation repair

attempts for this continuation. Historical2/3 repair record remains intact, not

rewritten. Current investigation0/3; record each actual defect repair dispatch and

its downstream QA; test/harness/manual-limitation corrections uncounted. Required

flow remains scoped design -> implementation/focused validation -> root frozen

Pre-QA -> independent QA. Renew compact authority only after design inspection;

existing anchor is historical until then. CLASS_B, exact file scope pending.

If successful rebuild, necessary docs only, exact-scope commit/push existing branch

and stop for manual acceptance. No merge/tag. No live launch/process intervention

is authorized for Research until a concrete diagnostic needs root approval.



## 29. Approved unchanged baseline same-window diagnostic



Research restart_reliability_20261014.md inspected source and recent logs. Real QA

timer cross-generation defect is demonstrated, but timer absent from known manual

launch; reported untimed cause remains UNKNOWN. No production change approved yet.

Researcher's exact clarification: open EXE, everything loads, connect Quest, Stop

from EXE, click Start again in same window, works some time then closes itself.



Approve independent diagnostic against unchanged installed992b2df5 candidate after

root renewed91-obligation gate. Same GUI, no QA stop timer. Three Start/public

authenticated connect/hold/Stop cycles, first60s, second240s, third120s below each

current credential deadline. Use actual EXE Start/Stop controls through qualified

Computer Use; no trial/Kit menu actions. Fresh run/credential/IP/SAN each cycle,

external read-only native status/phase/ownership watcher before cleanup, finite

redacted diagnostics only. Stop at first product failure, preserve exact trigger.

Normal finalclose and owned-cleanup/sentinel/oldarchive checks. This diagnostic is

not a claim to reproduce Quest media streaming or to fix an UNKNOWN failure.



Reuse independently verified unchanged630-suite/build/source checkpoint for

unrelated offline work; execute renewed focused gate and exact harness qualification.

Do not repeat manual Quest/browser tests unless this targeted result directly makes

one necessary; researcher authorizes exact sequence if needed. Do not widen status

freshness, expiry, protocols or core shutdown based on suspicion. New QA evidence

only qa_restart_baseline_20261014. No private setup/network/trust/source changes.

Actual implementation repair count remains0/3; this is inspection/diagnostic only.

Previous historical repair counts/verdicts retained. Root will route concrete

findings and freeze implementation obligations before any production edit.


Root baseline gate: PRE_QA_READY all91, expectedcanonical5132b7eeb1a7ce4ffd66d1283c6cd0a81a8a714fe57321f71002095fed378e8e,
receipt orchestrator/restart_reliability_20261014/pre_qa_baseline.json. Complete
preservation authority14923 files: task35-restart-reliability-20261014-complete-preservation.json,
rawSHA009a8e81dc63798f0925b76d3640e79bf913884892e085fd3650f2465e9e5183.
Current actual host read-only probe finds no demo/Kit/listeners/currentlease;
installedEXE matches992b2df5. User explicitly authorizes parallel specialists.
QA alone operates native/UI; Research traces shutdown paths and Implementation
reviews callbacks offline, both read-only with separate new evidence. No production
repair dispatched,0/3. Manual exact-sequence clarification remains sec29.


## 30. Approved restart repair1/3 — demonstrated I/O and GUI boundaries

Root approves research/restart_reliability_20261014_repair_design.md exactly.
Original publication/read collision and failed-diagnostic suppression are concrete
IMPLEMENTATION_ERROR boundaries reproduced on this host. GUI terminal-worker race,
stale queued display events and conditional cross-generation QA timer are proven
offline. None is yet established as the owner's physical-Quest delayed shutdown
cause; that remains UNKNOWN. Baseline QA's observer preflight FAIL/TEST_ERROR is
preserved, native NOT_EXECUTED, and consumes no repair cycle. Root now dispatches
actual defect repair1/3 under the researcher's new three-attempt authorization.

Exact five-file source scope: tools/xr_demo_launcher.py, tools/xr_demo_runtime.py,
tools/xr_demo_kit_bootstrap.py, tests/test_xr_demo_launcher.py, docs/XR_DEMO_EXE.md.
All before bytes and old evidence retained; no other production/Task7/CloudXR/USD/
science/protocol/hotspot-selection/security/network/profile/package-method change.

Use qualified paired Windows share7 status reader plus ReplaceFileW flags0 existing
snapshot writer. Initial publication uses no-overwrite rename; replacement failure
is terminal with no fallback/retry. Keep bootstrap standalone with the tiny native
primitive duplicated deliberately; GUI uses its existing runtime dependency.
Apply same atomic contract to optional GUI receipt. Diagnostic-first sticky failure
uses only existing fixed-code bootstrap file. Preserve exact 5s health and expiry.

Bind queue/timer callbacks to their generation/controller. Finalize Start/Choose
eligibility only when exact worker exits and lease is None; retained cleanup owner
blocks restart. Cancel timer on Stop/close/terminal and stale callback no-ops.
Preserve auto-start/no-timer behavior. Record bounded fixed cleanup reason and
generation only in existing optional receipt, without UI/default logger/new file.

Fifteen named tests frozen in the new106-obligation anchor. Implementation runs
focused tests and four normal checks, preserves prior EXE/build receipt before
rebuilding pinned executable, and returns frozen sources/results. No native launch,
private profile/install/Git mutation by Implementation. Root independently gates,
installs exact candidate, then delegates QA. QA must qualify paired observer against
actual producers and perform three SAME-window public authenticated connection/
Stop cycles (holds60/240/120s), final close, hotspot/SAN/HTTPS/WSS and owned cleanup.
No manual Quest/trial/stop-during-load or unrelated Task7 tests. Required gate FAIL
returns to Implementation without charging a cycle. No cycle2 without root routing.
Conditional commit/push only after full current QA PASS, then manual acceptance;
no merge/tag. Historical repair2/3 and all prior UNKNOWN limitations stay unchanged.

## 31. Researcher counter correction — cumulative repair3/3

Researcher explicitly corrects root's interpretation: this is the original Task8
counter, with repair2 already completed. There is no reset/new three-repair budget.
The initial QA to capture logs/data is excluded from the repair cycle. Its observer
TEST_ERROR also consumes no repair. Thus TWO actual repairs were completed before
this work, and the current five-file implementation is cumulative repair THREE/THREE.

This correction supersedes fresh0/3 and repair1/3 counting in sections28-30 and the
new investigation/design/handoff records. Those historical records/folder names
are preserved as written, not erased. Existing restart_repair1_20261014 paths refer
to this same current repair3; they do not authorize a separate counter or attempt.
Scope, design, exact106 frozen obligations and protections remain unchanged.
The new external anchor changes only authority revision/counter correlation.

Initial capture QA, QA harness errors and PRE_QA_NOT_READY are uncounted. After
current repair3 actual implementation QA FAIL, set HUMAN_REVIEW_REQUIRED and stop
automatic rework. No fourth repair/new cycle without explicit new approval. Full
QA PASS still permits exact-scope commit/push and then manual acceptance; no merge.
Counter administration: initial script stopped on Windows default text decoding
before editing this manifest. Its created anchor/before-copy are verified and
retained; explicit UTF8 resume completes the same correction without a repair count.

## 32. Cumulative repair3 candidate admission

Implementation frozen five-file candidate has645 full/128 focused tests PASS,
project/USD validation, extension build and pinned EXE build PASS. Root independently
ran corrected106-obligation gate with canonical d08945aeccfb479260c35bdb2ba754ad33b9f528bdeab350a914c74baaa715ea:
PRE_QA_READY; all14982 protected files unchanged. See root pre_qa_repair3_initial.json.
Installed/dist candidate SHA256 e0d68a6172f951839a8e769700e1b553f04d7d5edccc4256fce96f6d785c9db2,
12,961,212bytes. Prior992b EXE preserved as LLM-PDA-XR-Demo.task35-before-restart-repair3.exe.
Installed receipt confirms private profiles and all retained runs/archives unchanged.

Independent QA authorized for exact sections30-31 design in new qa_restart_repair3_20261014
evidence. Qualify actual candidate snapshot producers/observer first, then independent
required offline checks and three SAME-window Start/public control connect/hold/Stop
cycles60/240/120s, final close, current hotspot/IP-SAN/HTTPS/WSS, no trial, exact owned
cleanup and preservation. Record fixed stop reason and correlate generation. QA is
sole native operator. No manual Quest/trial or unrelated Task7 retest. Cause of the
reported physical-Quest delayed shutdown remains UNKNOWN until direct evidence.
Counter is original cumulative3/3. Initial capture QA and harness errors excluded.
Actual implementation FAIL now requires HUMAN_REVIEW_REQUIRED; no automatic fourth
repair. PASS permits exact-scope commit/push then manual acceptance, no merge/tag.

## 33. QA observation correction, uncounted

Independent repair3 offline645/106 gates and paired-writer qualification passed.
First native attempt reached GUIwaiting, but the harness immediately asserted a
cached sample0.163s BEFORE GUIwaiting with media_ready false. QA fresh shared read
at1792032572.207 confirmed age0.151s, allfour ready, EMPTY/paused, failedfalse and
exact live child20724 identity; screenshot showed normal waiting/625s remaining.
Root classifies this TEST_ERROR, not product failure. Preserve failed script,
result, logs and observations before ordinary GUI Stop/close. Correct only harness
to require a current post-ready observation, qualify that timing case, and resume
three same-window cycles in new evidence subfolder. Frozen source/EXE unchanged;
reuse valid full645/offline gates after fingerprint verification. No extra actual
repair consumed; original cumulative current repair remains3/3. Initial log/data
capture QA remains excluded. No source edits, threshold changes or fourth repair.

## 34. Cumulative repair3 product FAIL — circuit breaker

Corrected independent QA resume_1 reproduced unsolicited shutdown in cycle1.
GUIready1792032756.202, public authenticated connected1792032759.034, stopping
1792032759.803 with fixed reason status_invalid generation1, stopped1792032761.531,
then errornative1792032761.540. There was NO GUI Stop action. A preceding observer
sample was valid age0.034s, allready/EMPTY/paused/connected/failedfalse; therefore
the exact lower-level reason the controller's distinct read returned invalid is
UNKNOWN. Do not infer stale health, expiry, user action, Task7 or media failure.

Root classifies this actual implementation/product FAIL, not the prior sampling
TEST_ERROR. Original cumulative repair3/3 is exhausted. HUMAN_REVIEW_REQUIRED:
stop automatic Research/Implementation/QA rework; no fourth repair, new cycle or
native relaunch without explicit researcher approval. QA may finish normal closing
the retained launcher and preserve/finalize this failure evidence. No production
changes, commit/push, merge/tag or ready-for-manual-acceptance claim for this build.

Candidate remains e0d68a6172f951839a8e769700e1b553f04d7d5edccc4256fce96f6d785c9db2;
earlier992b installed executable and all prior evidence remain preserved. Required
second/third same-window cycles were NOT_EXECUTED after the first failure. Offline
645/full,128/focused and106 gate PASS do not override runtime FAIL. A separate QA
old-private-bytes comparison bug (digest compared to raw bytes) is retained as
TEST_ERROR. Its expected map was memory-only; exact resumed old-private before/after
byte equality is NOT_VERIFIED, not evidence of mutation. Metadata and archive
identity provide narrower evidence only. Final QA report/cleanup and preservation
receipts are authoritative once complete. Task7 Confirm remains UNKNOWN/unfixed.

## 35. Explicit additional cycle4 — causal unexpected-shutdown investigation

Researcher: "i authorize one more additinal cycle . focus on the unexpted shutdown
and reseach what caused it. than fix that". This explicitly releases section34's
stop for ONE additional cycle, cumulative repair4. It does not reset a three-repair
budget. Initial log/data capture QA and harness errors remain excluded. Preserve
repair3 FAIL, all sources/EXE hashes, snapshots and prior XR/Task7 evidence.

Investigate the exact runtime.read_status rejection behind observed status_invalid
before changing production. Near-time external status was valid; investigate open/
read/parse/identity/schema/time and Windows publication interaction from code and
source-faithful disposable bounded probes. Do not assume expiry, stale status, user
Stop, Task7 or CloudXR cause. Research is read-only production and may not launch
native or change private/network state. Only if existing evidence cannot identify
the cause may root approve a minimal existing-receipt causal diagnostic and anchored
capture; no UI/newlogger/policy workaround. Freeze exact remedy scope/obligations
before Implementation, then focused validation, rootPreQA and independentQA.

Only unexpected shutdown and directly necessary reliability changes are in scope;
no feature, alternate transport, USB, DNS, science/USD/physics/Task7 change, TLS
bypass, blind retry or health/expiry relaxation. Same existing branch/task. No new
actual repair beyond this cycle4 without explicit approval. Conditional exact-scope
commit/push requires currentQA PASS, then stop manualacceptance; no merge/tag.
Older repair3 anchor remains historical, not authorization for new implementation.
Current source/EXE before-copy and authorization recorded under
orchestrator/restart_repair4_20261014. QA completes repair3 final evidence only.

## 36. Approved cycle4 remedy — measured status-open collision

Root approves research/restart_repair4_20261014/design.md including its high-resolution
clock addendum. Source-faithful controlled probes reproduce CreateFileW read-open
errors2/32 during successful ReplaceFileW publications, reaching the same
read_status->None->status_invalid shutdown path. Native exact2vs32 was not recorded;
that incident-level distinction remains UNKNOWN. Schema/time/identity were not
reached in the controlled failures. No unrelated media/health inference is made.

Only tools/xr_demo_runtime.py, tools/xr_demo_launcher.py (finite diagnostic allowlist),
tests/test_xr_demo_launcher.py and docs/XR_DEMO_EXE.md may change. Bootstrap/publisher,
GUI controls/timers, lease, hotspot/LAN, TLS/auth/expiry, protocol/media/science/Task7
remain protected. Scope does not authorize another transport or lifecycle system.

Only CreateFileW errors2/32 may reacquire within25ms total QPC/perf_counter deadline,
max8 attempts, waits up to2ms. Check every additional attempt/wait and reject/close
late successful acquisition. No retry of other errors or post-open/read/parse/
validation; no cached healthy fallback. Fresh complete bounded status must still
pass unchanged exact identity/schema/types and0..5s wall-age policy. Persistent
missing/sharing conflict exhausts and fails closed. Worker latency stays bounded
by this acquisition allowance plus OS scheduling; ordinary Stop semantics stay.

Existing optional stopping receipt gets only finite exact-read rejection facts,
before cleanup, with original first reason/generation retained. No default logger,
UI or new output file. Ten named obligations added to prior106, total116. Prototype
QPC qualification1294writes/12649reads/872collisions had0invalid and max3.6041ms.
This supports remedy selection but does not substitute for independent nativeQA.

Implementation preserves old candidate/build, runs focused/full four required
checks, frozen gate and unchanged pinned build, then freezes exact sources/EXE.
No native/install/private/network/Git action by Implementation. Root gates/installs
then delegates QA. QA qualifies actual concurrent acquisition and exact rejection
receipt/observer, performs same-window three connected holds60/240/120s with actual
Start/Stop controls, validates current hotspot/SAN/HTTPS/WSS and normal cleanup,
preserves prior files with correctly compared in-memory hashes, no trial/Quest
manual retest. Initial capture/harness errors remain uncounted. This is the ONE
additional cumulative cycle4; actual implementation FAIL stops again for human
review, no cycle5 inferred. Commit/push only after currentQA PASS; no merge/tag.

## 37. Cycle4 frozen candidate admission

Implementation full655/focused138/launcher96 and normalfour/pinnedbuild allPASS.
Actual original-publisher/candidate-reader qualification passed6696reads/517writes,
323reacquisitions, max2attempts/max4.568ms, no falseinvalid/writererror. Four source
files frozen; bootstrap f643863558af072e90fd011c18c3a7af3acfddd1b8f64f0c1b90c756d042a98a
unchanged from repair3. Root independently PRE_QA_READY all116 using canonical
78f55ab7ced4c10348c498d9b9f33cbbe258b9f34e025162df9ee84310f5aed6,15118protected intact.

Installed/dist SHA25632406038a75a310a73383c3549871e63d38c7e3dfb28c55a63cee9d1d45cf7e4,
12,965,176bytes. Prior e0d68 executable saved as
LLM-PDA-XR-Demo.task35-before-restart-repair4.exe. Installation preserved private
profiles and retainedrun/archive bytes (in-memory hash equality, no keyhash export).

IndependentQA authorized under sections35-36 in qa_restart_repair4_20261014 only.
Renew offline/admission/actual concurrent-open and finite-observer qualification;
correct prior harness sampling and digestcomparison defects before native. Then
three actual same-window Start/connect/hold60/240/120/Stop cycles and finalClose,
currenthotspot/IP-SAN/HTTPS/WSS, pausedEMPTY/notrial, fresh ownership and complete
normal cleanup. Keep WSS authenticated during holds; no trial commands or physical
Quest retest. Capture exact per-read failure facts beforecleanup if any failure.
Stop first productfailure; this is ONE explicitlyadditionalcycle4 and no cycle5
is authorized. Prior failures/UNKNOWNs retained; no merge/tag. Commit/push conditional
on current fullQA PASS, then stop manualacceptance.


## 38. Root acceptance of additional cycle4 QA and manual handoff

Independent QA PASS accepted for the exact installed 32406038a75a310a73383c3549871e63d38c7e3dfb28c55a63cee9d1d45cf7e4
candidate. See qa_restart_repair4_20261014/report.md and final_verdict.json.
All three actual same-window Start/connect/Stop sessions passed connected holds
60.110/240.016/120.219 seconds, with cleanup1.693/1.677/1.577 seconds. Every stop
was operator_stop for its own generation. Normal final Close passed; no owned
processes/listeners/run/lease remain. Current detected hotspot192.168.137.1/24,
trusted IP-SAN HTTPS/WSS and fresh authentication passed on every session.

Full655/focused138, four normal checks and116-obligation anchored Pre-QA passed.
15,118 protected files and private profiles/CA/key/retained run/archive bytes and
inventory remained intact. Prior failures and historical private-comparison caveat
remain preserved. Only the measured Windows open2/32 collision is accommodated;
strict validation, freshness, authentication, TLS, trial and media behavior remain.
Exact2versus32 in prior native failure remains unrecorded, not retrospectively known.

One expressly additional cumulative cycle4 is complete with PASS; no new repair
budget or future cycle is inferred. Root authorizes exact Task8 source/manifest/
evidence commit and push under the researcher's conditional instruction. Unrelated
dirty files stay unstaged. No merge/tag. READY_FOR_USER means manual acceptance
pending, not USER_ACCEPTED. Use orchestrator/restart_repair4_20261014/manual_acceptance_handoff.md.
Physical Quest/EnterXR/stereo was not rerun. Task7 post-ABORT/reconnect Confirm/look-focus
remains UNKNOWN/unfixed and second pinch/START blocked or unexecuted.


## Researcher manual acceptance - 2026-10-14

Researcher explicitly stated "i manually accept task 8" in the XR Task 9 request.
The accepted cumulative Task 8 checkpoint is cdad92a; latest installed EXE
SHA-256 32406038a75a310a73383c3549871e63d38c7e3dfb28c55a63cee9d1d45cf7e4.
Status is USER_ACCEPTED. Earlier QA failures, scope exclusions, counters and
limitations remain historical evidence and are not rewritten as PASS.
This acceptance does not accept Task 9 or authorize a validated tag here.
Manifest moved to completed under DEVELOPMENT_WORKFLOW; this appended entry
supersedes earlier pending-acceptance text only.
