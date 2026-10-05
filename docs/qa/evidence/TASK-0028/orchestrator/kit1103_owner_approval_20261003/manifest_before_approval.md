# TASK-0028 - XR workstream Task 3: Meta XR Simulator / Omniverse OpenXR

**Status:** HUMAN_REVIEW_REQUIRED  
**Created:** 2026-10-02  
**Owner:** Orchestrator  
**Baseline version:** v0.8.0 unless superseded by an accepted release

## 1. Researcher request

Connect the existing Omniverse XR application to already-installed Meta XR Simulator through the supported OpenXR path and verify actual visible stereo driver view, head view isolation, ego.camera anchoring, vehicle-carried driver view, source USD preservation, clean XR exit and desktop-after operation. Inspect governance/current XR app/current OpenXR runtime/supported Meta activation first; reuse Task2 driver-camera work. This is separate from blocked XR Task2: preserve all its evidence/history and do not reopen/reinterpret it. Only supported/public reversible XR-specific mechanisms; no vendor patch/private API/USD/physics/scientific/governance changes. Use implementation -> initial independent QA -> up to three automatic repair cycles; initial QA is not a repair cycle. Do not stop between ordinary repair attempts. On PASS report exact versions/runtime/visible stereo/head/driver-follow/USD/desktop/shutdown/changed-files/tests; commit/push only if normal workflow requires, stop for manual acceptance, no merge.

## 2. Purpose / user value

Establish a separate native Meta OpenXR development validation path for the existing driver view, without changing or reopening the stopped CloudXR/WebXR Task2.

## 3. Classification and scope

**task_class:** `CLASS_C`
**classification_rationale:** New vendor OpenXR runtime integration and visible stereo/lifecycle validation; no CLASS A eligibility claimed.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** Task3-specific XR launcher/configuration/adapter and runtime QA.
**protected_domains:** Task2 source/evidence/manifest/history; existing baseline, source USD, physics, scientific behavior, governance, vendor packages, global runtime/settings where process-scoped activation suffices.
**expected_file_scope:** Exactly six additive source files in approved r1 design, plus new Task3 manifest/evidence. Task2 pure helper reused read-only.
**known_pattern_reused:** `None`

### In scope

- Six approved additive Task3 files, current native Meta OpenXR selection/lifecycle, driver-view helper reuse, independent runtime/color/motion/source/cleanup/desktop evidence.

### Out of scope

- Reopening Task2, CloudXR/WebXR repairs, Task2 source/evidence/history edits, vendor/private API changes, global runtime activation, new scientific or study behavior, merge/tag before acceptance.

## 4. Protected baseline behavior

- Preserve original PhysX ego, deterministic traffic/perception, Scenario/Condition/TOR/HMI/AI/logger semantics, USD interface/source closure and normal desktop operation.
- Preserve every Task2 branch reference/source/evidence/manifest/history byte at entry, all74 protected files and303 unrelated prior files; root verification1273rows has no mismatch.
- Preserve owner Meta frontend PID3308 and existing registry/environment preferences; new configuration is child-process/transient only.

## 5. Researcher-controlled decisions

No additional decision needed for the approved supported process-specific path. Vendor/private APIs, protected baseline/scientific/governance changes, new QA exception, runtime/GPU replacement, merge/tag and any repair beyond3 require separate researcher authorization. Owner head-input assistance may be required for actual later movement observation; no automatic substitute is approved.
## 6. Acceptance criteria

Use objective, observable criteria whenever possible.

- [x] AC-1 Installed Meta simulator/runtime/Kit/Spatial versions identified; supported runtime selection verified for the XR process.
- [x] AC-2 Existing XR application and Task2 driver helpers reused; all Task2 source, manifest, evidence and history remain byte-identical to entry.
- [ ] AC-3 Meta XR session genuinely starts; actual visible stereo research-scene/color output observed from runtime/compositor, not pose/metadata/counts alone.
- [ ] AC-4 Head rotation and translation visibly change only the participant view; head input does not move the ego vehicle.
- [ ] AC-5 View remains anchored to existing ego.camera; existing-authority vehicle motion carries the driver view correctly.
- [ ] AC-6 Source USD closure disk fingerprints, loaded source serialization and edit-target protection remain unchanged.
- [ ] AC-7 XR exit restores owned settings/transient anchors and releases callbacks; repeated enable/disable creates no duplicates.
- [ ] AC-8 Natural shutdown leaves no task-owned processes/endpoints; forced housekeeping cannot turn cleanup failure into PASS.
- [ ] AC-9 Ordinary desktop simulator works afterward without persisted XR settings or Meta/CloudXR dependency.
- [ ] AC-10 Required offline checks/build, independent applicable runtime regression and edge cases pass under existing QA gates.
- [ ] AC-11 No vendor/private-API/USD/physics/scientific/governance changes; configuration is reversible and XR-specific.
- [ ] AC-12 On independent PASS report versions/runtime/stereo/head/driver-follow/USD/desktop/shutdown/files/tests; stop for manual acceptance, no merge/tag. Initial QA counts0; at most3 routed repair cycles.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator; researcher Task3 request 2026-10-02
**pre_qa_task_revision:** `xr-task-03-r1-meta-system-openxr`
**pre_qa_source_commit:** `663bc46017d6ddff83acb283a8615e2e9c90b546`
**pre_qa_researcher_approval_reference:** `2026-10-02-researcher-start-xr-task3-meta-simulator`
**pre_qa_obligation_digest:** `271a9aa7be6ea5bf869ba39e19051d22a0b9a24debfe76191b76f31110763955`

Approved read-only anchor path: `C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3/xr-task-03-r1-preqa-anchor.json`
Expected canonical anchor SHA-256 is supplied independently by Orchestrator to Implementation and QA; never default from candidate files. Frozen readiness does not prove visible rendering or independent acceptance.

```json
{
  "schema": "llm_pda_pre_qa_v1",
  "task_id": "TASK-0028",
  "obligations": [
    {
      "requirement_id": "XR3-FILE-1",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.meta_simulator/config/extension.toml",
      "required": true
    },
    {
      "requirement_id": "XR3-FILE-2",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/__init__.py",
      "required": true
    },
    {
      "requirement_id": "XR3-FILE-3",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py",
      "required": true
    },
    {
      "requirement_id": "XR3-FILE-4",
      "verification_type": "file_exists",
      "target": "tools/launch_meta_xr_simulator.py",
      "required": true
    },
    {
      "requirement_id": "XR3-FILE-5",
      "verification_type": "file_exists",
      "target": "tests/test_meta_xr_simulator.py",
      "required": true
    },
    {
      "requirement_id": "XR3-FILE-6",
      "verification_type": "file_exists",
      "target": "docs/XR_META_SIMULATOR.md",
      "required": true
    },
    {
      "requirement_id": "XR3-TEST-EXISTS-1",
      "verification_type": "test_exists",
      "target": "tests/test_meta_xr_simulator.py#test_launcher_reuses_protected_xr_prefix",
      "required": true
    },
    {
      "requirement_id": "XR3-TEST-PASS-1",
      "verification_type": "test_passes",
      "target": "tests.test_meta_xr_simulator.MetaXRSimulatorTests.test_launcher_reuses_protected_xr_prefix",
      "required": true
    },
    {
      "requirement_id": "XR3-TEST-EXISTS-2",
      "verification_type": "test_exists",
      "target": "tests/test_meta_xr_simulator.py#test_child_environment_isolation",
      "required": true
    },
    {
      "requirement_id": "XR3-TEST-PASS-2",
      "verification_type": "test_passes",
      "target": "tests.test_meta_xr_simulator.MetaXRSimulatorTests.test_child_environment_isolation",
      "required": true
    },
    {
      "requirement_id": "XR3-TEST-EXISTS-3",
      "verification_type": "test_exists",
      "target": "tests/test_meta_xr_simulator.py#test_dry_run_and_missing_runtime_fail_closed",
      "required": true
    },
    {
      "requirement_id": "XR3-TEST-PASS-3",
      "verification_type": "test_passes",
      "target": "tests.test_meta_xr_simulator.MetaXRSimulatorTests.test_dry_run_and_missing_runtime_fail_closed",
      "required": true
    },
    {
      "requirement_id": "XR3-TEST-EXISTS-4",
      "verification_type": "test_exists",
      "target": "tests/test_meta_xr_simulator.py#test_helper_reuse_without_streaming_activation",
      "required": true
    },
    {
      "requirement_id": "XR3-TEST-PASS-4",
      "verification_type": "test_passes",
      "target": "tests.test_meta_xr_simulator.MetaXRSimulatorTests.test_helper_reuse_without_streaming_activation",
      "required": true
    },
    {
      "requirement_id": "XR3-TEST-EXISTS-5",
      "verification_type": "test_exists",
      "target": "tests/test_meta_xr_simulator.py#test_transient_profile_settings_and_native_readbacks",
      "required": true
    },
    {
      "requirement_id": "XR3-TEST-PASS-5",
      "verification_type": "test_passes",
      "target": "tests.test_meta_xr_simulator.MetaXRSimulatorTests.test_transient_profile_settings_and_native_readbacks",
      "required": true
    },
    {
      "requirement_id": "XR3-TEST-EXISTS-6",
      "verification_type": "test_exists",
      "target": "tests/test_meta_xr_simulator.py#test_native_calibration_and_driver_isolation",
      "required": true
    },
    {
      "requirement_id": "XR3-TEST-PASS-6",
      "verification_type": "test_passes",
      "target": "tests.test_meta_xr_simulator.MetaXRSimulatorTests.test_native_calibration_and_driver_isolation",
      "required": true
    },
    {
      "requirement_id": "XR3-TEST-EXISTS-7",
      "verification_type": "test_exists",
      "target": "tests/test_meta_xr_simulator.py#test_loss_stage_stop_and_reenable",
      "required": true
    },
    {
      "requirement_id": "XR3-TEST-PASS-7",
      "verification_type": "test_passes",
      "target": "tests.test_meta_xr_simulator.MetaXRSimulatorTests.test_loss_stage_stop_and_reenable",
      "required": true
    },
    {
      "requirement_id": "XR3-TEST-EXISTS-8",
      "verification_type": "test_exists",
      "target": "tests/test_meta_xr_simulator.py#test_teardown_ownership_and_startup_failure",
      "required": true
    },
    {
      "requirement_id": "XR3-TEST-PASS-8",
      "verification_type": "test_passes",
      "target": "tests.test_meta_xr_simulator.MetaXRSimulatorTests.test_teardown_ownership_and_startup_failure",
      "required": true
    },
    {
      "requirement_id": "XR3-TEST-EXISTS-9",
      "verification_type": "test_exists",
      "target": "tests/test_meta_xr_simulator.py#test_task2_entry_preservation",
      "required": true
    },
    {
      "requirement_id": "XR3-TEST-PASS-9",
      "verification_type": "test_passes",
      "target": "tests.test_meta_xr_simulator.MetaXRSimulatorTests.test_task2_entry_preservation",
      "required": true
    },
    {
      "requirement_id": "XR3-PRESERVATION-AUTHORITY",
      "verification_type": "value_equals",
      "target": "docs/qa/evidence/TASK-0028/orchestrator/preservation_authority.json",
      "required": true,
      "expected": {
        "schema": "task3_preservation_authority_v1",
        "task_id": "TASK-0028",
        "snapshot_path": "docs/qa/evidence/TASK-0028/orchestrator/task2_preservation_entry.json",
        "snapshot_sha256": "8bb3302b851fdd2362ba0b4b4afa755eb740d868663179236d2a2e024dfd5a02",
        "expected_files": 896
      }
    },
    {
      "requirement_id": "XR3-PROTECTED-1",
      "verification_type": "path_unchanged",
      "target": "AGENTS.md",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-2",
      "verification_type": "path_unchanged",
      "target": "PROJECT_RULES.md",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-3",
      "verification_type": "path_unchanged",
      "target": "apps/application_provenance.json",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-4",
      "verification_type": "path_unchanged",
      "target": "apps/llmpda.sim.kit",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-5",
      "verification_type": "path_unchanged",
      "target": "apps/llmpda.sim.xr.kit",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-6",
      "verification_type": "path_unchanged",
      "target": "conditions/fixed_audio_only.json",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-7",
      "verification_type": "path_unchanged",
      "target": "conditions/fixed_visual_audio.json",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-8",
      "verification_type": "path_unchanged",
      "target": "conditions/fixed_visual_only.json",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-9",
      "verification_type": "path_unchanged",
      "target": "conditions/no_warning_control.json",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-10",
      "verification_type": "path_unchanged",
      "target": "conditions/tactile_adapter_example.json",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-11",
      "verification_type": "path_unchanged",
      "target": "docs/DEVELOPMENT_WORKFLOW.md",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-12",
      "verification_type": "path_unchanged",
      "target": "docs/RELEASE_PROCESS.md",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-13",
      "verification_type": "path_unchanged",
      "target": "docs/TEST_MATRIX.md",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-14",
      "verification_type": "path_unchanged",
      "target": "docs/XR_WEBXR_GOVERNANCE.md",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-15",
      "verification_type": "path_unchanged",
      "target": "docs/agents/implementation_agent.md",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-16",
      "verification_type": "path_unchanged",
      "target": "docs/agents/orchestrator.md",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-17",
      "verification_type": "path_unchanged",
      "target": "docs/agents/qa_agent.md",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-18",
      "verification_type": "path_unchanged",
      "target": "docs/agents/research_agent.md",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-19",
      "verification_type": "path_unchanged",
      "target": "docs/memory/repository_memory_v1.json",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-20",
      "verification_type": "path_unchanged",
      "target": "docs/qa/QA_PROTOCOL.md",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-21",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/config/extension.toml",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-22",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/docs/README.md",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-23",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/__init__.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-24",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/actor_ownership.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-25",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/condition_manager.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-26",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/condition_model.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-27",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/device_contracts.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-28",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/device_hub.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-29",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/ego_control_authority.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-30",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/ego_controller.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-31",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/event_scheduler.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-32",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/experiment_configuration.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-33",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-34",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/extension.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-35",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/external_llm_connector.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-36",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/external_llm_contracts.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-37",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/external_llm_provider.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-38",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/external_llm_sources.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-39",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/hmi.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-40",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/live_state.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-41",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/omniverse_world_adapter.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-42",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/paths.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-43",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/perception.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-44",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/personalization_context.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-45",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/platform_contracts.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-46",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/platform_runtime.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-47",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/research_selection.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-48",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/researcher_control.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-49",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/researcher_external_llm.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-50",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/runtime_mode.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-51",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/scenario_editor.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-52",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/scenario_manager.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-53",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/scenario_model.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-54",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/simulated_device_adapter.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-55",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/study_service.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-56",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/study_workflow.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-57",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/time_mapping.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-58",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/traffic_provider.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-59",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/trial_state.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-60",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/warning_decision.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-61",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/warning_preparation.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-62",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/warning_stimuli.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-63",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/warning_update_contracts.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-64",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/world_port.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-65",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/stimuli/template/library.json",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-66",
      "verification_type": "path_unchanged",
      "target": "scenarios/ego_automation_test.json",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-67",
      "verification_type": "path_unchanged",
      "target": "scenarios/example_lead_vehicle.json",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-68",
      "verification_type": "path_unchanged",
      "target": "scenarios/m5_event_demo.json",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-69",
      "verification_type": "path_unchanged",
      "target": "scenarios/m5_event_demo_v2.json",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-70",
      "verification_type": "path_unchanged",
      "target": "scenarios/m6_logging_demo.json",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-71",
      "verification_type": "path_unchanged",
      "target": "scenarios/m7_hmi_demo.json",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-72",
      "verification_type": "path_unchanged",
      "target": "scenarios/m8_condition_demo.json",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-73",
      "verification_type": "path_unchanged",
      "target": "scenarios/perception_ttc_test.json",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-74",
      "verification_type": "path_unchanged",
      "target": "scenes/highway_v4_interface.json",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-75",
      "verification_type": "path_unchanged",
      "target": "scenes/highway_v4_physics.usda",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-76",
      "verification_type": "path_unchanged",
      "target": "tools/launch_simulator.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-77",
      "verification_type": "path_unchanged",
      "target": "tools/qa/kit_runtime_probe.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-78",
      "verification_type": "path_unchanged",
      "target": "tools/qa/qa_harness.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-79",
      "verification_type": "path_unchanged",
      "target": "tools/qa/run_runtime_probe.ps1",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    },
    {
      "requirement_id": "XR3-PROTECTED-80",
      "verification_type": "path_unchanged",
      "target": "tools/qa/task_0003_traffic_probe.py",
      "required": true,
      "reference": "663bc46017d6ddff83acb283a8615e2e9c90b546"
    }
  ]
}
```

## 7. Research / Solution Design

**Research Agent status:** COMPLETE - r1, research-only; no launch/activation or production edit.

### Current implementation relevant to task

Installed MetaXRSimulator207.0.0.18.123 / metavr1.8.0.17.10, native NVIDIA OpenXR109 / XRCore109 / Kit110.2. Existing XR app and Task2 source remain read-only. Task2 startup explicitly selects CloudXR; only its pure driver_view helper is reused through a file-spec, without importing/enabling its IExt package.

### Recommended solution

Add a Task3-only adapter and launcher. Preserve the existing XR foundation argv; enable only Task3, off by default with explicit start-viewing. Child-only XR_RUNTIME_JSON selects D:/MetaXR/meta_openxr_simulator.json before instance creation; transient native runtime token resolves system. Use existing native VR activation, nineteen owned settings with persistenceFalse/opaque/view-control isolation/three stage overridesFalse, valid actual-output/session/head guard, existing ego.camera once-per-epoch native anchor and compare-before-restore teardown. No source authoring, vehicle/trial authority, global runtime write or UI/vendor/baseline change. Full bounded design: [design-r1.md](../../qa/evidence/TASK-0028/research/design-r1.md).

### Alternatives considered

Do not invoke installed activate/deactivate scripts or CLI runtime activation (global registry effects), Task2 startup (hardcoded CloudXR), full XR UI bundle, private RPC/API layer, per-frame recenter, duplicate camera/world, or renderer/Eco/async changes. Native Meta CLI compositor recording provides supported visual evidence; its input settings are not a direct head-pose setter.

### Affected modules/files

New files only: app_exts/llmpda.xr.meta_simulator/config/extension.toml; app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/{__init__.py,extension.py}; tools/launch_meta_xr_simulator.py; tests/test_meta_xr_simulator.py; docs/XR_META_SIMULATOR.md. Existing apps, Task2 files/evidence/manifest, shared helper, simulator core/USD/governance/vendor/general QA stay unchanged.

### Technical sources / API assumptions

- Primary Meta native overview/getting-started/keyboard interaction and CLI1.8 help, Khronos loader1.0.34 XR_RUNTIME_JSON override, NVIDIA native core/profile/anchor documentation and exact installed public wrappers/runtime selector tokens are cited with paths/lines in design-r1. Installed activation scripts confirmed global HKLM writes; they are excluded. Public child-local OMNICLIENT_HUB_MODE=disabled is included for local-only natural cleanup, without editing the protected foundation launcher.

### Risks and assumptions

- Meta supports OpenXR1.0-1.1/WindowsD3D12; exact NVIDIA/Meta extension negotiation and actual stereo compositor output still require runtime QA. No certification or device-performance claim. Native CUA is disabled; CLI can record compositor but lacks a documented absolute head motion command. Owner manual supported keyboard/mouse movement may be required after rendering is established; this does not block earlier implementation/smoke but required unexecuted motion blocks overallPASS. Async teardown and owned child absence must actually pass naturally.

### Required automated tests

- Freeze before implementation: tests.test_meta_xr_simulator.MetaXRSimulatorTests methods test_launcher_reuses_protected_xr_prefix; test_child_environment_isolation; test_dry_run_and_missing_runtime_fail_closed; test_helper_reuse_without_streaming_activation; test_transient_profile_settings_and_native_readbacks; test_native_calibration_and_driver_isolation; test_loss_stage_stop_and_reenable; test_teardown_ownership_and_startup_failure. Design-r1 specifies meaningful cases. Six file existence/config obligations and trusted path_unchanged/baseline/Task2 snapshot checks supplement these. Root owns approved anchor and external canonical digest; Research does not freeze candidate-controlled authority. Preserve all four normal release-blocking commands.

### Required Omniverse/runtime tests

- Independent staged QA after PRE_QA_READY: native Meta/system runtime identity, actual negotiated API/graphics/extensions, source stage, display/output/resolutions; safe stop/restore/natural Kit and owned-child cleanup. Then correlate both Kit hmdLeft/right color images with observed Meta projection-layer/two-view provenance and bounded10s compositor MP4 (no assumption its layout is stereo). Observe head rotation/translation with ego/source isolation and actual PhysX driver-follow via existing local lifecycle; desktop-after, callback/settings cleanup and source disk/serialized snapshots before/during/after required. Failed/unexecuted output or motion is never metadata-onlyPASS.

### Edge cases

- Missing/invalid runtime/role/units/source/head, external active XR, duplicate activation, tracking/output/session loss, stage close, local STOP/RESET, second epoch/re-enable, activation failure, shutdown timeout, external settings edits, absent prior keys, preexisting Meta frontend and exact owned-process cleanup. Do not queue color capture while native outputFalse or kill preexisting processes.

### Research handoff

`RECOMMEND_DESIGN_REVIEW` - bounded additive native integration is supported for implementation and initial QA; actual rendering/motion/cleanup remain acceptance tests. No change to Task2 verdict/history or retry count.

### Repair1 research append — public settings resolution

Initial QA0 failure remains API_ASSUMPTION_ERROR: pre-activation native True/bool and raw transientNone were observed, but rejected value/immediate post-set readback/location were missing. Concrete source difference: Task3 launcher omits startup `--/xr/persistence/enabled=false`, unlike installed NVIDIA OpenXR test argv and preserved Task2 launcher; late adapter CarbFalse is not proof native resolution changed. Python profile persistence prefix is separately cached, while XRSettings getters delegate native; no native-cache cause asserted. Existing test mock assumes direct transient token mapping and must later distinguish actual native types/locations.

Root-approved diagnostic plan [repair1-settings-resolution-plan.md](../../qa/evidence/TASK-0028/research/repair1-settings-resolution-plan.md), SHA `e9196e308bf9c4a96feec358a24dae0330d9e955430f2970d3dd73acd34f4a5c`: public token tuple `(setting,profile)` plus get_setting/get_default_setting/get_setting_location/get_default_setting_location; two synchronous main-thread snapshots before production start and in catch/return before async cleanup. No QA writes, interception, substitute getter, activation fallback, additional native instance, private API or production edit. Exact boolFalse gate retained. Same repair1/3; original105/anchor/digest and six-file scope unchanged. Research handoff `RECOMMEND_DESIGN_REVIEW` for this bounded diagnostic; final corrective r2 awaits actual public evidence and re-invocation. No native launch or settings calls by Research.

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** xr-task-03-r1-meta-system-openxr
**Acceptance criteria frozen:** YES

Approve Research design-r1.md SHA fbe55387592554d6843778cc621ffbabf6c3914a256e4596a10738e7a4c30b1a and the six additive source files. Root adds the ninth deterministic test test_task2_entry_preservation: verify the root-owned snapshot raw SHA against preservation_authority.json (independently pinned in the frozen anchor), then all896 Task2 source/evidence/manifest rows. Implementation cannot modify either preservation artifact or the trusted anchor. Existing owner Meta frontend PID3308 is reused and must remain open; no app launch/quit replaces it, no registry activation/deactivation. Child-only XR_RUNTIME_JSON/Hubdisabled and transient system/OpenXR/opaque configuration approved; renderer/GPU/runtime baseline and all Task2 sources unchanged. QA preparation acceptance_method.md is the reviewed method, with initial native session bounded50s and unique10s compositor recording after displayTrue. Actual visible both-eye scene output is required; later head movement needs supported owner UI input if no approved public setter exists. No new exception/private API/framework/device manager. Existing approved baseline exception applicability must be independently verified, never broadened. Implementation then frozen PreQA then independent initial QA; at most3 Task3 repairs, initial QA counted0.

## 9. Implementation record

**Implementation Agent status:** READY_FOR_PRE_QA

### Files changed

- `app_exts/llmpda.xr.meta_simulator/config/extension.toml` (new)
- `app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/__init__.py` (new)
- `app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py` (new)
- `tools/launch_meta_xr_simulator.py` (new)
- `tests/test_meta_xr_simulator.py` (new)
- `docs/XR_META_SIMULATOR.md` (new)
- This section9 and new `docs/qa/evidence/TASK-0028/implementation/` records only. Exact six-source hashes: `source_checkpoint.json`. All896 Task2 snapshot entries remain byte-identical; no existing production/Task2/USD/scientific/governance/vendor/QA-rule edits. Entry tracked `.gitignore` diff remains unchanged.

### Implementation summary

Approved r1 implemented: protected foundation XR argv reused, explicit off/default viewing, child-only validated Meta XR_RUNTIME_JSON and Hubdisabled, no frontend/global activation. New core/OpenXR-only IExt owns three subscriptions, rollback, 19 transient settings with detached native normalized readbacks, public system/OpenXR/false-override checks before enable. Pinned pure Task2 helper privately file-spec loaded without package activation or bytecode writes in Task2. Exact existing ego.camera calibrated only with actual display/session/valid finite head; no per-frame recenter/world/trial authority. Loss/stage/STOP disables; fresh explicit start required.

Disable is bounded300updates/30seconds; inactive precedes owned-anchor detach and compare-before-restore. Concurrent stop/shutdown share a task. Failed teardown releases callbacks and retains explicit owned-state singleton guard, blocking duplicate startup until explicit stop retry proves cleanup. Task cancellation before coroutine entry is reported. Read-only get_active_instance()/get_status() expose detached ownership/calibration/failure state for independent QA; async shutdown scheduling is not a completion claim.

### Tests added/updated

- Nine exact `MetaXRSimulatorTests` methods: launcher prefix, child environment, dry-run/invalid inputs, pure helper reuse, transient/native getters, calibration/source isolation, loss/reenable, teardown/rollback, root-authority896-file preservation. Meaningful mocked cases include []->None native normalization, mutable prior/readback copies, external arrays, pending disable retention, exact-false disagreement with zero enables, no output/session/head calibration, one anchor, identity/units/stage/STOP loss, partial startup/native activation, timeout/detach/disable/cancellation failures, ownership guard and explicit cleanup retry. Mocks are not native stereo evidence.

### Commands executed

- Python3.12.4 explicit path `C:/Users/Dhru/AppData/Local/Programs/Python/Python312/python.exe`; all final commands exit0.
- `tools/validate_project.py`: PASS (42modules/8scenarios/5conditions/v0.8.0).
- `tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: PASS using documented USDA text fallback.
- `-m unittest discover -s tests -v`: PASS366tests.
- `tools/build_extension.py`: PASS; baseline ZIP SHA256 `584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4`.
- `-m unittest discover -s tests -p test_meta_xr_simulator.py -v`: PASS9tests.
- New Task3 launcher default/opt-in dry runs and protected foundation desktop/XR dry runs against existing release: PASS, no process launched.
- Four-source Python syntax compilation without native imports, exact TOML checks, all896-file raw hashes and tracked-diff checkpoint: PASS. New raw logs/checkpoint/concise details in `docs/qa/evidence/TASK-0028/implementation/README.md`.

Record concise commands/results here; keep raw logs and machine-generated reuse/checkpoint evidence in the
task's QA evidence location.

### Deviations / blockers

None. Existing owner Meta PID3308 not queried/launched/closed; no Kit/Meta/runtime/browser execution, installation, activation, registry/environment persistence, staging/commit/push/merge. Native negotiation/stereo/head/driver-follow/loaded-source/natural-exit/desktop acceptance remain NOT_EXECUTED and QA-owned. Expected external canonical anchor SHA256 supplied independently remains literal `31c304d94d52246ef13abed05c86aa142b6760e3ce6b8ed70b8515ee383b0cc7`; Implementation never edited/regenerated anchor/authority/obligations or ran the frozen gate.

### Implementation handoff

`READY_FOR_PRE_QA: YES` — Orchestrator runs fresh frozen105-obligation gate before independent initial QA. `READY_FOR_QA: NO` until trusted gate passes; no independent acceptance claim.

### Repair1 r2 Implementation append — READY_FOR_PRE_QA

Same counted repair1/3, approved section18 and Research read-only SHA256 `1fbd9c97c4e8673e010d26390f107d4745e6c37a8f37e67fad9019c4ac2e90d6` verified. Original implementation/QA0/diagnostic findings retained. Exact source delta: only `tools/launch_meta_xr_simulator.py`, Task3 adapter `extension.py`, `tests/test_meta_xr_simulator.py`, `docs/XR_META_SIMULATOR.md`. Config/init unchanged. Before/after six-source hashes, exact four-file delta and new raw logs are in `docs/qa/evidence/TASK-0028/implementation/repair_1/source_checkpoint.json` and `README.md`.

Launcher adds exactly one supported child startup persistenceFalse flag. Adapter requires raw boolFalse before native singletons/profile; validates every public native location against fixed exact token-specific transient paths before control writes. Runtime only `/xr/system/openxr/runtime`; fixed VR keys only `/xr/<key>` or `/xr/profile/vr/<key>`. GUI verified `profile/gui/layers` tuple; original raw scale/value path unchanged with no invented token. Unsafe/malformed/type/collision paths reject without writes; no native setter/fallback/default/persistent/legacy writes. Actual mapped raw paths/readback types owned/logged before enable; strict native runtime/system, display/OpenXR and three boolFalse overrides retained. Restoration uses originally owned actual paths, preserving normalization, detached prior/readback copies and external owners. Original19values/3callbacks/calibration/native-inactive-anchor/lifecycle/source/helper protection unchanged.

Same nine frozen test bodies strengthened for independent flat/profile native mappings, startup fault zero acquisitions, all-location-before-write ordering, exact GUI/no scale token, every token's path/type/collision faults, strict native mismatches with zero enable, exact actual-location partial-failure restore and mapping changes during cleanup. Relevant targeted9 PASS; full discovery366 PASS. Project validator PASS42modules/8scenarios/5conditions; USD validator PASS text fallback; baseline build PASS same SHA256 `584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4`. New default/opt-in and protected foundation desktop/XR dry runs PASS; exactly one startupFalse each new argv. Four-Python syntax/unchanged TOML/exact delta/all896 Task2 hashes PASS. All final checks exit0 using explicit Python3.12.4, separate repair1 evidence only.

No DESIGN_BLOCKER/deviation or native launch/query/install/stage/commit/registry/source/vendor/governance/QA-rule changes. Owner Meta not touched. Native startup resolution/stereo/head/driver/source/natural cleanup/desktop acceptance remains QA-owned and NOT_EXECUTED by Implementation. Original frozen105/tuple/read-only anchor unchanged; independent expected canonical digest remains literal `31c304d94d52246ef13abed05c86aa142b6760e3ce6b8ed70b8515ee383b0cc7`, no gate generated/run by Implementation. `READY_FOR_PRE_QA: YES`; Root must run fresh original frozen gate before independent repaired-candidate QA. No additional counter increment.

## 10. QA record

**QA Agent status:** COMPLETE — initial QA FAIL  
**QA cycle:** 0  
**Overall verdict:** FAIL

Append a new QA-cycle subsection for each rerun. Preserve prior cycles and their evidence.

### Automated/offline validation

- ...

### Omniverse/runtime environment

- application/build: ...
- scene: `scenes/highway_v4_physics.usda`
- runtime test status: `PENDING | EXECUTED | NOT_EXECUTED`

### Regression tests

- ...

### Feature tests

- ...

### Edge/adversarial tests

- ...

### Evidence/logs

- Full raw logs/evidence path on disk: ...
- Concise handoff excerpt/run ID: ...

### Failure details

If PASS: `None`.

### Failure classification recommendation

`NONE | DESIGN_ERROR | API_ASSUMPTION_ERROR | IMPLEMENTATION_ERROR | REGRESSION_ERROR | TEST_ERROR | ENVIRONMENT_ERROR | FLAKY_BEHAVIOR | UNKNOWN`

### QA preparation only — native Meta acceptance method

No independent QA cycle or verdict has started; overall verdict remains PENDING and initial failure count remains 0. Preparation evidence: `docs/qa/evidence/TASK-0028/qa_preparation/acceptance_method.md` and `capabilities.json`. QA read only documents, static vendor metadata, the installed official CLI hash, and local recording/input help (exit 0); no validators/build/runtime/browser/live CLI query or settings mutation was executed.

Proposed proof combines actual Meta compositor recording/runtime/layer association with Kit `hmdLeft`/`hmdRight` color images, then actual supported head rotation/translation and real PhysX driver-follow observations, source preservation, settings/callback/process cleanup and desktop-after. The installed CLI provides bounded compositor MP4 recording but no direct head-pose setter in its input help. Researcher-operated Meta Input bindings remain necessary unless an exact public alternative is approved; native computer automation is disabled. Actual runtime/compositor/stereo/head-input capabilities remain NOT_EXECUTED. Fresh reviewed Implementation and frozen Task3 PRE_QA_READY with independently supplied anchor authority are required before launch. Final controls, numerical tolerances and reuse/invalidation mapping must be frozen through the normal design process; this preparation does not weaken any acceptance criterion.

### Initial independent QA0 — FAIL / API_ASSUMPTION_ERROR

Tier1 PASS: independent literal external-anchor canonical SHA/approval tuple and all 105 obligations verified; application/project/USD validators, 366 units, byte-identical two builds and four old/new dry runs passed. Initial/final checks match all 1,273 preserved rows and six candidate hashes, with branch/HEAD and Task2 ref unchanged.

First Tier2 failure at 2026-10-03T05:08:53Z: production `start_viewing()` rejects native `matteObject/overrideStage` exact-false readback (`extension.py:175`) before enabling VR. Run `20261003T050835541567Z-c4ea45c938f64aa6969ffc4fe5f0fea4`, Kit23464. Prior native value was True/bool; raw transient Carb prior value was None. Rejected return/immediate post-set value/resolution location are NOT_CAPTURED; no inferred value or established cache/path cause. Route recommendation Research for exact public native setting resolution while retaining the strict source-prevention guard; QA did not repair production.

Narrow failed-activation cleanup/source checks pass: settings19 restored, candidate callbacks3→0/singleton released, QA2→0, native inactive, source canonical/edit-target/authored ego-camera and disk/UsdUtils closure unchanged, stage closed. Kit natural code1 reflects failed QA, not zero-exit PASS. Delayed exact identity check34 finds no owned processes/endpoints; owner Meta3308 remains open and registry unchanged. One preserved error line reports the production exception; no log exception or waiver applied. All later color/stereo/head/driver/desktop/edge acceptance NOT_EXECUTED under strict tier stop. Initial QA consumes no repair cycle.

Signed independent QA `/root/qa`: readable report `docs/qa/evidence/TASK-0028/qa_cycle_0/qa_report.md`, machine verdict `qa_verdict.json`, full raw evidence `qa_cycle_0/native_smoke/20261003T050835541567Z-c4ea45c938f64aa6969ffc4fe5f0fea4/`. No further launch before approved routing.

### Repair1 unchanged-candidate diagnostic — collection PASS only

Signed independent QA `/root/qa`: new evidence `docs/qa/evidence/TASK-0028/qa_repair_1/investigation/diagnostic_report.md` and `diagnostic_summary.json`. This is not a repaired-candidate QA verdict or new cycle. Same production rejection reproduced; initial QA0 FAIL remains unchanged.

Run `20261003T052509329131Z-37e6e05bc9a94bec8d5a1fd035dcb464` / Kit25948 captured exactly five public setting tokens in two synchronous before/catch snapshots. All three native overrides were True/bool at `/persistent/xr/<override>` before and after; defaults/raw at `/defaults/xr/<override>` also True/bool. Candidate `/xr/profile/vr/<override>` raw changed None→False/bool. Late persistence changed True→False/bool, while AFTER Python prefix was `/xr/profile/vr/`. Native runtime location `/persistent/xr/system/openxr/runtime` and display `/persistent/xr/system/display` retained system/str and OpenXR/str respectively; corresponding candidate raw writes matched those strings. BEFORE profile constructor/prefix intentionally NOT_EXECUTED per approved observer-order amendment. No native cache mechanism or startup-fix success inferred, no setter/monkeypatch/private API/capture.

Original105 trust gate reverified, all1,273 protected rows +six candidate hashes +37 QA0 artifacts immutable. Failed-activation source/UsdUtils/settings19/candidate3→0/QA2→0 cleanup checks pass; natural Kit code1 preserved as failure-driven, no zero-exit acceptance claim. All30 observed owned birth identities/endpoints absent after delayed check, no force; owner Meta3308 and registry preserved. Coordination draft SHA mismatch retained as uncounted preflight TEST_ERROR and resolved to exact approved plan before launch. Later native/color/head/driver/desktop/edges remain NOT_EXECUTED. Return concrete native-versus-candidate path evidence to Research; no additional launch or production repair by QA.

### Repair1 r2 QA acceptance preparation — no execution

Preparation-only `qa_repair_1/acceptance_preparation.md` and independent `acceptance_collector.py` propose typed public before/synchronous-after observations of seventeen native setting tokens plus fixed persistence/scale paths, exact transient-location allowlists/uniqueness, actual nineteen-path ownership/restore comparisons and no early profile instantiation. Old QA0 and investigation are preserved. Affected launcher/adapter/test and native activation/output/source/cleanup evidence is invalidated for fresh r2 acceptance; unchanged-input prior facts remain provenance only. All original stereo/head/driver/desktop/edge gates and default visible bounds remain required. No gate/test/native/browser/live API execution during preparation; await reviewed Implementation and fresh Root PRE_QA_READY/independent anchor authority. No new QA verdict or cycle count.

### Independent repair1 r2 acceptance QA — FAIL

Signed Independent Omniverse QA Agent `/root/qa`: `docs/qa/evidence/TASK-0028/qa_repair_1/acceptance/qa_verdict.json`
and `qa_report.md`. Fresh independent trusted-anchor Pre-QA105/105 and Tier1 validators/full366 units/deterministic
build/old-new dry runs PASS. First actual failure **Tier2 `source_immutable_active_0`, API_ASSUMPTION_ERROR** in run
`20261003T055821050308Z-5fff2eeaf49b40e48ced93cfbd390cda`, Kit22956. Paused loaded research root clears DriverCamera
`float exposure:iso = 100` to `float exposure:iso`; exact serialized before/active/after-disable facts and diff
retained. Edit target/root/authored ego-camera transforms remain equal; source disk preservation does not waive
this loaded-source mutation. Exact writer/public prevention mechanism remains unresolved for Research.

Startup persistence False/bool, nineteen independent public transient targets and nineteen typed synchronous
post-set ownership readbacks PASS; native system/OpenXR and three prevention flags exactFalse PASS. Post-enable
GUI returned to original controllers/tooltips list, retained as a native delta rather than false ownership failure.
Earlier attempt `20261003T055529812191Z-a33dd2d5bc10468bb73a1a10e06d52b1` preserved as QA TEST_ERROR (wrong ownership
observation instant plus WinError5 evidence replacement), corrected only in task-local tooling and uncounted.

Ordinary stop requested; repeated source assertion short-circuited later cleanup observations. Native inactivity
before restoration, actual19 restoration and candidate3→0 callback release are **NOT_CAPTURED**, not PASS. QA2→0
observed; Kit naturally exited code1. Delayed exact birth/executable proofs show31 corrected-run and30 first-attempt
owned identities absent/endpoints0, no forced cleanup; owner Meta3308 and registry preserved. All1,273 protected
rows, six reviewed candidate hashes,68 earlier QA0/investigation artifacts and11 first-attempt artifacts match;
branch/HEAD/Task2 ref unchanged. Two raw Error lines are the source assertions; no new waiver or suppression.

Captures/Meta live queries/compositor proof, head isolation, genuine PhysX driver carry, desktop-after and Tier4
NOT_EXECUTED under strict tier stop. No relaunch or production repair. Recommend Research route for a supported
public source-prevention mechanism, preserving exact source invariant; root owns routing and counter1/3.

### Repair2 QA cleanup collection preparation — no execution

New `qa_repair_2/preparation/cleanup_collection_plan.md`, `cleanup_collector.py` and `evidence_writer.py`
prepare independent cleanup observations. Repeated source FAIL remains blocking but cannot short-circuit
collection of native inactivity, nineteen actual target restoration, ownership, source/disk/UsdUtils and safely
gated callback/stage-close observations. Each predicate/error is explicit; first runtime failure remains intact.
Missing native inactivity/ownership blocks unsafe release rather than becoming inferred PASS. Proposed finite
WinError5-only evidence retries retain counts/durations; public nineteen-return observer restores prior profiler
before teardown. No old evidence, production, vendor, source, gates, exceptions or accepted obligations changed.
No native/browser/gate/test/acceptance execution; await Root reviewed design/Implementation/fresh trust gate.
Current root-counted repair2/3; QA preparation consumes no additional project cycle.

### Repair2 passive ISO investigation — collection complete, acceptance unchanged

Signed QA evidence in `qa_repair_2/investigation/diagnostic_report.md`, `diagnostic_summary.json` and
`iso_public_observations.json`. One approved unchanged-candidate diagnostic run
`20261003T061752178306Z-c1810fb1ad7e4a27ad2136426c782388` / Kit7464; no acceptance/new cycle. Root spec stays present
but authored ISO100 default is removed; composed ISO and sampled filmIso remain100.0/float before/loss/after.
Seven approved controls unchanged: ignoreSyncFalse, clearSamplesTrue, restoreFromMetadataFalse,
saveUsdAttributesTrue, useUsdAttributesTrue, useFabricAttributesTrue (bools). Exact USD default-change notice,
one filmIso CHANGED delivery0.109s later, observer-only Python stacks retained; no exposed writer or causality claim.
Loaded root canonical failure persists after ordinary stop; no USD repair/save or control experiment.

Independent cleanup observes native inactive, actual19 targets restored, ownership clean, candidate3→0/singleton
and profiler restored, diagnostic2→0, QA2→0, stage closed and frozen disk/UsdUtils membership preserved. A pending
Task JSON serialization TEST_ERROR affected the source-after-disable check; exact phase source JSON/diff survived,
and later checks continued. Used helper/error are preserved; new detached-awaitable metadata correction is syntax
checked only, without native rerun. Original source FAIL and repair1 NOT_CAPTURED fields remain immutable.
Natural Kit code1 and31 exact owned identities/endpoints absent, no force; owner Meta3308/registry preserved.
All1,279 protected/candidate rows and133 prior QA files match. No capture/Meta live query/head/driver/desktop/edge
execution or renderer PASS. Task acceptance remains FAIL; return supported-prevention boundary to Research within
root-counted repair2/3, no further launch.

## 11. Orchestrator routing decision

**Route:** STOPPED_OWNER_DECISION_REQUIRED / HUMAN_REVIEW_REQUIRED. Supported source-prevention correction unestablished; currentrepair2 investigation ended at protected renderer/version boundary. Counter2/3; third unused; breakerOPEN (not cap-tripped). QA faults uncounted.

**QA-triggered repair/retry cycles used:** 2 / 3

**Retry circuit breaker:** OPEN

Reason/evidence:

...

Count the initial QA failure as zero. Increment once when dispatching the first specialist for each
QA-triggered rework; all Research/Implementation/QA handoffs within that rework are one cycle. If cycle 3
also ends in QA FAIL, set status to `HUMAN_REVIEW_REQUIRED`, set the breaker to `TRIPPED`, stop automatic
specialist dispatches, and wait for researcher direction.

## 12. Researcher handoff

**Ready for researcher:** NO

Release-candidate artifact:

...

Manual acceptance steps:

1. ...

## 13. Researcher decision

`PENDING | USER_ACCEPTED | USER_REJECTED`

Notes:

...

## 14. Initial QA dispatch / independent authority

Root reviewed the approved six-file implementation and cleanup-failure guard. Required Implementation validator/USD validator/366units/build/targeted9/syntax/foundation+newlauncher dryruns passed; actual native acceptance is still pending. Root independently verified1273 rows=896Task2+74protected+303unrelated, no mismatch, branchcodex/xr-task-03-meta-xr-simulator/HEAD663bc46017d6ddff83acb283a8615e2e9c90b546 and Task2 branch reference unchanged. No commit/push/merge/tag.

Fresh frozen gate result PRE_QA_READY105/105/no failedIDs at orchestrator/pre_qa_initial.json. Independent expected canonical digest supplied literally31c304d94d52246ef13abed05c86aa142b6760e3ce6b8ed70b8515ee383b0cc7, matching original Task3 tuple and approved read-only external anchor. Root source_review_before_initial_qa.json records independent source scope and preservation. Delegate independent initialQA0, not repair1; counter0/3OPEN.

Follow approved Research r1/qa_preparation acceptance_method.md and orchestrator/runtime_qa_bounds_r1.md. Preserve default visible/native application behavior; no --no-window/headless/render/backend/Eco override or baseline/vendor patch. Reuse ownerMeta3308; no activation/globalregistry/frontendquit. Initial native activebound50s after actual activation request, safe natural teardown; publicMeta CLIstatus/info/layer association and unique10s compositor recording plus true per-eye color only if displayTrue. Missing APIs/errors/timing violations remain honest failures, not alternate private probes or waived gates. Later head/driver/desktop/edge/regression acceptance remains required; metadata/counts/session alone never prove scene rendering. QA may correct its own task-local TEST_ERROR without production/gate edits, preserving attempts/errors. Task2 files/history are immutable.
## 15. Researcher clarification: QA probing faults

Researcher instruction: "do not trip the cycle if its a qa fault in probing". QA-owned collector/probe TEST_ERROR corrections preserve failed attempts and remain QA-owned; they do not consume a Task3 implementation repair/retry cycle or trip the breaker. Root must establish production versus probe fault classification from exact evidence before specialist repair dispatch. Initial QA is still cycle0; Task3 repair counter remains0/3 OPEN at this clarification. No Task2 history/counter is changed.

## 16. Initial QA FAIL and counted repair cycle1 dispatch

Root accepts signed independent qa_cycle_0/qa_verdict.json FAIL, API_ASSUMPTION_ERROR, first failure at2026-10-03T05:08:53.230653Z in production start_viewing extension.py175: Native stage override is not exactly false: matteObject/overrideStage. Native pre-activation getter True/bool and transient raw key None were observed; actual rejected return/immediate post-set raw value/resolution path were NOT_CAPTURED and must not be invented. No QA settings writes or replacement getter. Initial QA remains cycle0. Narrow restoration/source/process checks passed; actual Meta binding/render/head/driver/desktop checks remain NOT_EXECUTED.

First specialist rework dispatch to Research starts Task3 automatic repair1/3, breakerOPEN. Investigate exact supported public native setting/token/persistence resolution, retaining exact-false source safety check. Scope remains approved six additive files; no vendor/source USD/protected/task2/governance/baseline changes. Research -> design approval -> Implementation -> fresh frozen105 PreQA -> independent QA is one repair cycle. Anchor/digest/obligations remain frozen. QA-only probing fault corrections remain uncounted per researcher instruction and must preserve all attempts; this counted dispatch addresses the established production guard exception, not the collector's missing-value evidence gap. Preserve independent cycle0 and all Task2 history exactly.

## 17. Repair1 bounded public diagnostic approval

APPROVED Research diagnostic plan SHA e9196e308bf9c4a96feec358a24dae0330d9e955430f2970d3dd73acd34f4a5c. Same unchanged six-file candidate/source checkpoint and original frozen105 anchor authority; no production correction approved yet. Initial failed collector omitted synchronous native/raw resolution capture. QA may add a NEW qa_repair_1/investigation collector retaining immutable QA0, capture exactly five public tokens in two synchronous main-thread before/after-or-catch snapshots, no monkeypatch/write/native setter/flag/vendor/registry changes. Actual location/default-location strings and native/raw values/types retained, unsupported getters explicit errors without substitute. Existing launch/native50s/teardown300updates30s/natural-exit30s bounds remain. Production start once; unexpected success stopped immediately, no captures/render PASS claim. Verify source/19settings/callback/process/frontend restoration. This is evidence collection inside already-counted repair1, not a new QA verdict/retry or cycle increment. QA-owned collector corrections remain uncounted; only production diagnosis goes through Research-approved Implementation then frozen PreQA/independent QA. Startup persistenceFalse is a supported narrow hypothesis pending this data; exact-false safety gate unchanged.

Diagnostic preflight preservation note: QA detected transient plan SHA b7d7f50abf18672b439fd272246d4a9621a0f71b16de994a9a040e3fd2afa0a5 before any launch; concurrent Research draft appendix had changed the handoff. Research restored the exact approved e9196... before proceeding; Root reread and independently rehashed to approved e9196e308bf9c4a96feec358a24dae0330d9e955430f2970d3dd73acd34f4a5c and marked that plan read-only. QA preserves rejected preflight and Research preserves draft in a new artifact. No production action, gate relaxation, new native attempt, or repair-cycle increment occurred. Only exact approved diagnostic may proceed.

Approved diagnostic observer-order correction: QA identified that public XRProfile construction caches persistence_prefix. BEFORE snapshot must NOT call core.get_profile('vr'), because that could instantiate/cache a profile before production sets persistenceFalse and alter the reproduction. Mark BEFORE profile prefix NOT_EXECUTED with exact installed-wrapper provenance; capture it only synchronously AFTER production already requested that profile. All five native setting/default/location and bounded raw snapshots remain approved; no cache/private inspection or setters. This prevents a QA-induced fault, preserves method uncertainty, and consumes no additional repair cycle. Original approved diagnostic plan stays read-only; this append is the exact scoped amendment.

## 18. Repair1 corrective design approval and Implementation dispatch

APPROVED Research repair1-design-r2.md SHA1fbd9c97c4e8673e010d26390f107d4745e6c37a8f37e67fad9019c4ac2e90d6, independently read/hashed and marked read-only. Diagnostic actual native persistent-flat paths differ from candidate transient-profile writes; existing string/tuple syntax is supported. StartupFalse is publicly supported NVIDIA test configuration, and public native-location resolution supplies authority for exact transient writes. No private cache explanation or render-success inference.

Implementation delta limited to four of original six files: launcher, extension, existing tests, Task3 developer doc. Add exactly one child startup /xr/persistence/enabled=false flag; require startup boolFalse before native singleton/profile acquisition. Preflight ALL fixed native setting locations against exact per-token transient /xr/<key> or /xr/profile/vr/<key> whitelist (runtime only /xr/system/openxr/runtime); reject persistent/default/stage/user/other-profile/malformed/type/collision paths before control writes. GUI uses verified profile/gui/layers token; fixed original scale/value raw transient path retained without an undocumented native token claim. No native setter fallback; existing owned raw setter and actual stored-value tracking only. Retain strict native runtime/system, display/OpenXR and all3 override boolFalse readbacks BEFORE enable, source/view/lifecycle/19setting/3callback/cleanup/external-edit safety and pure pinned Task2 helper. Strengthen original nine tests for independent native mapping, scope/type faults and exact actual-location restore. Config/init unchanged.

Same repair1/3, no extra increment. Original frozen105 obligations/anchor/approval tuple/independent canonical digest remain unchanged; no gate weakened. After Implementation readiness Root runs fresh frozen gate then QA failures-first and required NOT_EXECUTED checks. Actual startup native resolution and visible Meta stereo remain unproven until independent QA. Preserve initialQA0, diagnostic and every Task2 file/history. No vendor/source/USD/governance/baseline/registry/render flag edits.
Research r2 handoff recording by Orchestrator: Research completed read-only repair1-design-r2.md, exactSHA1fbd9c97c4e8673e010d26390f107d4745e6c37a8f37e67fad9019c4ac2e90d6, recommended designreview. Automatic approval review rejected two Research-owned manifest append attempts as outside permitted research section7 (first used section8 insertion context; narrower section7 context also rejected). No Research manifest edit was applied. Root records the complete handoff here under Orchestrator manifest authority; the concrete design has been independently reviewed/approved in section18, Implementation dispatched. This documentation approval-review limitation does not invalidate design evidence, consume a cycle or require owner action. Earlier Research section7 remains preserved and the exact r2 artifact supplies all findings.

## 19. Repair1 fresh PreQA and independent QA dispatch

Implementation READY_FOR_PRE_QA r2: four authorized source deltas, config/init unchanged; all366units/original9targeted/project+USD validators/build/syntax/default+opt-in/foundationdryruns PASS, deterministic baseline ZIP unchanged. Root reviewed repaired adapter/startup/nativepath safety and approved acceptance_preparation.md independent19-target/17native-token collector. Root independently verified1273 protected rows unchanged, six expected source hashes matched, exactlyfour approved candidate files differ fromr1; corrected root source_review records an earlier summary that accidentally included candidate rows as protected, with original metadata preserved. No protected mismatch.

Fresh frozen root gate PRE_QA_READY105/105/no failedIDs at orchestrator/pre_qa_repair_1.json. Original externally held canonical SHA31c304d94d52246ef13abed05c86aa142b6760e3ce6b8ed70b8515ee383b0cc7 and exact original tuple remain unchanged, no authority weakening. Read-only Git confirms branchcodex/xr-task-03-meta-xr-simulator, HEAD and preserved Task2 ref both663bc46017d6ddff83acb283a8615e2e9c90b546. No commits/push/merge/tag.

Delegate independent repair1 QA with root-verified six-file hashes from repair_1_source_review.json (Implementation source_checkpoint matches). Failures-first fresh Tier1, then bounded native smoke on r2, all remaining required NOT_EXECUTED task acceptance/regression/edge checks only if prior tiers pass. Source/runtime/settings/callback/process/default bounds and actual both-eye color+Meta delivery unchanged. QA probing faults selfcorrect/preserve and do not consume project cycle per owner; established production failures route root. One repair1 chain, counter1/3OPEN, no new increment. Ready-for-researcher remainsNO pending independentPASS.
## 20. Repair1 QA-owned collector correction, uncounted

Acceptance attempt run20261003T055529812191Z-a33dd2d5bc10468bb73a1a10e06d52b1/Kit13916: actual startupFalse and19 native transient location/prevention checks passed. QA's post-enable equality assertion incorrectly assumed no native changes after _set captured actual stored ownership; native GUI value had returned to original controllers/tooltips. This alone does not establish production defect. Concurrent evidence atomic replacement WinError5 is retained as QA-owned collection fault. QA verified30 owned birth identities/endpoints gone, ownerMeta3308/registry preserved, natural code1 retained. No extra project repair cycle or verdict inferred.

Root approves bounded QA-only synchronous Python return observation of candidate-owned _set using public Python tracing/profiling to capture19 actual readbacks at that return, compare with public detached get_status ownership, and retain later native GUI delta separately. No production/native method replacement, settings writes, private vendor/cache probe, or callback interception. Scope only new QA artifacts; preserve prior thread profiler/trace, restore exactly in finally before native teardown, and include QA observer release evidence. Limit observation to19 project returns and one activation; no general runtime tracing or payload capture. Original source/render/native false/19restoration gates remain. Alternative sufficient public pre-enable evidence may be used only if it proves exact timing/typedreadbacks without the false post-enable invariant. Evidence atomic replacement retry bounded to transient WinError5 with finite attempts/duration, preserving original error/attempts; no silent sample fabrication or success after exhausted errors. After source/candidate/cleanup verification, same approved candidate/method bounded smoke may rerun within repair1. Any actual source/application/native/restore defect still fails tier normally. Counter remains1/3OPEN; owner instruction excludes probe faults from breaker accounting.

## 21. Repair1 actual QA FAIL and counted repair2 Research dispatch

Root accepts signed independent repair1/acceptance/qa_verdict.json and qa_report.md FAIL/API_ASSUMPTION_ERROR, source_immutable_active_0. Exact run20261003T055821050308Z-5fff2eeaf49b40e48ced93cfbd390cda/Kit22956: paused authored DriverCamera exposure:iso100 cleared with same source/edit target/ego-camera transforms; canonicalSHA2ca7aae65e103ce7dd6f5fc0a5835e6c4ae099c1c34e7e94351e7070addaa573->0d3fa1388e08fdd76521bc260e7cd75a725d827b757f9001d05ba395c1902b1d. Actual writer unresolved; activation correlation is not provenance. Runtime log identifiesMeta XR Simulator207.0.0/API1.1.53/sessionready, but actual stereo remainedNOT_EXECUTED. Native startupFalse/19actualtransientpaths/3overrideFalse and synchronous19ownership readbacks passed. SourceDISK/protected/task2/earlierQA preserved; loaded source mutation remains a real gate failure. Cleanup source assertion masked laternativeinactive/19restore/candidaterelease observations: NOT_CAPTURED, notPASS; QA2->0/processtree31gone/frontendpreserved verified narrowly.

QA collector equality/WinError5 errors preserved separately as TEST_ERROR with no projectcycle cost. This dispatch addresses actual source authoring, not those probing faults. Research dispatch begins Task3 repair2/3 exactlyonce, breakerOPEN. Investigate public supported XR/renderer/source-prevention configuration and exact cameraISO writer; no vendor patch/private ABI/Usd camera rewrite/guard relaxation/source-layer lock or edit-target redirection that would alter protected simulation without explicit design review. Scope remains currentTask3 files/protectedbaselines; may propose supportedpublic corrective design thenImplementation/freshoriginalfrozenPreQA/independentQA in samecycle2. If onlyprotected/owner/vendor decision remains, report exactblockeddecision ratherthan fabricate another repair. NoTask2history touched.

## 22. Repair2 approved bounded passive source-writer diagnostic

Root read/independentlyhashed and approves Research repair2-iso-writer-diagnostic-plan.md SHA c4ebb30fa1a405ebd8d0ec228c75ac13fb4d2218d397ad89b58a7c66556943d3, markedread-only. One unchangedr2 activation only for passiveprovenance, no production design yet and no renderacceptanceclaim. Existing native19transient targets/6sourcehashes/originalfrozen105 authority unchanged. Exactpublic Tf.Usd.ObjectsChanged filteredcameraISO notice + Carb filmIso node-change subscription,16records each/overflowcounts/24Pythonframes/sevenfixedreadonlysettings. Detachedbounded callback records, no serialization/nativewrite/await/control in callbacks; allsource/spec/composition reads on mainthread. FirstISOauthoredloss triggersordinarystopnextmainupdate; otherwisemax50sactivation. No rendererflag/control/settingswrite/USDrepair/layerlocking/edit-targetswitch/vendorpatch/privateAPI/Metaaction/capture.

Approved qa_repair_2/preparation/cleanup_collection_plan.md per-step independentcollection prevents repeatedsourceFAIL masking nativeinactive-before-restore/actual19prior/settings/callback/sourceclosure/stageclose/process results. First actualsourceFAIL remains authoritative. Diagnosticnotice+settingobservers2->0 and priorprofilermustrestore/release in finally; captureactualerrorsmissingfieldshonestly, sourceauthoringcanremainFAIL while cleanup independentlypasses/fails. PreserveallpriorQArawlogs/sourcebeforeactiveafterphase-specificdiffs and ownerMeta3308/registry/protectedTask2. Naturalprocessbounds30s/stop300update30s remain; forcecleanupneverPASS. Same repair2/3OPEN, noincrement forQAcollectorfix/diagnostic. Actualwriter/publicprevention unknown; unsupporteddebugschemaflag/sessionrouting/baselineupgrade notapproved. Research completedplanhandoff recordedhere underrootmanifestauthority afterpriorResearchsectionappendautoreviewlimitations.

Repair2 diagnostic dispatch readiness: root fresh unchanged-candidate gate PRE_QA_READY105/105/no failedIDs at orchestrator/pre_qa_repair_2_diagnostic.json, original independently supplied canonical digest31c304d94d52246ef13abed05c86aa142b6760e3ce6b8ed70b8515ee383b0cc7. QA dispatched one exact approved passive run, no new implementation or acceptance claim. Counter2/3 unchanged.

## 23. Final owner-controlled boundary / HUMAN_REVIEW_REQUIRED

Root accepts Research repair2-terminal-source-boundary.md SHA06ea223f7a4860e7b05ae426c82675d50828a747f3084959eb1cb4c01a8f7fa7 (independentlyread/hashed, read-only) NO_SUPPORTED_CORRECTION/BLOCKED_TECHNICAL_UNCERTAINTY. Root also reviewed signed QA repair2/investigation/diagnostic_report.md and diagnostic_summary.json: exactroot ISO100 authoreddefault removed, composed100.0 persists, sourcecanonicalFAIL; filmISO100 before/loss/after with event delivered0.109s later/observer-onlystacks, no identified writer/causalcontrol. Source disk/closure protected; no rendererflag experiment, camera rewrite, private/vendor patch, layerlock/edit-targetredirect, source exception or baseline upgrade authorized.

Stopautomaticwork at HUMAN_REVIEW_REQUIRED because next step needs protectedrenderer/baseline scope or NVIDIA supportedpublic contract, not an ordinaryfixableintermediateerror. Counter2/3 remains preserved: initialQA0FAIL costs0; repair1 supportedstartup/nativepath correction implemented andQAFAILsourceISO; repair2 passiveinvestigation concluded at owner/vendorboundary, NO repair2Implementation or repairedacceptanceQA; repair3 unused. BreakerOPEN, notcapTRIPPED and no thirdQAFAIL fabricated. QA-only ownership-invariant/WinError5/pendingTaskserialization errors preserved and fixed onlynewcollectors withoutcyclecost. No further specialists/probes/repair until this boundary is resolved under researcher authority.

Runtime provenance: Meta executableFileVersion207.0.0.18.123; actual runtimeMetaXRSimulator207.0.0/API1.1.53 selected by childXR_RUNTIME_JSON=D:/MetaXR/meta_openxr_simulator.json using system/OpenXR, native sessionready. Kit110.2.0+feature.342835.698af100.gl; XRCore/OpenXR109.0.0+698af100.wx64.r.cp312; schema1.0.2. Meta frontend3308 remains open and unchanged; registry/runtimebaseline preserved. Actualvisibleboth-eyecolor/Meta compositor/headrotation+translation/egoisolation/actualvehiclecarrieddriver/desktopafter/fullruntimeedges NOT_EXECUTED due strictsourcegate. Nativeidentification/sessionmetadata notrenderproof.

Latestdiagnostic cleanup narrowly verified: nativeinactive afterstop,19actualsettingsrestored, candidate3->0/singletonrelease, priorprofilerrestored, diagnostic2->0/QA2->0, stageclosed/absent, disk/UsdUtilsclosureagreement. NaturalKitexit1 reflectsactualsourcefailure; all31 exactownedbirth/executable identities/endpoints gone, noforcedcleanup. LoadedsourceauthoredISOresidue remainedFAIL beforestageclose; unsavedsourcewasnotrepaired. Earliermissingcleanupfields remainNOT_CAPTURED in theiroriginalreports; latestproofdoesnotretroactivelyrelabellthem. All366offlineunits/original9tests/validators/build/dryruns andfrozen105 PASS; these donotestablishruntimeQAapproval.

Finalrootpreservation report orchestrator/final_preservation_owner_block.json independentlymatches1273protectedrows, all6r2candidatehashes, andTask2snapshotrawSHA8bb3302b851fdd2362ba0b4b4afa755eb740d868663179236d2a2e024dfd5a02. Read-onlyGit confirms Task3branchcodex/xr-task-03-meta-xr-simulator, HEAD663bc46017d6ddff83acb283a8615e2e9c90b546 andTask2refsameunchanged. Task2evidence/source/manifest/fullrepairhistory untouched. SixadditiveTask3sourcefilespersist; repair1changedonlylauncher/adapter/test/doc, config/initunchanged. No commit/push/merge/tag orreleasecandidate; readyformanualacceptanceNO.

Smallestnextaction: obtainNVIDIA's supported Kit110.2+XR109+schema1.0.2 control/API preventing nativecameraauthoreddefaultremoval withoutsourcewrite/lock/edit-targetchange, or confirmation ofrequiredsession-routingversion. Exactlocalsupportquestion/primarysourcesareinResearchboundaryartifact; noexternalsupportcontactperformed. IfsolutionrequiresglobalrendererignoreSync/saveUsdAttributes behavior orKit110.3routing/runtimeupgrade, researchermustexplicitlyapproveprotectedscope/baseline decision beforefuturedesign/implementation; notclaimedaprovencure. ExistingfrozenAC6 remainsunchanged. Futureworkmustresumeherewithallhistorypreserved, notstartoverorautomaticallyspendunusedrepair3.