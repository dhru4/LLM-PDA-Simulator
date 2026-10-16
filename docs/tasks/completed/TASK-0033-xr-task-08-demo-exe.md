# TASK-0033 - XR Integration Task 8: Windows demo EXE

**Status:** USER_ACCEPTED
**Created:** 2026-10-13
**Owner:** Orchestrator
**Baseline version:** v0.8.0, accepted XR6 plus preserved current unaccepted XR7 working state

## 1. Researcher request

Create codex/xr-task-08-demo-exe from current Task7 working state. Package LLM-PDA-XR-Demo.exe using existing project launch tools/components. Double click validates prerequisites, launches pinned Omniverse XR app, opens approved scene, starts authenticated WSS/gateway and HTTPS server, shows status and participant URL/optional QR, waits for Quest. Never automatically START a trial. Preserve Task7 source/evidence/history/checkpoints and documented unresolved Confirm/look-focus issue; do not fix or reinterpret it. This is XR Integration Task8, not repository/main Task8.

Keep private certificates/keys/grants/credentials external; preserve TLS/authentication. Reuse Task4–7 protocol/gateway/client/lifecycle/CloudXR architecture. Stop only owned processes; clear startup errors; packaged EXE requires no manual PowerShell/Node commands. Document one-time setup, included/external dependencies, EXE location, changed files, tests, known Task7 limitations. Follow implementation/QA/repair workflow, reuse eligible unrelated evidence, no merge until manual acceptance.

Additional owner direction: commit branches through XR Task7, without merging to main. This authorizes unaccepted checkpoint commits, not a QA PASS or acceptance.

## 2. Purpose / user value

Start the existing demo with a Windows GUI instead of manual terminal commands.

## 3. Classification and scope

**task_class:** `CLASS_B`
**classification_rationale:** Packaging/readiness/owned-process integration requires research and independent runtime QA; no exact ACTIVE CLASS_A pattern.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** New launcher/packaging/tests/operator docs only.
**protected_domains:** All existing source, scene, governance, simulator/gateway/client/media/lifecycle/scientific behavior; Task7 evidence/history/checkpoints and unresolved Confirm/look-focus issue.
**expected_file_scope:** tools/xr_demo_launcher.py, tools/xr_demo_runtime.py, tools/xr_demo_kit_bootstrap.py, tools/build_xr_demo_exe.py, tests/test_xr_demo_launcher.py, tests/test_xr_demo_packaging.py, docs/XR_DEMO_EXE.md. TASK-0033 manifest/evidence and ignored dist/build outputs administrative. No existing production/source changes.
**known_pattern_reused:** `None`

### In scope

- EXE packaging, prerequisite/readiness checks, secure existing composition, GUI status/URL, owned shutdown, setup docs.

### Out of scope

- Task7 repairs/acceptance, scientific changes, protocol/lifecycle duplication, automatic trial START, merge/tag.
- Per explicit owner direction during final QA: stopping immediately while the scene is loading. Preserve the observed early-stop failure as a known out-of-scope limitation; do not erase evidence or claim that case passes. Normal launcher Stop/close after readiness remains required.

## 4. Protected baseline behavior

14,205 preexisting files are pinned in orchestrator/task7_preservation_baseline.json and externally copied under this chat visualization root. Capture SHA256: 6d0a64c4465875d597fb9f2c9ad339b11e4f9ab617a342499e4b69b0e548345a. Existing source and all Task7 evidence remain byte-for-byte unchanged. New checkpoint records/commits preserve existing history. No changes to Task7 manifests are needed to record this separate task.

## 5. Researcher-controlled decisions

None needed for narrow wrapper. Existing operator-approved catalog/context/TLS inputs remain external; no default study identity, Condition, trial or participant text invented.

## 6. Acceptance criteria

- [x] AC-1 Packaged GUI EXE runs with no manual shell commands and validates pinned external prerequisites.
- [x] AC-2 Existing pinned XR application loads approved highway scene; existing gateway/WSS and HTTPS verified ready with TLS/authentication unchanged; no START.
- [x] AC-3 Clear status/errors and trusted participant enrollment URL shown; proof never placed in URL/QR/logs/source/EXE.
- [x] AC-4 Close/cancel/startup failure stops only launcher-owned processes/resources, bounded shutdown, unrelated Kit survives; rerun safe. Owner excludes immediate stopping while scene is loading; that observed limitation remains documented, with normal Stop/close after HTTPS-ready required.
- [x] AC-5 Focused launcher/package tests and all required normal checks pass; independent targeted Omniverse QA PASS.
- [x] AC-6 Existing source/Task7 evidence preserved; packaging/setup/dependencies/known limitation documented; no merge before manual acceptance.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator /root approved XR8-R1 2026-10-13
**pre_qa_task_revision:** `XR8-R1`
**pre_qa_source_commit:** `d7d791fe50f9b467a613b9a10db7fc0705ad678c`
**pre_qa_researcher_approval_reference:** `XR8-REQUEST-20261013`
**pre_qa_obligation_digest:** `5f2172fed2d4784c3655ba169ce2de7da11300f3e187b55621986c080834c9ba`

Approved read-only anchor: C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task33-xr8-preqa-anchor.json
Canonical SHA256 is independently supplied by root handoff: ebc49a3cc74424446941acc7d8cc945da83fa484a1d4ecc99a79e5636552bcde. Implementation must not edit/regenerate the anchor.

```json
{
  "schema": "llm_pda_pre_qa_v1",
  "task_id": "TASK-0033",
  "freeze_authority": "Orchestrator /root approved XR8-R1 2026-10-13",
  "obligations": [
    {
      "requirement_id": "XR8-001",
      "verification_type": "file_exists",
      "target": "tools/xr_demo_launcher.py",
      "required": true
    },
    {
      "requirement_id": "XR8-002",
      "verification_type": "file_exists",
      "target": "tools/xr_demo_runtime.py",
      "required": true
    },
    {
      "requirement_id": "XR8-003",
      "verification_type": "file_exists",
      "target": "tools/xr_demo_kit_bootstrap.py",
      "required": true
    },
    {
      "requirement_id": "XR8-004",
      "verification_type": "file_exists",
      "target": "tools/build_xr_demo_exe.py",
      "required": true
    },
    {
      "requirement_id": "XR8-005",
      "verification_type": "file_exists",
      "target": "tests/test_xr_demo_launcher.py",
      "required": true
    },
    {
      "requirement_id": "XR8-006",
      "verification_type": "file_exists",
      "target": "tests/test_xr_demo_packaging.py",
      "required": true
    },
    {
      "requirement_id": "XR8-007",
      "verification_type": "file_exists",
      "target": "docs/XR_DEMO_EXE.md",
      "required": true
    },
    {
      "requirement_id": "XR8-008",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_demo_launcher.py",
      "required": true
    },
    {
      "requirement_id": "XR8-009",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_demo_packaging.py",
      "required": true
    },
    {
      "requirement_id": "XR8-010",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/extension.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-011",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/scenario_editor.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-012",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/study_service.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-013",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-014",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/xr_command_audit.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-015",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/protocol.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-016",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/participant.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-017",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/session.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-018",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/dispatcher.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-019",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/lifecycle.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-020",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/host.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-021",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/extension.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-022",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/wss.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-023",
      "verification_type": "path_unchanged",
      "target": "clients/xr_gateway/protocol.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-024",
      "verification_type": "path_unchanged",
      "target": "clients/xr_gateway/wss_transport.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-025",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/hmi.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-026",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.participant/config/extension.toml",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-027",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.participant/llmpda_xr_participant/__init__.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-028",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-029",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-030",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/package.json",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-031",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/index.html",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-032",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/style.css",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-033",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/enroll.html",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-034",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/enroll.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-035",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/copy.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-036",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/client.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-037",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/app.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-038",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/interaction.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-039",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/panel.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-040",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/media.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-041",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/dependencies.json",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-042",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/README.md",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-043",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/vendor/cloudxr.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-044",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/vendor/CLOUDXR-LICENSE",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-045",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/vendor/cloudxr-package.json",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-046",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/vendor/iwer.min.js",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-047",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/vendor/IWER-LICENSE",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-048",
      "verification_type": "path_unchanged",
      "target": "tools/launch_xr_interface.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-049",
      "verification_type": "path_unchanged",
      "target": "tools/serve_xr_participant.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-050",
      "verification_type": "path_unchanged",
      "target": "tools/fetch_xr_participant_dependencies.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-051",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_interface_protocol.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-052",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_interface_preparation.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-053",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_interface_audit.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-054",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_interface_composition.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-055",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_interface_web_host.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-056",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_interface_launch.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-057",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/tests/app.test.mjs",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-058",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/tests/input.test.mjs",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-059",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/tests/media.test.mjs",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-060",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/tests/security.test.mjs",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-061",
      "verification_type": "path_unchanged",
      "target": "docs/XR_PARTICIPANT_INTERFACE.md",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-062",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.participant/llmpda_xr_participant/warning_view.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-063",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_warning_view.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-064",
      "verification_type": "path_unchanged",
      "target": "docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-065",
      "verification_type": "path_unchanged",
      "target": "docs/XR_WEBXR_GOVERNANCE.md",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-066",
      "verification_type": "path_unchanged",
      "target": "scenes/highway_v4_physics.usda",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-067",
      "verification_type": "path_unchanged",
      "target": "tools/launch_kit1103.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    },
    {
      "requirement_id": "XR8-068",
      "verification_type": "path_unchanged",
      "target": "tools/qa/qa_harness.py",
      "required": true,
      "reference": "d7d791fe50f9b467a613b9a10db7fc0705ad678c"
    }
  ]
}
```

## 7. Research / Solution Design

**Research Agent status:** COMPLETE

**Research handoff:** `RECOMMEND_DESIGN_REVIEW`

Authoritative detailed report: `docs/qa/evidence/TASK-0033/research/windows_demo_launcher_design_r1.md`.

Recommended new stdlib operator GUI/testable controller packaged as one-file windowed `LLM-PDA-XR-Demo.exe`. Bundle only Task8 launcher/controller plus Python/Tk; retain exact accepted repository, Kit110.3/runtime/profile/source/scene and pinned websockets12 external. Dynamically import and reuse original launch_xr_interface.build_command/build_child_environment, launch_kit1103 admission/profile and ParticipantServer. Set exact external websockets path before server import, sanitize PyInstaller Windows DLL/PATH inheritance before spawning Kit, and account for windowed stdout None. Do not invoke frozen sys.executable as a Python command. Omit optional QR.

New minimal owned Kit bootstrap opens only approved highway scene, publishes bounded unique-run/PID scalar scene/service/gateway/media readiness through existing read-only accessors, consumes exact local stop marker and calls public app.post_quit. No new simulator/protocol/lifecycle, no START/PREPARE/select, no existing Task7 edits. TLS-check services before reporting ready; native owner readiness is distinct from authenticated participant/decoded stereo status. Avoid a positive auth readiness probe that would consume/replace existing single participant session.

Fresh launcher-owned external config copies generate independent 32-byte URL-safe grant/enrollment proof with unchanged absolute <=900s expiry. Preserve explicit approved catalog/identity/context/permissions/media/origin exactly; no hidden identity/default/expiry renewal. Secrets outside repo/EXE/URL/log, local operator proof only. Graceful Stop/close/startup unwinding affects exact acquired child/server/run files only; cleanup timeout is visible failure, never silently report stopped. Preserve runtime-data/non-overwrite semantics.

No production credential provision tool exists; reuse original loaders/server and create only narrow local deployment copies. Current external XR-Task7 directory contains existing PEM cert/key and CA/tool, but no current control/interface JSON template. Approved nonsecret Task7 trusted_deployment_20261007.py records exact local diagnostic catalog recipe suitable for an Orchestrator-approved external current-host setup; localhost evidence grants no Quest LAN approval. Exact pinned runtime root is D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release; one-time cert/browser trust/LAN/DNS/firewall/GPU/Quest/runtime setup remains external and documented. Build PyInstaller in isolated build environment; bundled discovery Python3.12.14 has tkinter module but no PyInstaller, while Kit remains its accepted Python3.12.13.

Proposed exact new scope: tools/xr_demo_launcher.py, tools/xr_demo_runtime.py, tools/xr_demo_kit_bootstrap.py, tools/build_xr_demo_exe.py (or narrow .spec), tests/test_xr_demo_launcher.py, tests/test_xr_demo_packaging.py, docs/XR_DEMO_EXE.md plus Task8 administrative evidence/ignored build artifacts. Orchestrator freezes final names and obligations before Implementation.

Required focused tests: invalid/external-path/TLS/pin/port/config admission; fresh secrets/expiry/non-overwrite/approved bundle preservation; no-auto-trial-control; owned cleanup/failure/timeout; stale run/PID readiness; frozen source/DLL/PATH/stdio correctness; build allowlist/no secrets/artifact receipt. All four normal checks remain required. Native QA uses actual packaged EXE under unrelated cwd/PATH, exact Kit/scene/service/media/gateway/HTTPS readiness, paused EMPTY/no trial/logger mutations, owned Stop/natural exit/three reruns and invalid prerequisite/occupied-port behavior. Fresh Task8 QA is zero-trial, no mandatory manual enrollment or Task7 Confirm retesting; eligible unchanged Task7 checkpoints independently PASS_REUSED with precise source/dependency provenance. Task7 not fully PASS and unresolved post-ABORT/reconnect Confirm look-focus issue is preserved as UNKNOWN/unfixed; second pinch/START remain blocked/unexecuted. No merge/tag before manual acceptance.

Sources: official PyInstaller stable runtime-information/common-issues/operating-mode documents and NVIDIA UsdContext/IApp public API documentation, linked with version assumptions in research report. Existing accepted source/native helpers provide exact installation evidence. Risks: frozen DLL injection, external installation-bound pins, credential lease expiration, host-only localhost deployment, expired/deleted QA grants, native clean-exit timeout, and inherited Task7 limitation. No new scientific/researcher-controlled choice identified beyond explicit external operator setup.

### Final counted repair3 — pinned bootstrap audit

Research COMPLETE / `RECOMMEND_DESIGN_REVIEW`; detailed append-only report: `docs/qa/evidence/TASK-0033/research/repair3_pinned_bootstrap_api_audit.md`. QA3 exact native Item TypeError is confirmed by pinned ExtensionManager/Item stubs and independent receipt. Recommend indexed metadata['package/packageId'] matching accepted Task7 code; explicitly validate async open-stage (bool,str) tuple; make renderer/media/ownership failure monotonic so healthy media cannot erase bad renderer failure. Remaining service RuntimeStatus/ownership dataclass, Sessions RLock/valid, public copied media dictionaries and app/update/subscription accessors match exact existing contracts. Pure bounded signaling socket probe moves off Kit thread without Kit object worker access.

Pinned file-window POST_QUIT hook explains owner-observed Save/Don't Save cancellation while stage remains open/dirty; no human click or automatic cleanup PASS is inferred. New wrapper stop helper should reuse exact Task7 successful resource order: guard retained owned approved stage identity/path, disable only known participant extension, await combined original media/native/gateway/audit drain under finite bounds, direct context.close_stage_async with successful tuple+actual no-stage confirmation, update callbacks then post_quit. Absent media getter alone is insufficient; captured owner subscription/workers/journal writer/pending tickets, native XR inactivity and free ownership must agree. No settings dirtiness/fastShutdown/ignoreUnsaved/forced quit/save/trial/timeline writes or foreign-stage discard. Startup failure uses same stop helper; timeout remains cleanup error/retained lease. Direct operator Kit-X may keep normal save prompt; automatic launcher Stop/close must be validated with no Save/Don't Save action.

Required fresh focused tests cover faithful native Item indexed read, wrong renderer failure retention, False async open tuple, existing dataclass owner/readiness failure cases, original disable-release-close-quit ordering, ambiguous drain, foreign stage/failed close/timeout, failure-path cleanup and pure worker boundary. Normal implementation checks/frozen anchored gate/current EXE inventory precede QA4. Required fresh native confidence: actual packaged exact Kit/scene/service/v4/media/native readiness, trusted WSS+HTTPS and working host-verified LAN enrollment URL, paused EMPTY/no trial/logger; three owned launcher stop generations without prompt/human action, natural child exit/resources/private run/lease cleared, unrelated sentinel survives, all14,205 protected hashes unchanged. No Quest/enrollment/Task7 Confirm test or reinterpretation. Research made no production edits/native launch. Same seven-new-file scope/frozen obligations preserved; Research->Implementation->QA4 is ONE final repair3/3, and failure trips automatic retry breaker.

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** XR8-R1
**Acceptance criteria frozen:** YES

Research design windows_demo_launcher_design_r1.md approved. Omit optional QR to avoid dependency. Use external source-root dynamic imports, original strict TLS/server/launch validators, fresh private config copies without original template overwrite, no default catalog/context, scalar local read-only bootstrap and owned post_quit. Package allowlist only new launcher/runtime code; Kit bootstrap external new source. New external profile example may be documented inline in XR_DEMO_EXE.md. Preserve all baseline files. Native acceptance is launcher-focused zero-trial; eligible unchanged Task7 successes may be reused; Task7 unresolved Confirm remains unresolved and out of scope. No Quest hardware claim.

Owner clarified same-network Quest access during implementation. Root prepared new ACL-protected external XR-Task8 localhost QA and LAN templates, using exactly existing approved diagnostic catalog/Conditions/VALIDATION/PREPARED contexts. LAN bind explicitly approved by this task/owner clarification, current Ethernet IP 10.31.60.196, HTTPS19444/WSS19443. New IP+localhost SAN certificate signed with existing local CA; no trust-store/firewall changes. Default launcher.profile.json selects LAN; qa-local.profile.json selects loopback for native QA. All keys/templates/run credentials remain outside repository/EXE. Quest trust/private-network reachability remain one-time operator prerequisites and are not claimed tested. No new scientific/participant behavior or frozen-obligation change.

Root independently verified existing Task7 scene_view.xr1.0.4 dependency receipt raw SHA256 9b5c9f6493e896305d47a40943db85dfc050f5c8f41edc960201fa1d82e1f626 against external initial baseline and all42 installed package files. Approved exact existing --ext-folder logs/xr-task7-warning-runtime-qa15 appended by new wrapper after immutable receipt/inventory admission, matching successful existing Task7 native launches. No runtime version/dependency change, no new source scope, no package download/patch or old artifact edit. Existing frozen test obligations continue to cover dependency validation.

Owner narrowed independent QA on 2026-10-13 to native launcher startup through HTTPS readiness and a working participant URL. Quest URL entry, browser enrollment and headset behavior are not required for this task's QA. Validate the actual same-network URL from this host over trusted HTTPS, without START. This clarifies the existing zero-trial launcher acceptance scope; frozen obligations remain unchanged. Device-side trust and network reachability remain manual setup/acceptance.

Owner confirmed manual enrollment code entry is acceptable. The existing local Reveal enrollment proof button and unchanged enrollment page satisfy this; no automated enrollment or credential-in-URL change is authorized or needed.

Root approves Research repair3_pinned_bootstrap_api_audit.md as narrow corrective detail within XR8-R1: exact native Item indexed metadata, async stage-open/close tuple validation, monotonic readiness failures, pure bounded socket work off Kit thread; shared owned shutdown disables only this launch's original participant extension, awaits combined original media/gateway/audit/XR drain, verifies retained approved stage identity/path, directly closes that stage without saving, progresses callbacks, then post_quit. No forced quit/save flags, no foreign stage discard, no scientific/trial commands. Same seven NEW file scope/frozen obligations; no original dependency/source/Task7 modifications. Final counted repair3 now proceeds to Implementation then QA4. Direct Kit-window X retains original UI behavior; prompt-free automatic acceptance applies to launcher Stop/close/cancel. Three native zero-trial generations must prove automatic cleanup without human Save/Don'tSave interaction.

Owner explicitly removed immediate stopping during scene loading from QA acceptance after QA4's three normal-ready startup/stop generations passed. That early-stop attempt is NOT_REQUIRED_OWNER_SCOPE, with failure and retained resources preserved in evidence, never relabeled PASS. No production repair/change; no fourth cycle. Frozen deterministic obligations remain unchanged. QA may conclude only the reduced required scope; root must clear exact retained QA-owned Kit/lease safely before researcher handoff. Document limitation: wait for HTTPS-ready before normal Stop/close; early scene-loading Stop can report cleanup failure and require exact owned-process/manual lease recovery.

## 9. Implementation record

**Implementation Agent status:** COMPLETE
**Implementation handoff:** READY_FOR_PRE_QA: YES; READY_FOR_QA: NO (Orchestrator gate and independent QA pending)

Implemented only the seven approved NEW production/test/documentation files:
tools/xr_demo_launcher.py, tools/xr_demo_runtime.py, tools/xr_demo_kit_bootstrap.py,
tools/build_xr_demo_exe.py, tests/test_xr_demo_launcher.py,
tests/test_xr_demo_packaging.py, docs/XR_DEMO_EXE.md. Assigned administrative record
and evidence are under TASK-0033/implementation. Existing Task7 production,
governance, evidence and checkpoint files were not edited.

The windowed onefile operator GUI dynamically imports original external Task7
tools, verifies the accepted pin/dependencies plus separately approved exact
42-file renderer receipt, creates fresh exclusive external grants/proofs/config
copies, checks physical private paths/ACLs and trusted TLS/key/hostname/expiry,
opens only the approved saved highway through the fixed bootstrap, observes the
existing service/gateway/media owners, waits for paused EMPTY startup, then starts
the original ParticipantServer. It never selects/prepares/STARTs a trial, never
consumes a participant hello, and owns only its Kit Popen and HTTPS resources.
Finite status/error receipts omit proof/grant/config/exception payloads. Owned
graceful post_quit and bounded cleanup retain a run/lease on timeout; no global
process kill. Optional QR omitted as approved. Native readback additionally checks
actual pinned Kit/Python/runtime peers and approved renderer packageId/path.

Actual build artifact: dist/xr-demo/LLM-PDA-XR-Demo.exe, 11,944,907 bytes,
SHA256 a14e73a843fb4ac86e42b937d384b562a4e5b68b60c983fb6688ae26229fadd1.
Build Python3.12.4 / PyInstaller6.22.3 / TclTk8.6.13; accepted Kit embedded
Python3.12.13 and all runtime pins remain unchanged. Package receipt/collection
contain no credentials or copied Task7 code. Root installs this identical artifact
outside the repo beside its external sidecar profile; original dist artifact is
installation-bound and a development candidate, not a QA claim.

Final automated validation: focused28 launcher/packaging tests PASS; full normal
`python -m unittest discover -s tests -v`545 tests52.835s PASS; normal project
validation PASS; USD paths PASS (USDA text fallback); normal extension build PASS.
All final checks exit0. Real trusted offline TLS handshakes for configured external
authorities PASS; added trusted repeated handshake/wronghostname/untrustedCA tests.
No native Omniverse/participant runtime or Quest hardware test was executed by
Implementation. Exact outputs/build/source hashes and preserved unsuccessful
environment/stale-receipt attempts are recorded under implementation; see
validation_attempts.md. Restricted Windows socketpair and in-repository TEMP issues
were isolated without changing baseline tests/authentication; host checks use an
explicit external task-owned scratch. A discovered TLS1.3 handshake-close race was
repaired only in the new wrapper before Pre-QA, with finite local peer completion
and unchanged trusted TLS verification.

Compatibility/setup and limits: exact accepted external checkout/runtime/profile,
approved declarative catalog/context/templates, pinned websockets12 and verified
client bundles, private TLS/CA and run-root ACLs, stable same-network LAN IP/DNS,
firewall and actual Quest browser CA trust remain one-time setup. This host LAN
HTTPS19444 / WSS19443 and localhost-only QA profile are explicitly distinguished.
Task7 post-ABORT/reconnect START Confirm/look-focus remains unresolved, cause
UNKNOWN, second pinch/START blocked or unexecuted. No reinterpretation, repair,
blanket Task7 PASS, manual researcher acceptance, merge or tag is claimed.

No design blocker remains. The read-only externally approved anchor/digest and
frozen obligations were not edited or regenerated. The Orchestrator must run the
independently anchored Pre-QA gate before delegating native QA.

Latest researcher scope clarification received from Orchestrator: Task8 QA ends
after Omniverse/gateway/HTTPS and enabled working participant URL. Do not test Quest
URL entry or headset in this task. New launcher documentation records that limit;
historical Task7 scope/evidence remain unchanged.

### Implementation repair1 — packaging dependency collection

READY_FOR_PRE_QA: YES. QA cycle1's FAIL remains preserved; this repair does not
self-approve QA or change its record. Previous source/build receipts and changed
file snapshots were captured under implementation_repair_1 before editing, and
the failed a14e73a... EXE is retained at ignored build/xr-demo-repair1-failed.exe.

Only tools/build_xr_demo_exe.py, tests/test_xr_demo_packaging.py and
docs/XR_DEMO_EXE.md changed in this repair. New GUI/controller/bootstrap/launcher
tests remain byte-identical; no existing Task7 source/tool/authentication,
governance, evidence, receipt or dependency bytes were changed. Frozen obligations
and the externally approved anchor/digest remain untouched.

A read-only AST audit of52 accepted external tools/gateway/pinned websockets
dependency files identified required stdlib import entrypoints hidden from static
launcher analysis. Packaging explicitly collects those stdlib modules and normal
transitive hooks; it still excludes websockets and all Task7 implementation/assets.
The build now inspects the actual embedded PYZ and native extension inventory and
fails on missing required modules or copied Task7/websockets modules. Actual
collection contains210 pure modules, all18 required audited entrypoints, no
forbidden modules, and required _asyncio/_overlapped/_ssl extensions. Two practical
regressions independently inspect the EXE bytes and detect the original failed
artifact's missing urllib.request/error/http.client/asyncio modules.

Repair artifact: dist/xr-demo/LLM-PDA-XR-Demo.exe,12,923,097bytes;
SHA2565872a4b597bdbbe82e7f403b14746d2754de2d8230ec9412addafafdb2200cb4.
Build source SHA2561e611f27b37920fc7de6a964ce368453ab6eae8c0024ccb43ed6528febe9f049;
packaging test SHA25612e7431f0d565dc1cfdd2f4d4ac9f126a3afd78b75c6a9fba19a44cc819cd8d0;
doc SHA25623b340f9754944a4f7cc1add5bebb68928314bfd36763402fcfb64ee09a77070.
All seven source hashes and actual collection facts are preserved in repair1
source-receipt.json and build-receipt.json; module audit in dynamic_stdlib_audit.json.

Repair validation:30 focused tests PASS; complete normal full suite547 tests in
53.508s PASS; project validation PASS; USD path validation PASS (USDA text fallback);
extension build PASS; actual EXE build/inventory admission PASS. All final commands
exit0 using host context and verified external test scratch where required.
No Omniverse/participant native runtime or Quest launch executed by Implementation.
Root must install/re-admit the new exact artifact and run frozen Pre-QA before
independent QA cycle2. No new feature, TLS/auth change, trial START, headset claim,
Task7 repair/interpretation, merge or tag. Task7 Confirm/look-focus remains
unresolved, cause UNKNOWN, second pinch/START blocked or unexecuted.

### Implementation repair2 — strict Windows private run creation

READY_FOR_PRE_QA: YES. QA cycle2's formal FAIL and prior artifacts/source/receipts
remain preserved. Snapshot-before-edit records are under implementation_repair_2;
failed5872a4... EXE retained at ignored build/xr-demo-repair2-failed.exe.

Only tools/xr_demo_runtime.py, tests/test_xr_demo_launcher.py and
docs/XR_DEMO_EXE.md changed this repair. Windows run creation now exclusively
inherits its already admitted private physical parent's DACL, then rechecks the
actual new directory with the unchanged strict private_acl. POSIX retains0700.
This avoids Python's Windows0700 OWNER RIGHTS ACE that the strict validator
correctly rejects. No SID is newly allowed, no existing setup ACL is changed, and
original private config/authentication/TLS validators remain intact. Real Windows
tests verify new directory/file admission and rejection of a foreign Users read
ACE on a newly created empty test directory; foreign parent prevents child creation.

Complete actual DemoController.prepare was also exercised under
PATH=C:/Windows/System32 with approved external setup and only Popen intercepted:
real pins/renderer/dependencies/original config/TLS/port/profile checks all PASS,
fresh run and both config files pass strict actual ACL, original template bytes
unchanged, distinct credentials validated by original loader, exact run+lease
cleanup PASS. No Kit process, gateway/server owner or trial command was created.
Evidence: implementation_repair_2/prepare_no_native.py and prepare_no_native.json.

Final EXE dist/xr-demo/LLM-PDA-XR-Demo.exe12,921,694bytes, SHA256
2bc2e1f31dd2934a3697cad2f747ab47117fd1109cbdeef47238c26e64851a0d.
Runtime SHA2562ca8e185e8fa0b00753cdfd2cf9122688af0529c1d148e3900d7307a8396fd6d;
launcher-test SHA256ee349349b973fbe7bca521d00fab55285ea1b76bbda4612e15fb189976204538;
doc SHA2568983b513fa5040ecf3aa55d1ceee026eb6bb61bf4c2134dd5b4e2124ade641c8.
Complete hashes/build collection/old snapshots/logs under implementation_repair_2.
Actual embedded210 pure modules retain required18/no forbidden source modules.

All final commands exit0: focused32 tests1.681s PASS; normal full549 tests53.481s
PASS; validate_project PASS; validate_usd_paths PASS (USDA text fallback);
build_extension PASS; actual rebuilt EXE/inventory admission PASS. Production/test
and artifact source stayed frozen throughout final validation. Native application
and headset QA were not executed by Implementation. Root must install/re-admit
exact newhash and run the frozen independently anchored Pre-QA gate before QA3.
No obligation/anchor changes, Task7 repair, trial START, Quest entry/headset test,
manual acceptance, merge or tag. Task7 Confirm/look-focus remains unresolved,
cause UNKNOWN, second pinch/START blocked or unexecuted. QA repair counter remains
Orchestrator-owned2/3; this handoff makes no QA PASS claim.

### Implementation repair3 — pinned native contracts and owned stage discard

READY_FOR_PRE_QA: YES. Final counted repair3 follows the approved Research audit.
QA3 FAIL and all earlier snapshots/receipts remain unchanged. Snapshot-before-edit
files and the prior 2bc2e1... artifact (ignored build/xr-demo-repair3-failed.exe)
are retained. Immutable anchor and all68 frozen obligations remain untouched.

Changed only tools/xr_demo_kit_bootstrap.py, tools/xr_demo_runtime.py,
tests/test_xr_demo_launcher.py and docs/XR_DEMO_EXE.md within the approved seven
NEW files. No existing Task7 source, evidence, scientific behavior, authentication,
TLS, dependencies, setup ACLs or governance changes. No trial command or native
Omniverse/Quest application launch by Implementation.

Bootstrap uses indexed native Item metadata with the exact approved renderer
package ID/path; async open and close require actual (True,str) tuples plus actual
stage state/identity/path. Renderer/media/diagnostic/ownership failures are
monotonic and block media admission; public original RuntimeStatus and audit owner
contracts remain borrowed. A pure finite socket probe runs via asyncio.to_thread
with no Kit objects crossing the worker boundary. Fixed finite diagnostic phases
contain no original exceptions, owner identities, grants or proofs.

One shared ordinary/failure/cancel stop helper verifies the retained approved stage
and exact original participant extension ID0.1.0/source, disables only that owner,
then observes the original resource teardown. Previously valid media observations
and captured exact gateway remain latched. Release requires extension disabled,
native XR inactive, absent copied media/diagnostic facts without failure,
free/not-busy audit ownership, captured subscription absent, server listeners/
acceptor/workers drained and journal writer inactive with zero pending tickets.
Public media getter absence alone cannot satisfy it. Only after drain, direct
context.close_stage_async discards the exact owned stage without saving; successful
tuple and no actual stage are required, callback frames progress, then post_quit.
Foreign stages, quarantine, failed close or exhausted budget retain ownership and
report failure. One overall monotonic deadline bounds every phase inside the
profile's launcher wait; no save/dirty-state flags, forced quit/process kill,
trial abort/reset or original private shutdown calls. New subscription is released;
shutdown cancellation cannot interrupt this helper's original awaited teardown.

Fresh launcher tests use an Item-like binding whose get requires a default and
whose truthiness is forbidden, faithful native app/context/manager fakes, and
actual existing RuntimeStatus/XrAuditOwnerStatus dataclasses and Sessions/RLock.
They cover tuple failure/state/path, monotonic bad pins/diagnostics, owner/service/
stage/protocol/server/session/timeline admission, pure worker, exact resource stop
order, ambiguous getter plus independent drains, foreign stage/source, false close,
quarantine/timeout/shared budget, failure receipt, cancellation and unsubscribe.

Final actual EXE dist/xr-demo/LLM-PDA-XR-Demo.exe: 12,921,979bytes;
SHA256 148f840cffd7929962c192c3d71c19253328e5ae25a25b21af9c2c659adb98cb.
Actual embedded PYZ210 modules, required18 present, forbidden external modules
empty. Complete seven source hashes and exact build receipt are retained here.
All final checks exit0: launcher42 tests1.660s, focused49 tests2.550s, full566 tests
54.469s, project43 Python modules/8 scenarios/5 conditions, approved USD paths
(USDA fallback), normal extension build and actual onefile/windowed EXE build.
Host socket/TLS/ACL/full checks use verified private external TEMP/TMP. An initial
offline fake no-media disable defect was corrected in the test fixture; initial
extension-build sandbox TEMP denial is preserved separately and passed on retry
with explicit allowed scratch. Neither required protected source changes.

Root must install/re-admit this exact new artifact/source receipt, run the frozen
anchored gate, then delegate independent QA4. No self-approval of native readiness
or automatic cleanup. QA ends with trusted native gateway/HTTPS and working LAN
participant URL plus three automatic owned stops without human Save/Don'tSave;
no Quest, enrollment or Task7 Confirm behavior action. Direct Kit-window close
retains original save UI behavior. Task7 unresolved Confirm/look-focus remains
UNKNOWN and unfixed; second pinch/START remain blocked or unexecuted. No merge/tag
or manual acceptance claimed. No design blocker or scope deviation remains.

## 10. QA record

**QA Agent status:** COMPLETE
**QA cycle:** 1
**Overall verdict:** FAIL
**Runtime test status:** Packaged GUI minimal smoke FAIL before Kit spawn; later native/acceptance/edge checks NOT_EXECUTED.

Independent anchored gate PRE_QA_READY all68; project/USD/full545 tests/extension build all exit0. All14,205 protected files and main unchanged; installed/dist/source receipts independently match. Actual installed EXE under unrelated external cwd and PATH limited to Windows/System32 reports immediate `dependencies` error before `kit_started`, native status or HTTPS/participant URL. Read-only actual embedded PYZ inspection shows required dynamically imported stdlib `urllib.request`, `urllib.error`, `http.client`, `asyncio` absent. Recommended primary classification IMPLEMENTATION_ERROR; route to Implementation for packaging collection. No production repair by QA and no further runtime tests after failing tier. Full evidence/report: docs/qa/evidence/TASK-0033/qa_cycle_1/report.md. QA harness newline-digest TEST_ERROR corrected before validation/native work is separately documented and is not an implementation repair.

QA cycle2 started after independently received repair1 Pre-QA anchor/digest. Cycle1 verdict/evidence remain unchanged above; fresh cycle2 evidence is under docs/qa/evidence/TASK-0033/qa_cycle_2.

### QA cycle2 — implementation repair1

**QA Agent status:** COMPLETE
**QA cycle:** 2
**Overall verdict:** FAIL
**Runtime test status:** Actual repaired packaged GUI FAIL before Kit spawn; native/acceptance/edge checks NOT_EXECUTED.

Independent anchored gate PRE_QA_READY all68; fresh30 focused tests and actual installed210-module artifact inventory PASS, newhash/source receipts match; valid unchanged project/USD/full545/build QA results explicitly PASS_REUSED. All14,205 protected files/main unchanged. GUI now passes missing-import failure but reports `private_acl` after21.46s. All supplied existing private paths PASS; exact own run `mkdir(mode=0o700)` produces allowed SID S-1-3-4 which the new validator rejects. Read-only empty QA probe confirms mismatch and is removed. Recommended classification IMPLEMENTATION_ERROR, route narrow new wrapper directory creation/admission repair. No production repair/setup change by QA. Closed exact owned GUI, no lease/run/Kit retained; no trial or headset actions. Evidence: docs/qa/evidence/TASK-0033/qa_cycle_2/report.md. QA-only diagnostic shell-module TEST_ERROR correction is separately documented and uncounted.

### QA cycle3 — implementation repair2

**QA Agent status:** COMPLETE
**QA cycle:** 3
**Overall verdict:** FAIL
**Runtime test status:** Actual native minimal smoke FAIL; later HTTPS/URL/acceptance/edge/confidence checks NOT_EXECUTED.

Independent anchored gate PRE_QA_READY all68/focused32, exact newhash/source/inventory admission PASS, valid unrelated checks explicitly PASS_REUSED. Kit35020 launched and approved highway opened, but bootstrap falls back to failed/allfalse/UNKNOWN and GUI reports native error before HTTPS. Exact pinned dictionary binding disproves line50 one-argument `metadata.get`: requires explicit default; direct standalone native Item reproduces TypeError. Recommended primary API_ASSUMPTION_ERROR -> Research narrow bootstrap/public API/readiness/shutdown audit. Full raw native log and evidence: docs/qa/evidence/TASK-0033/qa_cycle_3/report.md. Owner-observed Save/Don'tSave prompt plus logged shutdown cancellation retained; human click unknown, no automated cleanup PASS claimed. Kit/lease/run gone, approved scene/all14,205 baseline/main unchanged. No production repair/trial/enrollment/headset action. QA-only quoting/diagnostic attempts documented separately and uncounted.

### QA cycle4 — implementation repair3, owner-reduced final scope

**QA Agent status:** COMPLETE
**QA cycle:** 4
**Overall verdict:** PASS
**Runtime test status:** Actual installed native GUI, original trusted LAN HTTPS/URL/assets, three ready-generation automatic owned stops and required reduced-scope errors PASS. No enrollment/START/headset actions.

Independent anchored gate PRE_QA_READY all68/focused49 and exact installed148f840cffd7929962c192c3d71c19253328e5ae25a25b21af9c2c659adb98cb/source/inventory admission PASS; valid unchanged normal checks explicitly PASS_REUSED, current full566 implementation provenance separately recorded. Three fresh ready generations Kit8320/32864/38592 have stage/service/gateway/media ready, paused EMPTY/noSTART, six trusted HTTP200 responses each, exact listener owners, no Save/Don'tSave interaction and automatic cleanup6.219/1.851/6.218s. Exact URL https://10.31.60.196:19444/participant/enroll. Missing profile, occupied port, preflight cancellation and second-instance busy refusal PASS; unrelated process sentinels survive. Same-host LAN evidence does not claim Quest/remote reachability. Direct logger getter not added; UI OFF, paused EMPTY/noSTART, metadata-only audits and no new participant logs corroborate inactivity.

Preserve negative_early_exit failure unchanged: actual scenario is owned Stop while scene loading, exact GUI-equivalent stop marker before readiness; bootstrap phase drain,60.044s cleanup timeout, Kit30764/run/lease retained. Exact failing drain predicate unknown. Owner explicitly removed this scenario from acceptance; disposition NOT_REQUIRED_OWNER_SCOPE, never PASS or a QA-only error. Root authorized completing reduced scope with prior three required ready-generation PASS receipts valid. Ordinary exact owned Kit close showed Save prompt; explicitly authorized Don'tSave click led normal PID exit in1.003s with scene unchanged. Only then exact owned run files/lease removed after both original PIDs absent. This is manual recovery of the excluded observation, not automatic cleanup PASS. No forced/global kill, source repair, fourth repair cycle, scientific action or erased evidence.

Final all14,205 protected files/main/approved scene/candidate unchanged; owned PID/listeners/run/lease gone. Task7 Confirm/look-focus remains UNKNOWN/unfixed, second pinch/START unexecuted. Prior cycle1–3 verdicts preserved. QA-only redundant-close, exact-window selection and final receipt-key corrections are documented, uncounted and required no production edits. Full report and machine receipt: docs/qa/evidence/TASK-0033/qa_cycle_4/report.md and final_verdict.json. Repair counter remains Orchestrator-owned3/3; no merge/tag/manual acceptance.

## 11. Orchestrator routing decision

**Route:** Implementation repair cycle1: QA cycle1 FAIL, IMPLEMENTATION_ERROR. Installed EXE omitted stdlib dynamic-import dependencies (urllib.request/error, http.client, asyncio) needed by unchanged external accepted tools. Preserve cycle1 evidence. Approved repair only seven NEW Task8 files, primarily packaging collection and focused regression tests; no existing source/dependency/governance/Task7 changes. Rebuild and independently re-admit exact installed artifact, run frozen Pre-QA before QA cycle2. No Research redesign required.
**QA-triggered repair/retry cycles used:** 3 / 3
**Retry circuit breaker:** OPEN

Owner reaffirmed the three-cycle limit and clarified on 2026-10-13 that QA/test/harness errors do not count as repair cycles. Initial QA failure is also not a repair cycle. Count routed implementation repair cycles followed by independent QA; retain all verdicts and test-error corrections as evidence.

Initial frozen gate was PRE_QA_READY all68; offline545 tests and all required checks passed. Actual windowed EXE failed before Kit spawn; see qa_cycle_1/report.md. QA's corrected preservation digest TEST_ERROR was separate and uncounted. Root dispatching Implementation on this packaging failure is counted repair1; main/protected baseline unchanged.

Repair1 handoff accepted: installed5872a4b597bdbbe82e7f403b14746d2754de2d8230ec9412addafafdb2200cb4, 12,923,097bytes. Full547/focused30 tests and all required checks PASS. Frozen root gate again PRE_QA_READY all68, evidence orchestrator/pre_qa_repair1.json. Route QA cycle2 for actual repaired packaged startup; repair counter remains1/3.

QA cycle2 failure classified IMPLEMENTATION_ERROR: new run-directory mkdir(mode=0o700) creates a Windows OWNER RIGHTS SID S-1-3-4 ACE which new private_acl rejects; independently supplied existing profile/parent/templates/cert ACLs all PASS. Native Kit not spawned. Exact reproduction and metadata in qa_cycle_2/acl_diagnosis.json; preserve prior failure/artifacts. Route Implementation repair2, only new Task8 launcher/tests/docs needed. Preserve strict private ownership and authentication/TLS; use correctly admitted new-run creation under already-private external parent without altering any existing ACL/source. Frozen Pre-QA and exact rebuilt EXE re-admission required before QA cycle3. No Research redesign. This production failure consumes repair2; QA-only errors remain uncounted.

Repair2 handoff accepted: installed2bc2e1f31dd2934a3697cad2f747ab47117fd1109cbdeef47238c26e64851a0d, 12,921,694bytes. Full549/focused32 PASS, all normal checks PASS and actual no-native completeprepare under minimalPATH PASS. Unchanged strict ACL checks admit new inherited private run/configs and reject foreign Users ACE. Initial root gate repair2 was PRE_QA_NOT_READY XR8-008 because root omitted the intended external private TEMP setting; two real Windows ACL test fixtures rejected the default scratch parent. Original failed gate preserved in orchestrator/pre_qa_repair2.json. Root corrects its test environment and reruns frozen obligations without changing code or consuming a QA repair cycle. READY_FOR_QA was set prematurely in the same tool call and immediately corrected before delegation; no QA cycle3 started.

Corrected environment gate PRE_QA_READY all68: orchestrator/pre_qa_repair2_private_temp.json. Source/artifact unchanged. Route QA cycle3 now; counter2/3.

During QA cycle3 owner reported Omniverse Save/Don't Save prompt while closing. Root instructed Don't Save to preserve approved scene; no click or successful automatic shutdown is inferred. QA must record exact owned-PID exit/prompt evidence. Launcher cleanup must never save runtime changes into approved baseline scene. This launcher shutdown finding is distinct from preserved Task7 Confirm/look-focus limitation.

QA cycle3 formal FAIL: API_ASSUMPTION_ERROR. Pinned Kit loads approved highway, but new bootstrap uses native carb.dictionary.Item.get with missing required default, directly reproduced without app relaunch (qa_cycle_3/native_dictionary_signature.json). HTTPS/later tiers stopped. Save prompt is owner-observed and automatic shutdown unverified; owned resources gone, all protected files/main unchanged. Route Research narrow existing API/scene shutdown audit then Implementation and QA cycle4 as ONE final counted repair3. No unrelated Task7 behavior or scientific/design change authorized. Same seven NEW files scope; no governance/oldsource edits. If final downstream QA fails, trip breaker and HUMAN_REVIEW_REQUIRED; no automatic fourth repair. QA-only errors remain uncounted.

Repair3 handoff accepted: installed148f840cffd7929962c192c3d71c19253328e5ae25a25b21af9c2c659adb98cb, 12,921,979bytes. Full566/focused49 tests PASS, all normal checks PASS. Final artifact210 pure modules/all18 required/no forbidden. Frozen root gate PRE_QA_READY all68 (orchestrator/pre_qa_repair3.json), proper private TEMP. A Windows-encoded dash in new section9 prevented initial manifest UTF-8 parse before the gate; root preserved original bytes and corrected only that punctuation encoding, with receipt. No production/obligation change or added QA repair cycle. Route final QA cycle4; counter3/3. Stop and HUMAN_REVIEW_REQUIRED if this final QA fails; no new automatic repair.

## 12. Researcher handoff

**Ready for researcher:** YES, under the final owner-reduced QA scope.
QA cycle4 PASS; full566/focused49 checks and frozen68 gate PASS. Installed EXE D:/ov/XR Demo/LLM-PDA-XR-Demo.exe SHA148f840cffd7929962c192c3d71c19253328e5ae25a25b21af9c2c659adb98cb; double-click, wait HTTPS-ready, URL https://10.31.60.196:19444/participant/enroll. Existing manual enrollment proof entry remains explicit; no START. Three native ready generations/automatic owned shutdowns PASS. Excluded scene-loading stop failure/recovery documented, no retained process/run/lease. Final root preservation all14,205 unchanged/main unchanged and final anchored gate PRE_QA_READY. Detailed artifact/setup/dependencies/changed files/tests/limitations: orchestrator/final_handoff.md, docs/XR_DEMO_EXE.md and qa_cycle_4/report.md. Manual researcher acceptance remains pending; no merge/tag.

## 13. Researcher decision

PENDING; no merge/tag before manual acceptance.


## Researcher manual acceptance - 2026-10-14

Researcher explicitly stated "i manually accept task 8" in the XR Task 9 request.
The accepted cumulative Task 8 checkpoint is cdad92a; latest installed EXE
SHA-256 32406038a75a310a73383c3549871e63d38c7e3dfb28c55a63cee9d1d45cf7e4.
Status is USER_ACCEPTED. Earlier QA failures, scope exclusions, counters and
limitations remain historical evidence and are not rewritten as PASS.
This acceptance does not accept Task 9 or authorize a validated tag here.
Manifest moved to completed under DEVELOPMENT_WORKFLOW; this appended entry
supersedes earlier pending-acceptance text only.
