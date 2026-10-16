# TASK-0028 - XR workstream Task 3: Meta XR Simulator / Omniverse OpenXR

**Status:** USER_ACCEPTED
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
**affected_domains:** Task3-specific XR launcher/configuration/adapter, explicitly approved side-by-side Kit110.3 runtime/application migration and runtime QA.
**protected_domains:** Task2 source/evidence/manifest/history; original110.2 runtime/app rollback path, source USD, physics/scientific behavior, governance, vendor implementation and global runtime/settings. Only supported110.3 dependency resolution is approved by section24; no vendor patch or scientific behavior change.
**expected_file_scope:** Original six additive Task3 source files plus five additive Kit110.3 app/provenance/launcher/test files. Migration delta is exactly nine files under section28: four of the original six plus the five new files; config/init remain unchanged. New Task3 manifest/evidence only otherwise. Task2 pure helper reused read-only.
**known_pattern_reused:** `None`

### In scope

- Original Task3 integration plus exact section28 supported Kit110.3 migration scope, native Meta OpenXR selection/lifecycle, driver-view helper reuse and independent baseline-first/runtime/color/motion/source/cleanup/desktop evidence.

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

- [ ] AC-1 Installed Meta simulator/runtime/Kit/Spatial versions identified; supported runtime selection verified for the XR process. Historical110.2 result remains preserved; new110.3 native identity/session verification is pending.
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
**pre_qa_freeze_authority:** Orchestrator; explicit researcher additional cycle4; all prior161 obligations preserved
**pre_qa_task_revision:** `xr-task-03-desktop-routing-override4`
**pre_qa_source_commit:** `663bc46017d6ddff83acb283a8615e2e9c90b546`
**pre_qa_researcher_approval_reference:** `2026-10-04-researcher-approved-xr-task3-extra-cycle-4`
**pre_qa_obligation_digest:** `d60a3c6641fb51aaf3b2556815bbff34840ee1c11cb82fd4d457baa6048b7c47`

Approved read-only anchor path: `C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3/xr-task-03-desktop-routing-override4-preqa-anchor.json`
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
    },
    {
      "requirement_id": "XR3-1103-FILE-1",
      "verification_type": "file_exists",
      "target": "apps/kit1103/llmpda.sim.kit",
      "required": true
    },
    {
      "requirement_id": "XR3-1103-FILE-2",
      "verification_type": "file_exists",
      "target": "apps/kit1103/llmpda.sim.xr.kit",
      "required": true
    },
    {
      "requirement_id": "XR3-1103-FILE-3",
      "verification_type": "file_exists",
      "target": "apps/kit1103/application_provenance.json",
      "required": true
    },
    {
      "requirement_id": "XR3-1103-FILE-4",
      "verification_type": "file_exists",
      "target": "tools/launch_kit1103.py",
      "required": true
    },
    {
      "requirement_id": "XR3-1103-FILE-5",
      "verification_type": "file_exists",
      "target": "tests/test_kit1103_migration.py",
      "required": true
    },
    {
      "requirement_id": "XR3-1103-TEST-EXISTS-1",
      "verification_type": "test_exists",
      "target": "tests/test_kit1103_migration.py#test_receipt_pins_target_commit_kernel_and_dependency_set",
      "required": true
    },
    {
      "requirement_id": "XR3-1103-TEST-PASS-1",
      "verification_type": "test_passes",
      "target": "tests.test_kit1103_migration.Kit1103MigrationTests.test_receipt_pins_target_commit_kernel_and_dependency_set",
      "required": true
    },
    {
      "requirement_id": "XR3-1103-TEST-EXISTS-2",
      "verification_type": "test_exists",
      "target": "tests/test_kit1103_migration.py#test_migration_app_only_allowed_identity_and_lock_delta",
      "required": true
    },
    {
      "requirement_id": "XR3-1103-TEST-PASS-2",
      "verification_type": "test_passes",
      "target": "tests.test_kit1103_migration.Kit1103MigrationTests.test_migration_app_only_allowed_identity_and_lock_delta",
      "required": true
    },
    {
      "requirement_id": "XR3-1103-TEST-EXISTS-3",
      "verification_type": "test_exists",
      "target": "tests/test_kit1103_migration.py#test_migration_command_only_two_approved_path_substitutions",
      "required": true
    },
    {
      "requirement_id": "XR3-1103-TEST-PASS-3",
      "verification_type": "test_passes",
      "target": "tests.test_kit1103_migration.Kit1103MigrationTests.test_migration_command_only_two_approved_path_substitutions",
      "required": true
    },
    {
      "requirement_id": "XR3-1103-TEST-EXISTS-4",
      "verification_type": "test_exists",
      "target": "tests/test_kit1103_migration.py#test_wrong_runtime_or_incomplete_receipt_fails_closed",
      "required": true
    },
    {
      "requirement_id": "XR3-1103-TEST-PASS-4",
      "verification_type": "test_passes",
      "target": "tests.test_kit1103_migration.Kit1103MigrationTests.test_wrong_runtime_or_incomplete_receipt_fails_closed",
      "required": true
    },
    {
      "requirement_id": "XR3-1103-TEST-EXISTS-5",
      "verification_type": "test_exists",
      "target": "tests/test_kit1103_migration.py#test_meta_and_old_baseline_preservation",
      "required": true
    },
    {
      "requirement_id": "XR3-1103-TEST-PASS-5",
      "verification_type": "test_passes",
      "target": "tests.test_kit1103_migration.Kit1103MigrationTests.test_meta_and_old_baseline_preservation",
      "required": true
    },
    {
      "requirement_id": "XR3-1103-TEST-EXISTS-6",
      "verification_type": "test_exists",
      "target": "tests/test_kit1103_migration.py#test_routing_contract_startup_and_exact_readback",
      "required": true
    },
    {
      "requirement_id": "XR3-1103-TEST-PASS-6",
      "verification_type": "test_passes",
      "target": "tests.test_kit1103_migration.Kit1103MigrationTests.test_routing_contract_startup_and_exact_readback",
      "required": true
    },
    {
      "requirement_id": "XR3-1103-TEST-EXISTS-7",
      "verification_type": "test_exists",
      "target": "tests/test_kit1103_migration.py#test_routing_process_scope_disable_and_desktop_after",
      "required": true
    },
    {
      "requirement_id": "XR3-1103-TEST-PASS-7",
      "verification_type": "test_passes",
      "target": "tests.test_kit1103_migration.Kit1103MigrationTests.test_routing_process_scope_disable_and_desktop_after",
      "required": true
    },
    {
      "requirement_id": "XR3-1103-TEST-EXISTS-8",
      "verification_type": "test_exists",
      "target": "tests/test_kit1103_migration.py#test_adapter_rejects_wrong_runtime_schema_or_routing_before_native_acquisition",
      "required": true
    },
    {
      "requirement_id": "XR3-1103-TEST-PASS-8",
      "verification_type": "test_passes",
      "target": "tests.test_kit1103_migration.Kit1103MigrationTests.test_adapter_rejects_wrong_runtime_schema_or_routing_before_native_acquisition",
      "required": true
    },
    {
      "requirement_id": "XR3-1103-AUTHORITY",
      "verification_type": "value_equals",
      "target": "docs/qa/evidence/TASK-0028/orchestrator/kit1103_owner_approval_20261003/migration_authority.json",
      "expected": {
        "schema": "task3_kit1103_migration_authority_v1",
        "task_id": "TASK-0028",
        "researcher_approval_reference": "2026-10-03-researcher-approved-kit1103-runtime-migration",
        "design_path": "docs/qa/evidence/TASK-0028/research/kit1103_migration/phase-b-production-design-r1.md",
        "design_sha256": "d220afa051dc892aa4db4d6060a5961a90e1177cf32f47858b0bb68d075db734",
        "prior_anchor_canonical_sha256": "31c304d94d52246ef13abed05c86aa142b6760e3ce6b8ed70b8515ee383b0cc7",
        "preserved_obligation_count": 105,
        "resolution_receipt_path": "docs/qa/evidence/TASK-0028/implementation/kit1103_migration/phase_a2/resolution_receipt.json",
        "resolution_receipt_sha256": "8067267038a8a992d3839a1ed63e6a4a06f7447aeed8f11a9770a3db5b40eef0",
        "resolved_package_count": 204,
        "template_commit": "0a1c5e8d9b87decf77c59e5d3c8b79d2b56ec1de",
        "kit_build": "110.3.0+feature.371399.00c488ae.gl",
        "kernel_archive_sha256": "68f57d041a913069b87e7aefe2e8c47f3bf67fac66ec280940f3a67fc5855127",
        "python_version": "3.12.13",
        "platform": "windows-x86_64",
        "python_abi": "cp312",
        "runtime_root": "D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release",
        "routing_setting": "/app/hydra/renderSettings/saveUsdAttributes",
        "xr_routing_value": false,
        "desktop_routing_value": true,
        "routing_lifetime": "explicit XR process; no per-view mutation or restore to True",
        "app_version": "0.1.1",
        "xr_desktop_dependency_version": "=0.1.1",
        "added_files": [
          "apps/kit1103/llmpda.sim.kit",
          "apps/kit1103/llmpda.sim.xr.kit",
          "apps/kit1103/application_provenance.json",
          "tools/launch_kit1103.py",
          "tests/test_kit1103_migration.py"
        ],
        "modified_files": [
          "tools/launch_meta_xr_simulator.py",
          "app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py",
          "tests/test_meta_xr_simulator.py",
          "docs/XR_META_SIMULATOR.md"
        ],
        "resolved_apps": [
          {
            "source": "D:\\ov\\LLM-PDA-Simulator\\apps\\llmpda.sim.kit",
            "target": "D:\\ov\\kit-app-template-llmpda-1103\\source\\apps\\llmpda.sim.kit",
            "source_sha256": "b499ff67a4ae7be3a69f1c3b633f88df196d2977e111002b615c92da797784e9",
            "pre_resolution_sha256": "783e3be345fd28e563203eea82540a86e970086ecbdfb6ebc2fc004a1c87abc3",
            "semantic_comparison": "exact approved version changes only",
            "post_resolution_sha256": "aa8d86e17ab5c029c72a76f1cdf45d376f593cf990faa5f1103bef1ac2e5010a",
            "generated_lock": [
              "omni.anim.curve.core-1.6.1",
              "omni.convexdecomposition-110.3.2",
              "omni.graph.action-2.10.2",
              "omni.graph.action_nodes-2.11.0",
              "omni.graph.action_nodes_core-2.11.0",
              "omni.graph.nodes-2.12.0",
              "omni.graph.nodes_core-2.11.0",
              "omni.graph.scriptnode-2.10.2",
              "omni.graph.ui_nodes-2.11.1",
              "omni.kit.asset_converter-6.0.5",
              "omni.kit.debug.settings-1.0.3",
              "omni.kit.dev.utilities.bundle-0.2.1",
              "omni.kit.developer.bundle-0.2.0",
              "omni.kit.tool.asset_importer-6.0.2",
              "omni.kit.viewport.menubar.lighting-107.3.4",
              "omni.physx-110.3.2",
              "omni.physx.cooking-110.3.2",
              "omni.physx.foundation-110.3.2",
              "omni.physx.gpu-110.3.2",
              "omni.physx.stageupdate-110.3.2",
              "omni.usd.metrics.assembler-110.1.2",
              "omni.usd.metrics.assembler.ui-110.1.1",
              "omni.usd.schema.metrics.assembler-110.1.0",
              "omni.usd.schema.newton-1.4.0",
              "omni.usd.schema.physx-110.3.2",
              "omni.usdphysics-110.3.2",
              "omni.warp.core-1.16.0"
            ],
            "semantic_comparison_after_resolution": "only approved package/dependency versions and generated lock changes"
          },
          {
            "source": "D:\\ov\\LLM-PDA-Simulator\\apps\\llmpda.sim.xr.kit",
            "target": "D:\\ov\\kit-app-template-llmpda-1103\\source\\apps\\llmpda.sim.xr.kit",
            "source_sha256": "609f9acee2ee81104ebb3dde2f74f5239ac3050a1102195f3881d9a00213e122",
            "pre_resolution_sha256": "c366c93a8dfa16ced2a6b1925edd9087440c875e8a854223201f2fba8f3e5a8e",
            "semantic_comparison": "exact approved version changes only",
            "post_resolution_sha256": "4a64c47e3b24935d834726fa0ba5d77b7701da0b451cf7519e93131362ec0ccb",
            "generated_lock": [
              "omni.anim.curve.core-1.6.1",
              "omni.convexdecomposition-110.3.2",
              "omni.graph.action-2.10.2",
              "omni.graph.action_nodes-2.11.0",
              "omni.graph.action_nodes_core-2.11.0",
              "omni.graph.nodes-2.12.0",
              "omni.graph.nodes_core-2.11.0",
              "omni.graph.scriptnode-2.10.2",
              "omni.graph.ui_nodes-2.11.1",
              "omni.kit.asset_converter-6.0.5",
              "omni.kit.debug.settings-1.0.3",
              "omni.kit.dev.utilities.bundle-0.2.1",
              "omni.kit.developer.bundle-0.2.0",
              "omni.kit.tool.asset_importer-6.0.2",
              "omni.kit.viewport.menubar.lighting-107.3.4",
              "omni.kit.xr.cloudxr-6.0.8",
              "omni.physx-110.3.2",
              "omni.physx.cooking-110.3.2",
              "omni.physx.foundation-110.3.2",
              "omni.physx.gpu-110.3.2",
              "omni.physx.stageupdate-110.3.2",
              "omni.usd.metrics.assembler-110.1.2",
              "omni.usd.metrics.assembler.ui-110.1.1",
              "omni.usd.schema.metrics.assembler-110.1.0",
              "omni.usd.schema.newton-1.4.0",
              "omni.usd.schema.physx-110.3.2",
              "omni.usdphysics-110.3.2",
              "omni.warp.core-1.16.0"
            ],
            "semantic_comparison_after_resolution": "only approved package/dependency versions and generated lock changes"
          }
        ],
        "prior_evidence_snapshot_path": "docs/qa/evidence/TASK-0028/orchestrator/kit1103_owner_approval_20261003/prior_evidence_snapshot.json",
        "prior_evidence_snapshot_sha256": "c0b7b9af24212ab9b628b7c9cc53496523c8f44ee1f7bc979214041a54ab75fb",
        "baseline_qa_binding_sha256": "081f4cfbbb8a6ecf2d1740d3eefe8b0d9627a5430261507c8a374b784d28e274",
        "baseline_first_plan_sha256": "6a66c5c476e06ede5906c2d09d9a6bcd2a80867ee169cc262d77a29b72b803d8",
        "repair_cycle": 2,
        "repair_cycle_limit": 3
      },
      "required": true
    },
    {
      "requirement_id": "XR3-R3-TEST-EXISTS-1",
      "verification_type": "test_exists",
      "target": "tests/test_kit1103_migration.py#test_portable_profile_identity_and_child_environment_isolation",
      "required": true
    },
    {
      "requirement_id": "XR3-R3-TEST-PASS-1",
      "verification_type": "test_passes",
      "target": "tests.test_kit1103_migration.Kit1103MigrationTests.test_portable_profile_identity_and_child_environment_isolation",
      "required": true
    },
    {
      "requirement_id": "XR3-R3-TEST-EXISTS-2",
      "verification_type": "test_exists",
      "target": "tests/test_kit1103_migration.py#test_vehicle_dependency_and_enabled_graph_are_coherent",
      "required": true
    },
    {
      "requirement_id": "XR3-R3-TEST-PASS-2",
      "verification_type": "test_passes",
      "target": "tests.test_kit1103_migration.Kit1103MigrationTests.test_vehicle_dependency_and_enabled_graph_are_coherent",
      "required": true
    },
    {
      "requirement_id": "XR3-R3-AUTHORITY",
      "verification_type": "value_equals",
      "target": "docs/qa/evidence/TASK-0028/orchestrator/repair3_runtime_correction_20261003/migration_authority.json",
      "expected": {
        "schema": "task3_kit1103_repair3_authority_v1",
        "task_id": "TASK-0028",
        "researcher_approval_reference": "2026-10-03-researcher-approved-kit1103-runtime-migration",
        "design_path": "docs/qa/evidence/TASK-0028/research/kit1103_migration/repair3-isolation-and-vehicle-design-r1.md",
        "design_sha256": "10733ab26645aeceb1be4f71fb3b3c2a0eb17f809768736e6274030b4c22cf00",
        "prior_anchor_canonical_sha256": "d60c753418f1fac95fd103c78d9400633aab7c4601d0482bb6744a067000213d",
        "preserved_obligation_count": 127,
        "ancestor_resolution_receipt_sha256": "8067267038a8a992d3839a1ed63e6a4a06f7447aeed8f11a9770a3db5b40eef0",
        "resolution_receipt_path": "docs/qa/evidence/TASK-0028/implementation/kit1103_migration/phase_a3/resolution_receipt.json",
        "resolution_receipt_sha256": "58c2eb230be7fc53750cdaa27a4412222a4869899db159964b76d7812ad6f13f",
        "resolved_package_count": 214,
        "added_package_ids": [
          "omni.debugdraw-0.1.4+00c488ae.wx64.r.cp312",
          "omni.kit.property.physics-110.3.2+110.3.0.cp312.u7f4",
          "omni.kit.widget.layers-1.9.3+00c488ae",
          "omni.physics-110.3.2+110.3.0.wx64.r.cp312.u7f4",
          "omni.physics.stageupdate-110.3.2+110.3.0.wx64.r.cp312.u7f4",
          "omni.physx.commands-110.3.2+110.3.0.cp312.u7f4",
          "omni.physx.demos-110.3.2+110.3.0.cp312.u7f4",
          "omni.physx.ui-110.3.2+110.3.0.wx64.r.cp312.u7f4",
          "omni.physx.vehicle-110.3.2+110.3.0.wx64.r.cp312.u7f4",
          "omni.usdphysics.ui-110.3.2+110.3.0.wx64.r.cp312.u7f4"
        ],
        "common_frozen_files_modified_or_removed": 0,
        "added_generated_bytecode_files": 1635,
        "template_commit": "0a1c5e8d9b87decf77c59e5d3c8b79d2b56ec1de",
        "kit_build": "110.3.0+feature.371399.00c488ae.gl",
        "kernel_archive_sha256": "68f57d041a913069b87e7aefe2e8c47f3bf67fac66ec280940f3a67fc5855127",
        "runtime_root": "D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release",
        "portable_root": "D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103",
        "profile_ownership": "absent or exact task-owned marker; no reparse escape, no copied old config; dry-run creates nothing",
        "child_environment_overrides": {
          "OMNICLIENT_HUB_MODE": "disabled"
        },
        "argv_contract": "original foundation prefix with exactly two reviewed app path substitutions, then exact --portable-root and pinned canonical path",
        "persistence_and_load_defaults": "unchanged; no reset or suppression flags",
        "vehicle_package_id": "omni.physx.vehicle-110.3.2+110.3.0.wx64.r.cp312.u7f4",
        "vehicle_dependency": {
          "version": "110.3.2",
          "exact": true
        },
        "xr_routing_value": false,
        "desktop_routing_value": true,
        "resolved_apps": [
          {
            "project": "D:\\ov\\LLM-PDA-Simulator\\apps\\kit1103\\llmpda.sim.kit",
            "project_frozen_sha256": "aa8d86e17ab5c029c72a76f1cdf45d376f593cf990faa5f1103bef1ac2e5010a",
            "target": "D:\\ov\\kit-app-template-llmpda-1103\\source\\apps\\llmpda.sim.kit",
            "post_resolution_sha256": "2e1542554eb135f57d1302fda026b66251efc9d9bcade43c4f9edb0954e0137d",
            "generated_lock": [
              "omni.anim.curve.core-1.6.1",
              "omni.convexdecomposition-110.3.2",
              "omni.graph.action-2.10.2",
              "omni.graph.action_nodes-2.11.0",
              "omni.graph.action_nodes_core-2.11.0",
              "omni.graph.nodes-2.12.0",
              "omni.graph.nodes_core-2.11.0",
              "omni.graph.scriptnode-2.10.2",
              "omni.graph.ui_nodes-2.11.1",
              "omni.kit.asset_converter-6.0.5",
              "omni.kit.debug.settings-1.0.3",
              "omni.kit.dev.utilities.bundle-0.2.1",
              "omni.kit.developer.bundle-0.2.0",
              "omni.kit.property.physics-110.3.2",
              "omni.kit.tool.asset_importer-6.0.2",
              "omni.kit.viewport.menubar.lighting-107.3.4",
              "omni.physics-110.3.2",
              "omni.physics.stageupdate-110.3.2",
              "omni.physx-110.3.2",
              "omni.physx.commands-110.3.2",
              "omni.physx.cooking-110.3.2",
              "omni.physx.demos-110.3.2",
              "omni.physx.foundation-110.3.2",
              "omni.physx.gpu-110.3.2",
              "omni.physx.stageupdate-110.3.2",
              "omni.physx.ui-110.3.2",
              "omni.usd.metrics.assembler-110.1.2",
              "omni.usd.metrics.assembler.ui-110.1.1",
              "omni.usd.schema.metrics.assembler-110.1.0",
              "omni.usd.schema.newton-1.4.0",
              "omni.usd.schema.physx-110.3.2",
              "omni.usdphysics-110.3.2",
              "omni.usdphysics.ui-110.3.2",
              "omni.warp.core-1.16.0"
            ],
            "lock_added": [
              "omni.kit.property.physics-110.3.2",
              "omni.physics-110.3.2",
              "omni.physics.stageupdate-110.3.2",
              "omni.physx.commands-110.3.2",
              "omni.physx.demos-110.3.2",
              "omni.physx.ui-110.3.2",
              "omni.usdphysics.ui-110.3.2"
            ],
            "lock_removed": [],
            "semantic_delta": "exact desktop vehicle dependency plus generated lock only"
          },
          {
            "project": "D:\\ov\\LLM-PDA-Simulator\\apps\\kit1103\\llmpda.sim.xr.kit",
            "project_frozen_sha256": "7073e329525f198725c8790ed438c732051e2e1fc248247b583cb92e6f1494e4",
            "target": "D:\\ov\\kit-app-template-llmpda-1103\\source\\apps\\llmpda.sim.xr.kit",
            "post_resolution_sha256": "55e8b93a223617bb5834f998c49ee8ebf403257763a3599ad5d188e19bf3fa55",
            "generated_lock": [
              "omni.anim.curve.core-1.6.1",
              "omni.convexdecomposition-110.3.2",
              "omni.graph.action-2.10.2",
              "omni.graph.action_nodes-2.11.0",
              "omni.graph.action_nodes_core-2.11.0",
              "omni.graph.nodes-2.12.0",
              "omni.graph.nodes_core-2.11.0",
              "omni.graph.scriptnode-2.10.2",
              "omni.graph.ui_nodes-2.11.1",
              "omni.kit.asset_converter-6.0.5",
              "omni.kit.debug.settings-1.0.3",
              "omni.kit.dev.utilities.bundle-0.2.1",
              "omni.kit.developer.bundle-0.2.0",
              "omni.kit.property.physics-110.3.2",
              "omni.kit.tool.asset_importer-6.0.2",
              "omni.kit.viewport.menubar.lighting-107.3.4",
              "omni.kit.xr.cloudxr-6.0.8",
              "omni.physics-110.3.2",
              "omni.physics.stageupdate-110.3.2",
              "omni.physx-110.3.2",
              "omni.physx.commands-110.3.2",
              "omni.physx.cooking-110.3.2",
              "omni.physx.demos-110.3.2",
              "omni.physx.foundation-110.3.2",
              "omni.physx.gpu-110.3.2",
              "omni.physx.stageupdate-110.3.2",
              "omni.physx.ui-110.3.2",
              "omni.physx.vehicle-110.3.2",
              "omni.usd.metrics.assembler-110.1.2",
              "omni.usd.metrics.assembler.ui-110.1.1",
              "omni.usd.schema.metrics.assembler-110.1.0",
              "omni.usd.schema.newton-1.4.0",
              "omni.usd.schema.physx-110.3.2",
              "omni.usdphysics-110.3.2",
              "omni.usdphysics.ui-110.3.2",
              "omni.warp.core-1.16.0"
            ],
            "lock_added": [
              "omni.kit.property.physics-110.3.2",
              "omni.physics-110.3.2",
              "omni.physics.stageupdate-110.3.2",
              "omni.physx.commands-110.3.2",
              "omni.physx.demos-110.3.2",
              "omni.physx.ui-110.3.2",
              "omni.physx.vehicle-110.3.2",
              "omni.usdphysics.ui-110.3.2"
            ],
            "lock_removed": [],
            "semantic_delta": "generated lock only; routingFalse retained"
          }
        ],
        "modified_files": [
          "apps/kit1103/llmpda.sim.kit",
          "apps/kit1103/llmpda.sim.xr.kit",
          "apps/kit1103/application_provenance.json",
          "tools/launch_kit1103.py",
          "tests/test_kit1103_migration.py",
          "docs/XR_META_SIMULATOR.md"
        ],
        "optional_fixture_only": "tests/test_meta_xr_simulator.py: literal added peer fixture only; preserve original nine test assertions",
        "unchanged_adapter_sha256": "6c6c93c85fb357a1a06e913e36d155af4cba992e100620cf9af148d908a2b4d0",
        "prior_candidate_checkpoint_sha256": "4b5f3300f2fc3fd66366abfaffb2304aed59373f2b624434541f355b56fb15b7",
        "repair_cycle": 3,
        "repair_cycle_limit": 3
      },
      "required": true
    },
    {
      "requirement_id": "XR3-R3-META-PROFILE-ENTRY",
      "verification_type": "value_equals",
      "target": "docs/qa/evidence/TASK-0028/orchestrator/repair3_runtime_correction_20261003/meta_profile_entry_authority.json",
      "expected": {
        "schema": "task3_meta_profile_entry_authority_v1",
        "task_id": "TASK-0028",
        "repair_cycle": 3,
        "approval_reference": "2026-10-03-researcher-approved-kit1103-runtime-migration",
        "parent_authority_sha256": "8f46e6a433aacae3cceef2adc234a0034a64356fd7bcc8a016953b8850ecd03c",
        "additional_file": "tools/launch_meta_xr_simulator.py",
        "additional_delta": "Actual migration launch only: invoke the new public migration prepare_profile helper after dry-run return and immediately before existing Popen; use pinned provenance. Legacy argv/environment/wait and original nine assertions unchanged.",
        "rationale": "Meta owns its own Popen path, so read-only build_command cannot provision the task-owned portable profile on first actual Meta launch.",
        "test_obligation": "Existing frozen test_portable_profile_identity_and_child_environment_isolation must also verify first actual Meta profile admission before Popen, dry-run zero mutation, and legacy path untouched.",
        "profile_policy": "Same absent-or-exclusive-task-owned root, reparse rejection and no old-profile changes; no new setting or runtime scope."
      },
      "required": true
    },
    {
      "requirement_id": "XR3-QA-METADATA-AUTHORITY",
      "verification_type": "value_equals",
      "target": "docs/qa/evidence/TASK-0028/orchestrator/repair3_runtime_correction_20261003/qa_metadata_authority.json",
      "expected": {
        "schema": "task3_qa_generated_metadata_authority_v1",
        "task_id": "TASK-0028",
        "repair_cycle": 3,
        "additional_repair_cycles": 0,
        "researcher_approval": "2026-10-03: yes apply the prepared QA correction and resume this cycle",
        "proposal_path": "docs/qa/evidence/TASK-0028/qa_repair_3/acceptance/metadata_assertion_proposal.md",
        "research_report_sha256": "35531620b13ccd7eb51825911ad9639ee914097212e0492af57d841734d980a4",
        "test_file": "tests/test_kit1103_migration.py",
        "before_test_sha256": "257e33ec4d5ab0da5923de20ae739a661f331655a26640d4ccf916ee62e2701b",
        "approved_test_sha256": "45b460adec399d310fe66c78c9d29a168ecaeb09bff3f1a653545571f721e111",
        "approved_diff_sha256": "4e7f14d3bdac095d8455c1fb2b1158a7c659968608568b10badf8ea2243c266a",
        "logical": "C:/Users/Dhru/AppData/Local/ov/data/Kit/llmpda.sim/0.1/exts/3/omni.kit.uiapp-0.0.0+00c488ae/config/extension.gen.toml",
        "canonical": "C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.uiapp-9c47f1d908b37db2/config/extension.gen.toml",
        "baseline_raw_sha256": "1698ffa59ce3e89cef447b29d43fe6ecc1fdcd62e1f57c80e5fa8cfbf6f65618",
        "order_only_raw_sha256": "49d0c63ec1f2e30a4a39f2a2fde3f4263c56e1ae8610f3f4248c826acbeaff2f",
        "scope": "Exact generated-cache file, logical alias, canonical junction endpoint, original expected digest, and only the two independently inspected byte variants. All23 existence checks and other22 raw checks remain strict.",
        "evidence_policy": "Preserve original raw mismatch, failed assertions, all snapshots and prior gates; no metadata restoration or automatic rebaseline. Prior full archive/license and junction birth/inode coverage stays NOT_CAPTURED.",
        "required_original_test": "test_meta_and_old_baseline_preservation",
        "additional_test": "test_shared_uiapp_generated_metadata_exact_variants_fail_closed",
        "production_changes": 0
      },
      "required": true
    },
    {
      "requirement_id": "XR3-QA-METADATA-TEST-EXISTS",
      "verification_type": "test_exists",
      "target": "tests/test_kit1103_migration.py#test_shared_uiapp_generated_metadata_exact_variants_fail_closed",
      "required": true
    },
    {
      "requirement_id": "XR3-QA-METADATA-TEST-PASS",
      "verification_type": "test_passes",
      "target": "tests.test_kit1103_migration.Kit1103MigrationTests.test_shared_uiapp_generated_metadata_exact_variants_fail_closed",
      "required": true
    },
    {
      "requirement_id": "XR3-PROFILE-ADMISSION-AUTHORITY",
      "verification_type": "value_equals",
      "target": "docs/qa/evidence/TASK-0028/orchestrator/repair3_runtime_correction_20261003/profile_admission_authority.json",
      "expected": {
        "schema": "task3_profile_registry_admission_v1",
        "task_id": "TASK-0028",
        "repair_cycle": 3,
        "additional_cycles": 0,
        "approval_reference": "2026-10-03-researcher-approved-kit1103-runtime-migration",
        "routing": "PRE_QA_NOT_READY same-cycle ordinary project-owned repeat-launch correction under DEVELOPMENT_WORKFLOW4a; no new QA repair cycle.",
        "design_path": "docs/qa/evidence/TASK-0028/research/kit1103_migration/repair3-profile-registry-junction-design-r1.md",
        "design_sha256": "c0db2d0330e07d09eb7cf26f918a681be8b7221f1b090e3646f4b464e1cded8d",
        "scope": [
          "tools/launch_kit1103.py",
          "apps/kit1103/application_provenance.json",
          "tests/test_kit1103_migration.py",
          "docs/XR_META_SIMULATOR.md"
        ],
        "approved_provenance_sha256": "2ff26dbe769d44e7c04fcac47ad6dcd42b4cf3a5a3de8847b9f7dbf969e46151",
        "previous_provenance_sha256": "d72b249c243179a78d0d0740e3b480f96cab7a8aaf1345392b6cf05bb358c1a4",
        "supplemental_package_policy": {
          "id": "omni.kit.uiapp-0.0.0+00c488ae",
          "allowed_relative_paths": [
            "data/Kit/llmpda.sim/0.1/exts/3/omni.kit.uiapp-0.0.0+00c488ae",
            "data/Kit/llmpda.sim.xr/0.1/exts/3/omni.kit.uiapp-0.0.0+00c488ae"
          ],
          "canonical_target": "C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.uiapp-9c47f1d908b37db2",
          "physical_ancestor_boundary": "C:/Users/Dhru/AppData/Local/ov/data/exts/v2",
          "required_reparse_tag": 2684354563,
          "directories": [
            "PACKAGE-LICENSES",
            "config"
          ],
          "files": [
            {
              "path": "config/extension.toml",
              "bytes": 396,
              "sha256": [
                "e8444ee912e55db313e8cdfa80b541bc13cbf28c26ada6a72e095b1c212b4131"
              ]
            },
            {
              "path": "config/extension.gen.toml",
              "bytes": 378,
              "sha256": [
                "1698ffa59ce3e89cef447b29d43fe6ecc1fdcd62e1f57c80e5fa8cfbf6f65618",
                "49d0c63ec1f2e30a4a39f2a2fde3f4263c56e1ae8610f3f4248c826acbeaff2f"
              ]
            },
            {
              "path": "PACKAGE-LICENSES/omni.kit.uiapp-LICENSE.md",
              "bytes": 418,
              "sha256": [
                "413b0035da9b36b6a6bd28bd9c4e9c999a94b9dde31d149631ebd45f0c25513b"
              ]
            }
          ],
          "archive_url": "https://d4i3qtqj3r0z5.cloudfront.net/omni.kit.uiapp-9c47f1d908b37db2.zip",
          "registry_metadata_sha256": "176a34f49d475c6dcc01e0ce06dd5101199277d71c65593bd7f06b69d915ae33",
          "pin_scope": "Current installed supplemental dependency, not historical whole-archive proof; both links may be absent. Present entries must be exact Windows mount-point directory junctions; ordinary copies and all other reparse entries rejected."
        },
        "narrowing": "Unlike the optional plain-copy path mentioned in the research proposal, Root authorizes only the documented observed directory-junction mechanism; copied directories at either special entry fail closed.",
        "invariants": "Pinned root/ancestors/marker and all unknown reparse entries remain strict. No-follow traversal, exact target and three-file inventory/hash/size checks, ancestor/nested reparse rejection, identity recheck; no new app lock/version, registry/profile/vendor/source/settings/scientific changes. Original214 graph and4959 kernel members unchanged. Owner-approved metadata QA predicate retained exactly.",
        "test_names": [
          "test_profile_accepts_only_pinned_uiapp_registry_junctions",
          "test_profile_registry_junction_tampering_fails_closed"
        ]
      },
      "required": true
    },
    {
      "requirement_id": "XR3-PROFILE-TEST-EXISTS-1",
      "verification_type": "test_exists",
      "target": "tests/test_kit1103_migration.py#test_profile_accepts_only_pinned_uiapp_registry_junctions",
      "required": true
    },
    {
      "requirement_id": "XR3-PROFILE-TEST-PASS-1",
      "verification_type": "test_passes",
      "target": "tests.test_kit1103_migration.Kit1103MigrationTests.test_profile_accepts_only_pinned_uiapp_registry_junctions",
      "required": true
    },
    {
      "requirement_id": "XR3-PROFILE-TEST-EXISTS-2",
      "verification_type": "test_exists",
      "target": "tests/test_kit1103_migration.py#test_profile_registry_junction_tampering_fails_closed",
      "required": true
    },
    {
      "requirement_id": "XR3-PROFILE-TEST-PASS-2",
      "verification_type": "test_passes",
      "target": "tests.test_kit1103_migration.Kit1103MigrationTests.test_profile_registry_junction_tampering_fails_closed",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE1-INITIAL-VIEW-AUTHORITY",
      "verification_type": "value_equals",
      "target": "docs/qa/evidence/TASK-0028/owner_override_1_20261003/orchestrator/initial_view_authority.json",
      "expected": {
        "schema": "task3_initial_view_override1_authority_v1",
        "task_id": "TASK-0028",
        "historical_automatic_cycles": "3/3 TRIPPED preserved",
        "owner_extra_cycle": "1/1 ACTIVE",
        "approval_reference": "2026-10-03-researcher-approved-xr-task3-extra-cycle-1",
        "design_path": "docs/qa/evidence/TASK-0028/owner_override_1_20261003/research/initial-view-production-design-r1.md",
        "design_sha256": "0d8908bddb0945589d256821081df1c22a9fae32862faf098f3eef2659cc5ec1",
        "scope_before_sha256": {
          "app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py": "6c6c93c85fb357a1a06e913e36d155af4cba992e100620cf9af148d908a2b4d0",
          "tests/test_meta_xr_simulator.py": "8e1ffcb20df191e55449698906be0412250dd49966e63e808686cb7c36b1a3e8",
          "docs/XR_META_SIMULATOR.md": "4f176805ec6fe4c9f40f85f9f8ab7769f66db4781abe91940c97708c479e5674"
        },
        "test_names": [
          "test_initial_driver_view_precedes_output_readiness_once",
          "test_output_readiness_is_separate_from_initialization",
          "test_initialized_view_connection_loss_requires_explicit_restart",
          "test_initial_view_failure_and_disable_clear_owned_anchor"
        ],
        "evidence": {
          "native_evidence.json": "26edc999176d5d15eb5c244309797c85221c377ffc3603a49479a80e89b39750",
          "diagnostic_report.md": "1ddef89a4d8796ecd3566ee5108b3af9f1de0bc8e27c5db98bd92d7ed5f7d55b",
          "diagnostic_verdict.json": "fc891b61c19b2db6b91f8a2caa07c9ead02dd7f517e9312c5c7db773fe7cd42d",
          "hmdLeft.png": "7051a35e6834023b6b3f81ac8cecc943ddcb93e40b6e6cac7e31504e3f7b6876",
          "hmdRight.png": "31d6b163645a75aedae213ab5c03928bee0541b398bc8d29189d220dec61cdb5"
        },
        "evidence_run": "docs/qa/evidence/TASK-0028/owner_override_1_20261003/qa/initial_view_diagnostic_1/runs/20261003T231745989821Z-bd0f08120b214302b6b656abfcda1ac9",
        "approved_correction": "One owned public initial driver teleport on native XR/viewport/session/valid-head/source readiness; output confirmation is separate and never schedules a second teleport. Ownership is recorded before the call. Output loss after confirmation and native connection loss still require stop and explicit restart.",
        "explicit_test_reconciliation": "The old assertion in test_native_calibration_and_driver_isolation forbidding initial teleport before displayTrue is replaced by independent assertions: initialization can occur before display, output-confirmation calibration_count remains0 until actual displayTrue, and exactly one total teleport occurs. This project-owned lifecycle contract correction follows observed actual stereo scene recovery. Preserve every existing test method and all invalid-input, source, isolation, one-call, loss, cleanup and helper-preservation assertions; mock display remains independently controlled. No QA acceptance exception or metadata-only rendering claim is authorized.",
        "status_contract": "Existing helper counts successful initializations only. Public calibration_count counts actual native output confirmations separately; initial_view_count, initial_view_attempt_count and output_confirmed expose the distinction. Cumulative counters survive explicit re-enable; latches clear on stop. Missing readiness waits; no automatic reinitialization after connection loss.",
        "protected": "Task2/helper/evidence/history; USD/authored camera ISO/physics/scenarios/TOR/HMI/logger/governance; apps/launchers/runtime/provenance/native packages/GPU/global settings; all19 transient-setting and source-routing contracts; prior141 obligation objects and all predecessor anchors/results.",
        "validation": "Required validators/USD/full units/build/application validation; fresh frozen150 Pre-QA then independent native QA with zero QA teleport/set-anchor calls and one total candidate initialization. Actual both-eye scene and Meta frontend delivery, head/ego isolation, driver carry, source/ISO/settings/callback/reconnect/shutdown/desktop-after and outstanding applicable scientific regression remain required. Unsupported Meta MP4 does not waive visible delivery."
      },
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE1-TEST-EXISTS-1",
      "verification_type": "test_exists",
      "target": "tests/test_meta_xr_simulator.py#test_initial_driver_view_precedes_output_readiness_once",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE1-TEST-PASS-1",
      "verification_type": "test_passes",
      "target": "tests.test_meta_xr_simulator.MetaXRSimulatorTests.test_initial_driver_view_precedes_output_readiness_once",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE1-TEST-EXISTS-2",
      "verification_type": "test_exists",
      "target": "tests/test_meta_xr_simulator.py#test_output_readiness_is_separate_from_initialization",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE1-TEST-PASS-2",
      "verification_type": "test_passes",
      "target": "tests.test_meta_xr_simulator.MetaXRSimulatorTests.test_output_readiness_is_separate_from_initialization",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE1-TEST-EXISTS-3",
      "verification_type": "test_exists",
      "target": "tests/test_meta_xr_simulator.py#test_initialized_view_connection_loss_requires_explicit_restart",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE1-TEST-PASS-3",
      "verification_type": "test_passes",
      "target": "tests.test_meta_xr_simulator.MetaXRSimulatorTests.test_initialized_view_connection_loss_requires_explicit_restart",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE1-TEST-EXISTS-4",
      "verification_type": "test_exists",
      "target": "tests/test_meta_xr_simulator.py#test_initial_view_failure_and_disable_clear_owned_anchor",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE1-TEST-PASS-4",
      "verification_type": "test_passes",
      "target": "tests.test_meta_xr_simulator.MetaXRSimulatorTests.test_initial_view_failure_and_disable_clear_owned_anchor",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE1-PIN-AUTHORITY",
      "verification_type": "value_equals",
      "target": "docs/qa/evidence/TASK-0028/owner_override_1_20261003/orchestrator/pin_reconciliation_authority.json",
      "expected": {
        "schema": "task3_initial_view_pin_reconciliation_v1",
        "task_id": "TASK-0028",
        "approval_reference": "2026-10-03-researcher-approved-xr-task3-extra-cycle-1",
        "scope": "Only tests/test_kit1103_migration.py single obsolete live-adapter predicate; all other bytes unchanged.",
        "before_sha256": "32dc7c94ca04379f9ccd1a6992bce603e3e9297f0696c80e887ae3abdd3c7fcb",
        "approved_file_sha256": "a3c429e460eb6e76448547ce2d81ec7d6baae471d5a9ca550791306568a59fc7",
        "approved_adapter_sha256": "c10633ece83077f3c8034a6ebdb1695ff27668b9997771ac138f22f0e929d0ea",
        "historical_adapter_sha256": "6c6c93c85fb357a1a06e913e36d155af4cba992e100620cf9af148d908a2b4d0",
        "proposal_path": "docs/qa/evidence/TASK-0028/owner_override_1_20261003/orchestrator/test_kit1103_migration.proposed.py",
        "rationale": "Explicitly approved lifecycle correction supersedes only the B3 live unchanged-adapter predicate. Historical adapter remains independently checked against unchanged B3 authority; exact new live pin fails closed. No dual-hash acceptance, QA exception, skip, historical rewrite or other scope change.",
        "cycles": "Original3/3 preserved; owner extra1/1 remains active; readiness reconciliation consumes no further cycle."
      },
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE2-SCALE-AUTHORITY",
      "verification_type": "value_equals",
      "target": "docs/qa/evidence/TASK-0028/owner_override_2_20261003/orchestrator/scale_authority.json",
      "expected": {
        "schema": "task3_scale_override2_authority_v1",
        "task_id": "TASK-0028",
        "approval_reference": "2026-10-03-researcher-approved-xr-task3-extra-cycle-2",
        "owner_authorization_path": "docs/qa/evidence/TASK-0028/owner_override_2_20261003/orchestrator/owner_authorization.md",
        "owner_authorization_sha256": "c593e39b2a28e3d073bf0a0b852bf1a8b5a2f25f29a633a17bfcb5124035c5c7",
        "design_path": "docs/qa/evidence/TASK-0028/owner_override_2_20261003/research/metric-scale-correction-design-r1.md",
        "design_sha256": "260f039ef1dc3a55f571d8b4cc2266e8240a760f9e4548d8b2c64007216546ba",
        "scope_before_sha256": {
          "app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py": "c10633ece83077f3c8034a6ebdb1695ff27668b9997771ac138f22f0e929d0ea",
          "tests/test_meta_xr_simulator.py": "65e8d531561c770113926a89e493e7e3e2ec7472cee321309cffdd326e41c88c",
          "docs/XR_META_SIMULATOR.md": "a5662110f15cc9622c4f7c1536e7a28792efba5de34de53877ff6a672960da3e",
          "tests/test_kit1103_migration.py": "a3c429e460eb6e76448547ce2d81ec7d6baae471d5a9ca550791306568a59fc7"
        },
        "approved_adapter_sha256": "efd8e11834e93d19658be6a6b168ca483923af9e95a30b6bd492e8ec0dffdbc5",
        "adapter_proposal_path": "docs/qa/evidence/TASK-0028/owner_override_2_20261003/orchestrator/extension.proposed.py",
        "approved_migration_test_sha256": "785251e3c74a5bbfe5d8ee16ad65d23d90ddbad515e7f85550e106be41acc262",
        "migration_test_proposal_path": "docs/qa/evidence/TASK-0028/owner_override_2_20261003/orchestrator/test_kit1103_migration.proposed.py",
        "approved_correction": "Only existing VR_VALUES scale/relative False to True. Factor/value 1.0, source units, initial-view/lifecycle/19-setting ownership and all other production bytes unchanged.",
        "test_reconciliation": "Preserve historical B3 and previous c106 adapter checks against frozen historical copies; current source must equal the exact new Root-approved hash. No dual-hash whitelist or exception.",
        "focused_test": "test_metric_stage_relative_scale_and_restoration",
        "focused_test_contract": "Independent True/bool and 1.0/float expectations for both allowed native mappings, scale writes before enable, exactly 19 owned settings, exact original restoration and preservation of externally changed scale values; do not derive expected values from VR_VALUES.",
        "protected": "Task2, prior evidence/anchors, source USD/ISO/physics/scenarios/TOR/HMI/logger/governance, runtime/vendor/GPU baseline, all other existing contracts and existing acceptance scope.",
        "validation": "Existing required validators, full units/build/application checks, successor frozen readiness and independent existing Task3 runtime acceptance. Mock values never prove rendering or metric gain. No new feature or acceptance requirement.",
        "cycles": "Original3/3 TRIPPED and extra1 FAIL preserved; exactly one newly owner-authorized additional cycle2 ACTIVE. No further cycle."
      },
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE2-SCALE-TEST-EXISTS",
      "verification_type": "test_exists",
      "target": "tests/test_meta_xr_simulator.py#test_metric_stage_relative_scale_and_restoration",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE2-SCALE-TEST-PASS",
      "verification_type": "test_passes",
      "target": "tests.test_meta_xr_simulator.MetaXRSimulatorTests.test_metric_stage_relative_scale_and_restoration",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE3-MOVING-ANCHOR-AUTHORITY",
      "verification_type": "value_equals",
      "target": "docs/qa/evidence/TASK-0028/owner_override_3_20261003/orchestrator/moving_anchor_authority.json",
      "expected": {
        "schema": "task3_moving_ego_anchor_override3_authority_v1",
        "task_id": "TASK-0028",
        "approval_reference": "2026-10-03-researcher-approved-xr-task3-extra-cycle-3",
        "owner_authorization_path": "docs/qa/evidence/TASK-0028/owner_override_3_20261003/orchestrator/owner_authorization.md",
        "owner_authorization_sha256": "6eab5852637ba5e1ec357145defb145558a714e741800865cd34097b2e70b6dc",
        "design_path": "docs/qa/evidence/TASK-0028/owner_override_3_20261003/research/moving-ego-anchor-proposal-r1.md",
        "design_sha256": "46f9c42a0b65b2e7a7d746a2522265c925eb662d6f6b5d46b2d0ad962407b2f8",
        "scope_before_sha256": {
          "app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py": "efd8e11834e93d19658be6a6b168ca483923af9e95a30b6bd492e8ec0dffdbc5",
          "tests/test_meta_xr_simulator.py": "b84424465c7c135e157abb252f726200f2336c9450e94d627aa58852328084b0",
          "tests/test_kit1103_migration.py": "785251e3c74a5bbfe5d8ee16ad65d23d90ddbad515e7f85550e106be41acc262",
          "docs/XR_META_SIMULATOR.md": "23f60a67c8ac55d741cfd45a300903b15b14d0c404fd483313b843e9153f2662"
        },
        "scope_approved_sha256": {
          "app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py": "9f5f274dbf3a871bf681a6c48e2bdf6015ae0341d990aa1da74471b3fe68594c",
          "tests/test_meta_xr_simulator.py": "42ffe414eb601f2f455271f5a5cc50af33482a37474e09207fc2178f50185316",
          "tests/test_kit1103_migration.py": "434aecbd0ff4419fb8314e9bc2d00991be18f6ebe3186fe11b8f4784f1003621",
          "docs/XR_META_SIMULATOR.md": "d9af212dc62c9f3de3d25f489b70593d9b7e5fd3579165e82e4207313eeabb7c"
        },
        "proposal_root": "docs/qa/evidence/TASK-0028/owner_override_3_20261003/implementation/moving_anchor_proposal/files",
        "approved_correction": "One initial public teleport: separately validated manifest ego Xform native anchor with unchanged validated ego.camera initial world view. No zero-navigation callback, new settings or per-frame pose setter. Minimal getattr task-identity guard for already-untracked late done callback; still-owned failures unchanged.",
        "native_assertion_reconciliation": "Native anchor must equal the single validated ego role; driver_path, initial camera view and camera-local offset remain the existing ego.camera role. No either-path allowance. Real moving-driver/eye composition and rendered cockpit-follow remain required.",
        "pin_reconciliation": "Preserve historical source snapshots and assertions; retain the predecessor efd8 adapter against the immutable additional3 before_source copy and pin the live candidate to the exact Root-reviewed successor SHA. No dual-hash whitelist or exception.",
        "focused_tests": [
          "test_moving_ego_anchor_retains_driver_camera_initial_view",
          "test_moving_ego_anchor_rejects_invalid_role_or_hierarchy",
          "test_late_stop_done_ignores_untracked_task_preserves_owned_failure"
        ],
        "validation": "Retain all prior154 obligations; run required frozen readiness and affected adapter/migration validation. Reuse provenance-valid unrelated prior PASS; independent QA begins at failed XR-on carry, then affected lifecycle/reconnect and existing NOT_EXECUTED Task3 checks only. No prior full QA replay by default. Actual visible carry required; mocks/metadata are insufficient.",
        "protected": "Task2 and all previous evidence/anchors; source USD/ISO/physics/scenarios/TOR/HMI/logging/scientific behavior/governance; runtime/vendor/GPU/dependency baseline; all unchanged lifecycle/settings/one-initial-view contracts.",
        "cycles": "Original3/3 TRIPPED, additional1 FAIL and additional2 FAIL preserved. Exactly owner additional3 active; no additional cycle/task. Manual input requires owner approval."
      },
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE3-TEST-EXISTS-1",
      "verification_type": "test_exists",
      "target": "tests/test_meta_xr_simulator.py#test_moving_ego_anchor_retains_driver_camera_initial_view",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE3-TEST-PASS-1",
      "verification_type": "test_passes",
      "target": "tests.test_meta_xr_simulator.MetaXRSimulatorTests.test_moving_ego_anchor_retains_driver_camera_initial_view",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE3-TEST-EXISTS-2",
      "verification_type": "test_exists",
      "target": "tests/test_meta_xr_simulator.py#test_moving_ego_anchor_rejects_invalid_role_or_hierarchy",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE3-TEST-PASS-2",
      "verification_type": "test_passes",
      "target": "tests.test_meta_xr_simulator.MetaXRSimulatorTests.test_moving_ego_anchor_rejects_invalid_role_or_hierarchy",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE3-TEST-EXISTS-3",
      "verification_type": "test_exists",
      "target": "tests/test_meta_xr_simulator.py#test_late_stop_done_ignores_untracked_task_preserves_owned_failure",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE3-TEST-PASS-3",
      "verification_type": "test_passes",
      "target": "tests.test_meta_xr_simulator.MetaXRSimulatorTests.test_late_stop_done_ignores_untracked_task_preserves_owned_failure",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE4-DESKTOP-ROUTING-AUTHORITY",
      "verification_type": "value_equals",
      "target": "docs/qa/evidence/TASK-0028/owner_override_4_20261004/orchestrator/desktop_routing_authority.json",
      "expected": {
        "schema": "task3_desktop_routing_override4_authority_v1",
        "task_id": "TASK-0028",
        "approval_reference": "2026-10-04-researcher-approved-xr-task3-extra-cycle-4",
        "owner_authorization_path": "docs/qa/evidence/TASK-0028/owner_override_4_20261004/orchestrator/owner_authorization.md",
        "owner_authorization_sha256": "d8327b652b46798ecf5835edabc219d0ae9bf4f3ca8c0ea3093f60a95c224ce2",
        "design_path": "docs/qa/evidence/TASK-0028/owner_override_4_20261004/research/desktop-render-routing-design-r1.md",
        "design_sha256": "acc88f190c444a2491cd7d50b495bb003970ba3f7f0f38d81b8aa9656b9163d5",
        "scope_before_sha256": {
          "tools/launch_kit1103.py": "c9961b8f1018756c6700ab8eed0102c2ac585ab66b1eb2e776fbb70a5f053ebb",
          "tests/test_kit1103_migration.py": "434aecbd0ff4419fb8314e9bc2d00991be18f6ebe3186fe11b8f4784f1003621",
          "docs/XR_META_SIMULATOR.md": "d9af212dc62c9f3de3d25f489b70593d9b7e5fd3579165e82e4207313eeabb7c"
        },
        "scope_approved_sha256": {
          "tools/launch_kit1103.py": "edbf77ac80c6ad1f5dde727718d6bc511d2ab64cd43523d224407d02c6e1f9de",
          "tests/test_kit1103_migration.py": "abda9a736e341238918e26fa4bf994658205f4fb70329cccd4da85c43694a902",
          "docs/XR_META_SIMULATOR.md": "cebe0c3de5f91dfb68c8f92aa17ccdf56c7282da6689b9995c0003ae0e39b0fc"
        },
        "proposal_root": "docs/qa/evidence/TASK-0028/owner_override_4_20261004/implementation/desktop_routing_proposal/files",
        "approved_correction": "Append exactly one --/app/hydra/renderSettings/saveUsdAttributes=false argument only to the explicit Kit1103 desktop launch. XR argv, apps, receipts, runtime packages, scientific source and old1102 launch stay unchanged.",
        "native_assertion_reconciliation": "New explicit migration desktop process must read exact boolean False at startup and through existing guards. Old inherited True evidence remains historical. Direct app/schema defaults still True. No either-value exception. Authored source ISO default100, local camera/edit target, complete source and science checks remain mandatory.",
        "validation": "Preserve all161 obligations. Rerun affected migration/unit validators and frozen gate, then independent failed desktop source boundary first and existing unfinished12cases. Reuse valid unchanged XR carry/stereo/head/cleanup proofs; no broad prior QA replay. Actual source preservation and ordinary usable desktop rendering required; argv alone is not proof.",
        "protected": "Task2 and prior Task3 evidence/history; USD/camera ISO source values, physics/scenarios/TOR/HMI/logging semantics/governance/vendor/GPU/runtime baseline; no manual rewriting or private APIs. Manual keys require owner approval.",
        "cycles": "Original3/3 TRIPPED, additional1/2/3 FAIL immutable. Exactly additional4 active; no next cycle or task.",
        "focused_tests": [
          "test_desktop_migration_routes_render_opinions_at_startup",
          "test_desktop_routing_does_not_change_original_or_xr_launch",
          "test_desktop_routing_override_is_unique_and_nonpersistent"
        ]
      },
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE4-TEST-EXISTS-1",
      "verification_type": "test_exists",
      "target": "tests/test_kit1103_migration.py#test_desktop_migration_routes_render_opinions_at_startup",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE4-TEST-PASS-1",
      "verification_type": "test_passes",
      "target": "tests.test_kit1103_migration.Kit1103MigrationTests.test_desktop_migration_routes_render_opinions_at_startup",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE4-TEST-EXISTS-2",
      "verification_type": "test_exists",
      "target": "tests/test_kit1103_migration.py#test_desktop_routing_does_not_change_original_or_xr_launch",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE4-TEST-PASS-2",
      "verification_type": "test_passes",
      "target": "tests.test_kit1103_migration.Kit1103MigrationTests.test_desktop_routing_does_not_change_original_or_xr_launch",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE4-TEST-EXISTS-3",
      "verification_type": "test_exists",
      "target": "tests/test_kit1103_migration.py#test_desktop_routing_override_is_unique_and_nonpersistent",
      "required": true
    },
    {
      "requirement_id": "XR3-OVERRIDE4-TEST-PASS-3",
      "verification_type": "test_passes",
      "target": "tests.test_kit1103_migration.Kit1103MigrationTests.test_desktop_routing_override_is_unique_and_nonpersistent",
      "required": true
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

### Repair2 resumed: owner-approved Kit110.3 migration research

Section24 resolves the prior protected-baseline boundary; same repair2/3, third unused. New acquisition-only plan `research/kit1103_migration/phase-a-acquisition-plan.md` SHA b38aad05417303ff619d186015ad5f87e5c24a3dd64426435d57283f58c998eb is frozen by root section25. Official public AppTemplate commit0a1c5e8d9b87decf77c59e5d3c8b79d2b56ec1de declares110.3.0 feature Windows kernel; exact official Packman ZIP HEAD200/no kernel login blocker. Side-by-side target preserves modified original110.2 checkout/runtime. Packman pull only precedes any build/precache/launch/source correction; shipped public routing value/type remains pending static receipt, not guessedFalse.

Staged migration design `research/kit1103_migration/migration-design-staged-r1.md` SHA72c344201788eb8e5a202a6b34783fe1722caed25a43bbc6504c6abbbde68668 proposes additive110.3 app copies/locks/provenance and explicit migration launcher/test scope, preserving original app bytes/Task2/105 anchor. Exact target dependency versions, Python/ABI/driver file and OMPE-79040 contract must be inspected before phaseB freeze/implementation. Full desktop/scientific native regression precedes XR; no old runtime QA/exception automatically transfers. Meta stays pinned. Research status RECOMMEND_DESIGN_REVIEW for acquisition; production routing awaits evidence. No acquisition/native launch/production/vendor/global runtime change by Research.

### Kit110.3 phaseB candidate and baseline authority handoff

Completed phaseA2 receipt now closes the actual graph input:204 resolved packages/18,236 file hashes, two official locks and resolver naturalexit0; protected old runtime, six Task3 files and prior evidence preserved. `research/kit1103_migration/phase-b-production-design-r1.md` SHA d220afa051dc892aa4db4d6060a5961a90e1177cf32f47858b0bb68d075db734 recommends nine exact project files and eight supplemental named tests, additive app0.1.1 pair/provenance and opt-in launcher, process-specific exactboolFalse startup routing, public runtime/schema/graph guards before native acquisition and original nineteen-setting/once-anchor/source/cleanup protections. Public110.3 release OMPE-79040 plus resolved viewport utility2.1.0 source300–310/tests421–497 and independent actions/menubar branches establish False/session routing. The schema1.0.3 helper retains its debug-only comment; no claim identifies the native ISO writer or proves every operation respects the switch. ISO source preservation and actual stereo remain independent runtime gates. No Research production edit/runtime activation occurred; Root review/frozen supplemental authority controls Implementation.

`research/kit1103_migration/desktop-service-binding-design-r1.md` SHA081f4cfbbb8a6ecf2d1740d3eefe8b0d9627a5430261507c8a374b784d28e274 remains unchanged; Root section27 approves its automatic public factory option during exclusive quiescent UI admission. `baseline-numeric-authority-r1.md` SHA b068d3ae01f7603a056d0dcceb39b80c088cc80298ad70cbe99747f112ac8b95 records exact scientific config/event/controller/traffic authority and optional fresh unchanged110.2 desktop-only reference using the same sole public-service factory before110.3 comparison. Existing controller deadband is not a cross-version physics tolerance; measured repeat variability is evidence, not automatic new-baseline acceptance. No missing historical trace blocks otherwise meaningful exact semantic/runtime checks. Same incomplete repair2/3, third unused; RECOMMEND_DESIGN_REVIEW.

### Final normal repair3: shared-profile dependency failure design

Manifest30 dispatch counts repair3/3 once; signed repair2 desktopENVIRONMENT_ERROR remainsFAIL, not established scientific regression. New `research/kit1103_migration/repair3-isolation-and-vehicle-design-r1.md` SHA10733ab26645aeceb1be4f71fb3b3c2a0eb17f809768736e6274030b4c22cf00 proposes staged external-only A3 supported resolution before six mandatory migration-file edits (plus exact test_meta fixture if needed). Cached official110.3 registry metadata SHAa6aaca711c348c085fa6cbaa7f751a6bada3be7d409d0f1cd5a55478b89aff02 publishes Windowsrelease/cp312/USD25.11 vehicle110.3.2 with exact matching PhysX/property.physics/demos/UI110.3.2; exact published archive HEAD200/8,033,438bytes, no Research download/install. Root reviews complete old204/new graph/lock/source/API/preservation receipt before production freeze; no silent vehicle omission or hand-mixed packages.

Public Kit configuration/Tokens support a single pinned new portable root for persistent app data/cache/logs while acknowledging global content caches/shared config paths; old shared profile stays untouched and current pre-next-launch hash is recorded, missing pre-failure bytes remainUNKNOWN. Original two app/folder substitutions remain exact prefix, followed only by approved portable-root suffix. Public ClientLibrary supports child-only Hubdisabled; default migration desktop currently lacks this override, whereas Task3 already has it. No reset/delete/restore/default suppression, sourceUSD/ego/scientific/viewguard/vendor/global/Task2 edits. Two additional exact migration test names cover profile/env isolation and coherent vehicle graph; eight existing tests/105+127 ancestor anchors/history remain preserved under explicit Root successor authority. Full baseline-first scientific/source/cleanup QA must precede Meta; no static compatibility, ISO cure, stereo or natural-cleanupPASS claim. RECOMMEND_DESIGN_REVIEW; Research has made documentation/section7 changes only.

### Repair3 Pre-QA registry junction lifecycle correction

Current PRE_QA_NOT_READY is an ordinary project-owned profile validator incompatibility, not a new native QA repair/verdict: launch_kit1103.py104/118 recursively rejects the genuine NVIDIA-installed uiapp junction in the task-owned portable cache. New `research/kit1103_migration/repair3-profile-registry-junction-design-r1.md` SHAc0db2d0330e07d09eb7cf26f918a681be8b7221f1b090e3646f4b464e1cded8d proposes only launcher/provenance/migration-tests/doc changes. Public pinned registry cache.py134–156 uses omni.ext.create_link; actual native log records exact installation/startup. Permit only exact desktop/XR uiapp+00c488ae cache entries to canonical9c47f1d908b37db2 target, complete three-file current payload/manifest/license pins and two already approved generated raw variants. Root/ancestors/marker/unknown-link rejection remains; explicit no-follow traversal rejects target redirection, nested links and changed/additional package contents. Historical payload proof remainsNOT_CAPTURED;214 precache graph is unchanged and uiapp recorded separately as actual runtime resolution. Two named accept/tamper tests supplement existing guards under Root successor freeze. No profile deletion, vendor/meta/source/scientific/Task2 change, native launch or general-link exception. RECOMMEND_DESIGN_REVIEW; samecycle3/3 Pre-QA rework, source/scientific/stereo/cleanup acceptance unchanged.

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

### Kit110.3 migration phase A — static acquisition receipt

Same incomplete repair2/3, section24/25 approved acquisition plan SHA256 `b38aad05417303ff619d186015ad5f87e5c24a3dd64426435d57283f58c998eb` verified. Exact official clone/detached commit/Packman pull exit0; new side-by-side checkout `D:/ov/kit-app-template-llmpda-1103` at `0a1c5e8d9b87decf77c59e5d3c8b79d2b56ec1de`, new kernel junction only. Static acquired native build declaration `110.3.0+feature.371399.00c488ae.gl`, Python3.12.13/cp312, Carbonite210.3.2/OpenUSD25.11/CUDA12.8/declaredRTX payload and complete available88dependency/3core-extension metadata recorded. Actual renderer/XR/PhysX graph and session-routing contract not yet resolved; no inferred flag/type/ISO behavior.

New evidence only under `implementation/kit1103_migration/phase_a/`: README/static_receipt/archive_receipt/preservation before+after/process identities/raw acquisition logs. Root-approved exact official archive refetch retained outside project at new checkout `_verification/`; SHA256 `68f57d041a913069b87e7aefe2e8c47f3bf67fac66ec280940f3a67fc5855127`, bytes80539423, all4959 CRC/payload members match installed bytes. Original Packman temporary archive deletion and zero-byte completion marker honestly documented, not misrepresented as published checksum. Initial commented-driver strict-JSON collector failure retained, corrected raw text/hash NOT_PARSED receipt logged separately.

All1273 protected/all6 candidate/all230 priorTask3 evidence hashes unchanged; bounded331 oldcheckout/runtime files and217links match before/after, old110.2 HEAD/status/target preserved. Owner Meta3308 process birth/path/parent unchanged, no Kit/Hub. No project production/app/XR source edits, native launch/build/precache/lock regeneration/renderer control/registry/Meta action/acceptance claim in phaseA. Original105/anchor/tuple/expected canonical digest `31c304d94d52246ef13abed05c86aa142b6760e3ce6b8ed70b8515ee383b0cc7` untouched. `PHASE_A_RECEIPT_READY`; next dependency phase separately approved by Root, phaseB source freeze still pending.

### Kit110.3 migration phase A2 — isolated dependency resolution receipt

PHASE_A2_RECEIPT_READY under root section26/frozen planSHA5f17d76ecaa9f0565eaa422e54a6792ecd934d731aac03475f702a7ea09b6386. Evidence implementation/kit1103_migration/phase_a2/README.md preserves external-only app0.1.1/dependency=0.1.1 semantic copies, exact two registrations/config, official repo-deps pull exit0 and generated-lock semantics. Initial elevated official help blocked on inaccessible sharedUV; no shared deletion/ACL/cache repair. Supported child-only PM_PACKAGES_ROOT newcheckout/_verification/packman-isolated honored unchanged official bootstrap; root notified and supplied isolated-preparation authority. Official help/resolvedconfig exit0; actual1.21.4/public resolver preflight passed exact new unlinked cache and inherited arguments/child safeguards. First evidence $config assertion correction preserved separately, no cycle increment/tool bypass.

Unchanged official repo.bat precache_exts -c release -u exited0 after28.48s, exactly two resolver-only native commands with ext-precache-mode; external desktop/XR locks generated. Full204package/18,236fileSHA receipt and old212cached-config comparison record201ID/config differences. PhysX110.3.2, USD1.18.0/libs1.0.3, schema1.0.3, XRCore/OpenXR109.1.0+00c488ae, CloudXR6.0.8+109.0.2, Warp1.16.0; full native/Python/target/link/origin details retained. No source scene/simulator/Task3/XR profile/Meta activation or production edit. Research received exact public schema/viewport setting/session declarations; supported general writer/cameraISO contract and phaseBfreeze remain pending, no renderer value inferred.

After preservation matched331oldcriticalfiles/217links,1273protectedrows/sixcandidatehashes/230priorevidence and unchanged oldHEAD/status/runtime. Before/after process snapshot contains only unchanged ownerMeta3308; noKit/Hub remains. XR resolver birth observed; desktop birth/endpoints not sampled and explicitly NOT_CAPTURED, both official synchronous native exits/tool0 preserved. No forced cleanup. Same incomplete repair2/3/original105anchor/digest31c304d94d52246ef13abed05c86aa142b6760e3ce6b8ed70b8515ee383b0cc7 unchanged. Environment preparation only, no projectbuild/units/scientific/desktop/Meta acceptance or QA PASS. Root/Research phaseBdesign/freeze and independent baseline-first validation remain required.

### Kit110.3 migration phase B — READY_FOR_PRE_QA

Same incomplete repair2/3; section28 approved exact read-only design SHA256 `d220afa051dc892aa4db4d6060a5961a90e1177cf32f47858b0bb68d075db734`. Exactly five approved additions and four Task3 modifications implemented; final nine-file/prior-candidate hashes in `implementation/kit1103_migration/phase_b/source_checkpoint.json`. New explicit migration launcher/provenance and0.1.1 resolved apps preserve legacy argv construction; XR app adds only process-lifetime bool False routing. Strict supported public native build/hash/ABI/peer-path/setting guards precede singleton/callback acquisition and continue during viewing. All19 owned transient settings/lifecycle preserved, no routing restore to True. Production provenance is self-contained, SHA256 `0b5af1af0f31a78b671e1682af0ebf64a9226424a706aca3e4d3ccb0778e115e`, independent root/A2 authorities unchanged.

Official new-checkout `repo.bat build -r` exited0 without refresh; only resolver-mode native subprocesses. Root-approved isolated kernel target relocation verified all4959 kernel members and204 packages/18236 frozen files identical, staged apps match; old runtime untouched. Separate staging receipt preserves old/new target and exact bytes; package junctions compared by resolved target. Project/USD/application validators passed (USD text fallback disclosed), original9+new8 targeted tests passed, full discovery374 tests passed, source syntax/TOML/JSON passed. Two extension builds matched ZIP SHA256 `584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4`; all8 foundation/legacy/migration dry-runs exited0. Initial evidence-only archive-selection error and correction retained, no source defect or repair increment.

Final read-only checkpoint matched1273 protected/896 Task2/230 priorTask3 evidence/two unchanged config-init files/331 bounded old critical files/217 recorded links, oldHEAD/status/runtime unchanged. Final process snapshot contains only unchanged ownerMeta3308, noKit/Hub and no forced cleanup. PhaseB README records genuine shipped `get_extension_dict` package/packageId use and public full-version/hash API declarations; exact actual native getter formats and ISO/session writer behavior remain QA-owned, no native acceptance claimed. Root fresh127 gate pending with independently supplied canonical digest `d60c753418f1fac95fd103c78d9400633aab7c4601d0482bb6744a067000213d`; original105 anchor/digest `31c304d94d52246ef13abed05c86aa142b6760e3ce6b8ed70b8515ee383b0cc7` preserved. No commit/stage/push/merge/tag; `READY_FOR_PRE_QA` only.

### Final repair3 Stage A3 — acquisition receipt ready

Section31/frozen Research design SHA256 `10733ab26645aeceb1be4f71fb3b3c2a0eb17f809768736e6274030b4c22cf00` followed, same final repair3/3. Nine candidate files/project apps/provenance frozen and unchanged. Before exact external/project app-lock backups retained NEW `_verification/repair3/before`; current shared desktop/XR profile hashes and23 bounded config paths captured and preserved, pre-failure bytes remain UNKNOWN. Evidence-helper CRLF correction preserved separately, no cycle cost.

External NEW checkout only: exact vehicle110.3.2 dependency added to desktop app, then unchanged supported isolated `repo.bat precache_exts -c release -u` exit0 with two ext-precache-only native invocations, pruneFalse/Hubdisabled and verified non-reparse NEW cache root/ancestors. No project edits/B3/source scene/scientific/Meta activation. New complete214-package/20410-file receipt rawSHA256 `58c2eb230be7fc53750cdaa27a4412222a4869899db159964b76d7812ad6f13f`, ten added IDs and full lock changes recorded; all204 ancestor IDs retained, no replacements/removals or modified/removed frozen common files.1635 added common generated bytecode extras recorded honestly as differences from frozenA2, not attributed to this invocation. External app semantic comparison exact dependency/generated-lock delta only, XRFalse/version identity unchanged. Genuine public vehicle110.3.2 dependencies/API/default-input documentation sent Research; runtime input/physics not tested.

Preservation matches4959 kernel bytes/nine candidates/1273protected/230prior evidence/old331criticalfiles/217links/current23profilepaths, oldHEAD/status/target and Meta bytes unchanged. Only unchanged ownerMeta3308 remains in final process snapshot, noKit/Hub/forcedcleanup; births/endpoints not sampled. StageA3 evidence README and resolution_receipt under `implementation/kit1103_migration/phase_a3/`; no unrelated validations/build/nativeacceptance/QA PASS claimed. `PHASE_A3_RECEIPT_READY`, await Root complete graph review/successor freeze before B3. Original105/127 anchors/digests remain immutable, no stage/commit/push/merge/tag.

### Final repair3 B3 — READY_FOR_PRE_QA

Same final repair3/3, root sections32/33/frozen A3 graph and narrow actual Meta profile-entry approval implemented. Exactly seven approved files plus sole literal vehicle peer/path fixture changed; final entry/current hashes in `implementation/kit1103_migration/phase_b3/source_checkpoint.json`. Inverse-delta full-file hashes prove original nine Meta test assertions and legacy Meta argv/env/wait unchanged. Adapter remains `6c6c93c85fb357a1a06e913e36d155af4cba992e100620cf9af148d908a2b4d0`, no anchor/19settings/science edits. Exact A3 apps/214graph/20410file provenance copied, final provenance SHA256 `d72b249c243179a78d0d0740e3b480f96cab7a8aaf1345392b6cf05bb358c1a4`; ancestor provenance/evidence and independent authorities retained.

Migration prefix retains exactly two approved substitutions, exact portable-root suffix points NEW/_profiles/task3-1103; parent env copied with childHubdisabled, Meta runtime override preserved. Read-only admission rejects wrong/reparse/unowned roots; exclusive task marker created only for actual desktop/Meta launch after dry-run and beforePopen. Defaults preserved, no old-profile copy/reset/load suppression. New profile remained absent after eight dry-runs. Original eight migration tests strengthened plus two frozen new named tests; ten targeted+originalnine PASS, full376tests PASS32.661s, project/USD/application validators PASS (USD text fallback disclosed), syntax/TOML/JSON PASS. Initial raw-LF targeted failure/CRLF correction retained with exact frozen raw app hash and complete semantics still enforced.

Official newcheckout build-r withoutrefresh exit0; final staged apps/kernel4959members/package214IDs/20410files match, no graph drift. Two extension builds match ZIP584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4, all8dry-runs exit0. Final preservation1273protected/896Task2/230prior/eight source exact scope/two config-init/old331critical/217links/current23sharedprofilepaths unchanged; only ownerMeta3308 remains, noKitHub/forcedcleanup. Beforefailure profile unknown preserved historically. README retains exact receipts/limitations, no native/scientific/vehicleinput/Meta acceptance/QA PASS claimed and no stage/commit/push/merge/tag. `READY_FOR_PRE_QA`, production frozen for Root final133gate with independently supplied canonical digest `3d52110bd4b97a608bb302d00dba08a3906766e983806ad35658d90d4ac777a6`; original105/127/132 authority/history unchanged.

### Owner-approved exact QA metadata correction — DESIGN_BLOCKER / not ready

Section37 explicit researcher approval followed: verified before testSHA257e33ec4d5ab0da5923de20ae739a661f331655a26640d4ccf916ee62e2701b, approved final45b460adec399d310fe66c78c9d29a168ecaeb09bff3f1a653545571f721e111, diff4e7f14d3bdac095d8455c1fb2b1158a7c659968608568b10badf8ea2243c266a and root readonlyauthority11ce7862a4b5dea808f3cea7df0957533304c6684d98b230db4fee180c08bc31; copied exact proposed test file only. Original bytes/proposal/errors/checkpoints/gates preserved in new `implementation/kit1103_migration/qa_metadata_correction/` evidence. Metadata required/newnegative tests PASS; remaining22 raw rows remain strict, no production/cache edits.

Affected discovery11tests in19.361s and full377tests in33.552s both exit1 with exactly two errors: existing command-prefix/profile-isolation tests encounter unchanged launch_kit1103.py118 recursive profile-reparse rejection. Prior native registry installation created legitimate task-owned-profile uiapp package junction attributes1040 resolving to globalcache uiapp9c47f1d908b37db2; launcher rejects it at104, blocking supported repeat command/launch. This is separate from approved metadata predicate, cannot be repaired under test-only scope. Root notified immediately; no bypass/mock exception/junction removal/markerreset/production change attempted.

Separate completion helper preserved initial affected-run failure and ran authorized fullsuite; receipt proves otherseven B3 candidates/adapter unchanged and1273protected/230priorTask3/896Task2 hashes match. No native launch/build/dryrunrepeat/stage/commit/push; same3/3, zero additional cycle and no ImplementationQAverdict. `READY_FOR_PRE_QA:NO`, `DESIGN_BLOCKER` routed Root for admission-contract classification/authority.136 frozen successor expected canonical85bf0b54455ef68012c7957690b506f731a1c181e0a26f99672f0168d9498124 and predecessors untouched; no gate or native readiness claimed.

### Approved profile registry admission correction — READY_FOR_PRE_QA

The approved same-cycle four-file correction is complete and frozen: `tools/launch_kit1103.py`, `apps/kit1103/application_provenance.json`, `tests/test_kit1103_migration.py`, and `docs/XR_META_SIMULATOR.md`. Exact root-approved provenance SHA `2ff26dbe769d44e7c04fcac47ad6dcd42b4cf3a5a3de8847b9f7dbf969e46151` adds only the pinned profile registry policy to the unchanged 214-package graph/4,959 kernel-member pins. Only the two exact alias directory junctions are admissible; plain copies, unknown links/tags/targets and payload/identity drift fail closed. Marker/root/ancestor guards and no-follow traversal remain; repeated admission and dry-runs do not create or mutate profiles.

New evidence is `implementation/kit1103_migration/profile_registry_correction/README.md`, `checks_receipt.json`, and `source_checkpoint.json`. Corrected targeted13 PASS19.325s, full379 PASS35.899s, original9Meta tests, project/USD/application validators, two identical deterministic ZIP builds and all8dry-runs PASS. Initial cmd fixture-path failure remains preserved separately. The owner-approved metadata helper, original preservation method, negative metadata test and constants remain exact against approved45b460 source; original test names and assertions remain, with only two authorized new profile tests. Other four B3 candidate files and adapter are unchanged; 1273protected/896Task2/230priorTask3/331oldcritical hashes match. Existing owned marker bytes are unchanged. The single previously approved generated-metadata raw mismatch is explicitly retained; other22 shared-profile raw hashes match.

`READY_FOR_PRE_QA`; source frozen for independent QA. Root reports fresh141 gate PRE_QA_READY141/141 using independently supplied canonical digest `2b68f69478feae079d3f774b4f4e9fb1317bfdf03cf0f7cf44bde87b57b510d0`. Implementation did not run the gate or native acceptance, and made no application/adapter/scientific/vendor/registry/profile-setting edit, staging, commit, push, merge or tag. Prior blockers/findings/anchors remain historical records. Same repair3/3, zero additional cycle; native acceptance remains QA-owned.

### Owner override1 initial-view implementation — frozen / historical assertion blocker

Approved initial-view design0d8908... and Root authority3332bf... implemented only extension.py, test_meta_xr_simulator.py and developer doc. Frozen hashes are adapter `c10633ece83077f3c8034a6ebdb1695ff27668b9997771ac138f22f0e929d0ea`, tests `65e8d531561c770113926a89e493e7e3e2ec7472cee321309cffdd326e41c88c`, doc `a5662110f15cc9622c4f7c1536e7a28792efba5de34de53877ff6a672960da3e`. One initial teleport owns its attempt before calling; output confirmation and public calibration_count are separate without a second teleport. Pre-output session/head/XR/viewport loss and post-confirmation output loss require explicit restart. All nineteen settings/source/helper/native-inactive cleanup contracts remain unchanged.

Evidence is `owner_override_1_20261003/implementation/initial_view/`. Affected13 tests PASS4.636s, eight original methods remain exact ASTs and only approved obsolete initial display prerequisite was reconciled; four fixed tests added. Source checkpoint proves six other candidates and1273protected/896Task2/230prior/331oldcritical unchanged. Validators/USD/application, deterministic ZIP and eight dry-runs PASS. Required full383 discovery ran36.755s with382PASS and one historical preservation assertion FAIL: unchanged migration test205 still requires old adapterSHA6c6c93... from B3 authority. Raw failure/helper termination preserved; no migration-test/authority bypass/edit made. `DESIGN_BLOCKER`, `READY_FOR_PRE_QA:NO` pending Root's narrow historical assertion reconciliation; three sources remain frozen. Independent150 gate expected canonical `e67249dec1d4165bdd1decd58a48540d07321b71de1ef91b2a154fe0017fbb01` supplied by Root remains untouched. No native acceptance/launch or commit; historical3/3 unchanged, same ownerextra1/1.

### Owner override1 exact historical pin reconciliation — READY_FOR_PRE_QA

Section51 exact fourth-file proposal applied byte-for-byte: migration test SHA `a3c429e460eb6e76448547ce2d81ec7d6baae471d5a9ca550791306568a59fc7`, independent authority rawSHA `b205d88abc135dcbe0aa921ed85a71bd4c20631fee33ad16b1020ec2d43243e8`. Historical B3 adapter snapshot remains checked against old authority; live adapter has strict literal c10633... pin, with no dual-hash allowance or other assertion change. Three lifecycle sources remain frozen at c10633.../65e8d.../a56621...; no other source edit. Prior failed383/full log and historical blocker record remain unchanged.

Final migration13 PASS20.000s, full383 PASS36.885s, affectedMeta13 PASS4.636s. Required project/USD/application validation, deterministic baseline ZIP and all8dry-runs passed against unchanged production; no redundant packaging repeat after exact test-only copy. New completion README/checks/sourcecheckpoint/diff are `owner_override_1_20261003/implementation/initial_view/pin_reconciliation/`. Exact four-file scope/five other candidates and1273protected/896Task2/230prior/331oldcritical preservation proved; all migration method names and metadata guards retained. `READY_FOR_PRE_QA`, four sources frozen for Root successor151 independent gate and QA. Implementation did not run/generate gate or native acceptance, and made no app/launcher/provenance/Task2/helper/scientific/vendor/settings/registry edit, staging/commit/push/merge/tag. Same ownerextra1/1, historical3/3 unchanged, no additional cycle.

### Owner additional cycle2 metric scale correction — READY_FOR_PRE_QA

Section59 reviewed four-file scale correction complete and frozen. Production is exact Root proposal SHA `efd8e11834e93d19658be6a6b168ca483923af9e95a30b6bd492e8ec0dffdbc5`: only scale/relativeFalse→True, retaining factor/value1.0/sourceMPU.01 and all initial-view/output/source/19-setting/lifecycle bytes. Migration test exact proposal SHA `785251e3c74a5bbfe5d8ee16ad65d23d90ddbad515e7f85550e106be41acc262` preserves old snapshots/current pin. Meta test SHA `b84424465c7c135e157abb252f726200f2336c9450e94d627aa58852328084b0` adds only fixed metric-stage scale method; all existing13 methods/harness ASTs exact. Doc SHA `23f60a67c8ac55d741cfd45a300903b15b14d0c404fd483313b843e9153f2662` explains requested scaling without claiming untested gain or shutdown repair.

New evidence `owner_override_2_20261003/implementation/metric_scale/` records affectedMeta14 PASS4.833s, migration13 PASS20.541s, full384 PASS37.350s, required project/USD/application validators, deterministic unchanged ZIP and all8dry-runs PASS. Focused test independently checks strictTrue/float1.0 in both native mappings, writes-before-enable,19owned, pending-disable retention, prior values/absence restoration and external scale preservation. Source checkpoint verifies exact one-bool production delta/five other candidates/1259priorTask3/1273protected/896Task2/331oldcritical preservation; initial evidence-helper short-name collision preserved and corrected only with qualified AST bookkeeping, zero cycle cost.

`READY_FOR_PRE_QA`, four sources frozen for Root154 gate using independently supplied canonical `91ca90c1b20b2b3e69569e022e0de908edf3742c228fec33bf0531bbaf350bf5`. No Implementation native launch/gate/acceptance, sourceUSD/physics/vendor/Task2/app/launcher/settings/governance edit or staging/commit/push/merge/tag. No shutdown patch established. All existing acceptance remains QA-owned. Exactly owner additional cycle2 ACTIVE, automatic3/3 and extra1 FAIL/history preserved; no scope expansion or further cycle.

### Owner additional cycle3 moving ego anchor — READY_FOR_PRE_QA

Root authority rawSHA `e8dc205a4596437bbe714cf4e3e8a41ee98eaa22bb717ce43ee6f9aaaad432f0` verified and exactly four frozen proposals applied: adapter9f5f274.../Meta tests42ffe414.../migration434aecbd.../docd9af212..., full hashes in `owner_override_3_20261003/implementation/moving_anchor/source_checkpoint.json`. The sole initial teleport uses separately validated manifest ego Xform plus unchanged DriverCamera initial world matrix. Existing source/19-setting/output/loss/cleanup contracts remain; minimal getattr late-done identity guard ignores only untracked callbacks and preserves owned failures. No navigation/settings/callback/helper/sourceUSD/scientific/vendor/dependency addition.

Affected Meta17 PASS5.874s and migration13 PASS19.467s (30 total), project/application validation PASS. Exact source checkpoint matches1932priorTask3/1273protected/896Task2/331oldcritical, five other candidates and all59 effective baseline packaging inputs against unchanged ZIP584fc...; app/runtime/provenance214/helper inputs unchanged. Per approved delta validation, prior384 full/build/USD/eight-dry-run evidence is referenced with unchanged inputs for independent Root/QA reuse review, not replayed or self-certified. All old test methods retained, only approved exact target predicates reconciled, three fixed tests added; all historical pins/failures/negative navigation results preserved.

`READY_FOR_PRE_QA`, four sources frozen. Root reports actual161 gate PRE_QA_READY161/161 exit0 and resumed independent affected QA, anchored by supplied canonical `b07d7f492cc878f0e3be2561487d6cd3c6bbae3bee5ee32e3e96f6c669fc2de8`. Implementation performed no gate/native acceptance/launch, previous QA replay/manual input, commit/stage/push/merge/tag or further cycle/task. Native carry and remaining existing acceptance remain QA-owned. Original3/3+extra1FAIL+extra2FAIL unchanged; exactly owner additional3 active.

### Owner additional cycle4 desktop startup routing — READY_FOR_PRE_QA

Exactly three Root-frozen proposal bytes applied: launcher edbf77ac.../migration tests abda9a73.../developer doc cebe0c3d..., full hashes/diffs in `owner_override_4_20261004/implementation/desktop_routing_proposal/proposal_receipt.json` and current `desktop_routing/source_checkpoint.json`. The explicit migration desktop constructor adds exactly one final startup `--/app/hydra/renderSettings/saveUsdAttributes=false`; complete XR argv, original110.2 constructor, direct app/vendor defaults, adapter and214-package graph remain unchanged. Three fixed tests pin the historical public pure constructor and verify the sole desktop delta, XR equality, unchanged input/environment hashes, uniqueness/nonpersistence and no dry-run process/profile creation. Existing exact prefix/tail/source/metadata/ownership assertions remain.

Migration16 PASS107.645s; required affected project/application validation PASS, all exit0. Source checkpoint verifies2556priorTask3/1273protected/896Task2/331oldcritical, six other candidate hashes and59 effective packaging inputs against unchanged deterministic ZIP584fc...; prior384 full/build/USD/eight-dry-run receipts are pinned for independent reuse review, not replayed under Root-approved delta validation. New evidence only `owner_override_4_20261004/implementation/desktop_routing/`; previous failures/proposals/source copies are preserved.

`READY_FOR_PRE_QA`, three sources frozen for Root168 gate using independently supplied canonical `b19fe0e63edaca6003efb54014500da2532fca93b5db24358558c02fee920533`; Root authority rawSHA `9c4c0eaed230dbf81cc07d3b5bb9561d1a0468d495d836a79bbb49018f81adf2` verified. Implementation performed no gate/native launch/acceptance, previous QA replay/manual input, sourceUSD/scientific/vendor/adapter/app/registry mutation, commit/stage/push/merge/tag or new cycle/task. Native effective boolFalse, authored ISO100 preservation and remaining acceptance are QA-owned and NOT_EXECUTED here. Original3/3+additional1/2/3 FAIL unchanged; exactly owner additional4 active.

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

### Kit110.3 migration baseline-first QA preparation — no execution

Prepared `qa_repair_2/kit1103_preparation/baseline_first_plan.md` under owner migration approval section24.
Kit/dependency/baseline change requires full applicable independent regression; old110.2 native PASS/exception
provenance is historical, not new-runtime PASS. Fresh offline/app checks, default visible desktop smoke, full
StudyService/physics/traffic/TTC/TOR/HMI/logging/reset/provider/lifecycle regression and baseline edges must PASS
before Meta activation. Then all original authored-ISO/canonical-source/both-eye delivery/head-isolation/real
vehicle carry/settings/callback/shutdown/desktop-after/edge criteria remain mandatory.

Plan identifies immutable original105 application/provenance/launcher/general-QA protections and required additive
new app/runtime/dependency/routing/regression authority. Existing110.2 locks/PhysX110.1.1 cannot establish110.3
compatibility; supported new identity/deltas await Research. No old exception automatically transferred, no source
disk-only/composed-ISO-only substitution. Required owner physical input remains pending smokePASS; no synthetic
Meta setter/native UI bypass. No execution/launch/gate/test/production edit/verdict; prior evidence untouched.
Resume existing incomplete repair2/3, no increment, awaiting reviewed design/Implementation/fresh Root trust gate.

### Kit110.3 concrete desktop probe preparation — unexecuted

New `kit1103_preparation/desktop_regression_probe.py`, `desktop_regression_runner.py` and
`desktop_probe_requirements.md` prepare eleven exact saved Scenario/Condition cases through supplied sole public
StudyService, immutable inputs and unique normal QA log identity; no service constructor/private assembly call.
Old TASK0024 fixture edits triggers/logger/Condition/backend internals and cannot be replayed wholesale as
unchanged-science proof. General Kit probe proves timeline/stage only; traffic tolerance provenance is scope-limited.
Normal live service getter is absent; Root has not approved `_ensure_manager`. Borrowed normal owner binding or
explicitly proven exclusive public assembly awaits review; owner Connect fallback only when app ready.

Scientific numeric/reset references, exact phaseB runtime/argv/supplemental gate, config/provider/lifecycle/edge
subfixtures and owner physical-input/HMI proof remain explicit preparation gaps; code refuses missing admission
and full-suite execution. No invented tolerances, transform/physics writes, logger module patch, old exception
transfer or partial-PASS substitution. Independent raw source/ISO/disk/cleanup collection remains required.
No tests/native/gate execution or verdict; prior artifacts/protected files unchanged, repair2/3 unchanged.

### QA migration public-only binding supplement (preparation only)

Prepared NEW qa_repair_2/kit1103_preparation/public_exclusive_binding_r2.py, desktop_regression_supplement_r2.py and public_binding_integration_r2.md under Root's narrowed public-only admission instruction. Exact Research binding plan SHA081f4cfbbb8a6ecf2d1740d3eefe8b0d9627a5430261507c8a374b784d28e274 independently verified. Exactly one public ScenarioEditor plus zero exact service/runtime/manager objects before one default public factory; full owner identity checks before controls, public editor/stage checks at main updates, independent QA-owned finally cleanup. No private project attribute access/helper call/editor assignment/vendor probe in applied helper.

Two automatic approval-review rejections of unexecuted private-field drafts preserved in new integration note; no files from those rejected patches, no candidate defect/cycle cost. Earlier drafts unchanged; Connect wording corrected only by supplemental PREPARE WARNING erratum. Root-authorized isolated NEW-helper syntax checks and8 fake-object self-checks PASS (not candidate QA). Numeric references, remaining config/provider/edge/physical-input fixtures, explicit callback/worker/logger/finalownership readers and fresh migration gate/dispatch remain pending. No tests of production, native app, Meta, browser or Pre-QA execution and no new QA verdict. Repair2/3/root state untouched.

Final preparation supplement also rejects non-detached cleanup values per-field while preserving later checks; earlier8-test results unchanged, new final9 isolated helper self-checks and final syntax receipt PASS. This is probe preparation only, not candidate QA or new cycle.

### Independent Kit110.3 baseline-first QA — repair2 FAIL

Signed Omniverse QA Agent /root/qa at qa_repair_2/kit1103_acceptance/qa_verdict.json; readable qa_report.md. Same repair2/3, no QA counter/routing change. Independent frozen127/127 gate using separately supplied canonical digest d60c753418f1fac95fd103c78d9400633aab7c4601d0482bb6744a067000213d, validators/full374units/two deterministic builds/eight dry-runs PASS. Protected1273+prior230+candidate9 hashes and branch/refs match.

Tier2 desktop smoke FAIL/ENVIRONMENT_ERROR, clean_native_dependency_resolution, run20261003T195646323197Z-ddfd7a7449334c3c96e6efbc1b5a504f/Kit27392. Raw kit_run.log487: inherited shared llmpda.sim/0.1 profile autoload omni.physx.vehicle110.1.1 requires PhysX110.1.1, conflicting new110.3.2 enable list; fallback drops autoload entries but does not waive the Error. Current shared user config/hash copied; before snapshot/hash NOT_CAPTURED, no reset/delete/restore. Actual native Kit/hash/ABI and five enabled desktop peer IDs/paths matched, required scene/all six traffic roots loaded. Scientific trial/physics trajectory not exercised, no scientific-regression inference.

Separate QA TEST_ERROR cost0: nonexistent fingerprint.verify call; original helper/used_run/raw error preserved, NEW desktop_smoke_probe_compare_corrected.py plus exact diff/syntax/public API receipt prepared without native rerun. Loaded canonical/ISO/edit-target/timeline-play/reset evidence remains NOT_CAPTURED; disk closure independentlyPASS. Actual timeline inactive, stage closed, QA2->0; naturalKitexit1 retained, not0PASS. Hub14520 persisted beyond30s/three listeners (actual cleanupFAIL). Root-authorized exact-identity post-FAIL housekeeping verified no other Kit/client/child; final31-owned-birth audit remaining[]/endpoints[], ownerMeta3308/registry unchanged. Forced housekeeping never naturalPASS. No110.2 exceptions transferred. Full desktop11+legacy/provider/config/edge and Meta stereo/head/driver/desktop-after NOT_EXECUTED after failing smoke. Return to Root for profile/Hub review and protected-desktop stop boundary; no further native run, production fix or governance change by QA.

### QA repair3 remaining fixture preparation — no execution

Prepared NEW qa_repair_3/preparation/remaining_fixture_plan.md and fixture_input_hashes.json (32 read-only source/config/scenario/condition/contract references). Preserved signed repair2FAIL unchanged. Plan separates already admitted eleven saved+legacyNone trials from Root-reviewed configuration/provider/adversarial/lifecycle cases; public StudyService facade only, unchanged scientific inputs/timings/logger root, exact semantic predicates first with no invented PhysX tolerance. Concrete round-trip/Save-As nonoverwrite, fixed/prepared/live request isolation, delayed/rejected responses, repeated reset/abort/disable and HMI/reset/logging/re-enable coverage maps to existing Test Matrix. Existing TASK0024 private/shortened/logger-patched harness is not replayed.

Pending review: exact QA-derived external condition/response bytes and loopback operator fixture, public binder method additions, any selected-traffic recipe and supported world/callback/worker/logger release readers. No large fixture code generated while vehicle/package availability is unresolved. Missing historical numeric trace alone is not a defect; missing release/physical/UI proof remains explicit. No tests, native, provider server, browser, production or gate execution and no new verdict. Final repair3/3 is Root-counted; QA preparation costs0 and changes no routing/counter/history.

QA preparation erratum (uncounted, no execution): NEW qa_repair_3/preparation/raw_none_and_world_guard_erratum_r1.md preserves original remaining_fixture_plan.md and withdraws inferredDEFAULT after priorcases. Public prepare_trial rawNone retains actual activeCondition; reset does not assignDEFAULT. Restore m7 legacycase, explicitly select pinned fixed_visual_only through public idle prepare_trial, read full public warning_preparation_sources Condition, then prepare same unchangedm7 withNone and verify retention before one trialrun. Freshdefault is optional separate observed fresh-admission case, never inferred fromreset. No-world-mutation comparisons distinguish ongoing same-control scientific motion from provider effects; missing attribution is UNKNOWN/NOT_CAPTURED, no invented tolerance or stationary-world assertion. No tests/native/gate or largefixture generation; Rootcounter/history unchanged.

### Final-cycle repair3 progress — independent QA held after collector attempt

Independent Tier1 PASS: frozen133/133 with externally supplied r3 digest,376 units, validators, deterministic builds and eight dry runs. New evidence `qa_repair_3/acceptance/held_progress.md` records actual portable profile and vehicle110.3.2 proof. The first native attempt contains a preserved QA TEST_ERROR, corrected only in separate helper revisions (project-cycle cost0). Exact34 owned birth identities/endpoints are absent; Meta owner preserved. Poll exit code NOT_CAPTURED and stage-close timeout retained, no inferred cleanup PASS. Both old user configurations match, but one shared generated-metadata row changes Kit-hash ordering through a junction into the global extension cache. Exact diff/path identity preserved. Root explicitly holds rerun for obligation classification; no candidate verdict or scientific/stereo acceptance is issued. Frozen1273+230+8 files match after the attempt.
### Shared metadata assertion — review-only proposal

QA proposes TEST_ERROR classification for the single canonical uiapp generated-metadata raw-order assertion based on installed NVIDIA registry list(set) regeneration and exact preserved two byte variants. `qa_repair_3/acceptance/metadata_assertion_proposal.md/json` and proposed test/wrapper diffs retain original raw FAIL, all23 existence checks, allother22 raw hashes, exact logical/canonical junction endpoint and baseline digest. Unknown bytes/member/archive/otherfield/path changes remain rejected; additive negative test proposed. No source test edit, test/gate/native execution or candidate verdict occurred. Missing prior full license/archive and junction birth/inode remain NOT_CAPTURED; original stage-close timeout and exit-code gap remain preserved. Complete native graph must enumerate actual enabled packages, including extras outside214, with explicit provenance rather than claiming receipt-subset equality. Awaiting Root review/additive freeze and Implementation test-only routing; no native rerun authority yet.
### Owner-approved QA correction — helper preparation complete, no launch

Owner approved exact metadata predicate; proposed source test routed by Root/Implementation, not edited by QA. NEW `qa_repair_3/acceptance/qa1_helpers_ready.json` pins prepared wrapper `run_desktop_smoke_qa1_r4.py` and public complete graph observer `desktop_smoke_probe_qa1_r3.py`. Wrapper retains every raw match separately from exact approved scope predicate and persists actual Popen poll before cleanup readers. Observer enumerates actual public installed name/id records, collects all enabled packages and records outside214 provenance/limits; receipt subset is not mislabeled complete graph equality. Preparation-only AST checks completed; two encoding TEST_ERROR attempts and partial outputs retained/corrected cost0. No native, candidate-test or gate execution by QA. Original stage-close timeout and poll-code gap unwaived. Root reports fresh readiness NOT_READY on production profile child-junction rejection; no bypass/delete/mock/profile mutation by QA, no candidate verdict. Await corrected source/readiness dispatch within same3/3.
### Final repair3 Quest3 independent result -2026-10-03

FAIL, primary UNKNOWN: unchanged candidate run20261003T221724485563Z-4f5bc687317b4506bd8627fdab59921d produced no actual Meta scene; all6samples displayFalse/session65537/calibration0, no eligible colorcapture/compositorrecord, owner screenshot noframes. Realnative disable timeout/settings-restoration failure retained; naturalKit1/no force. Saved birth-aware correction excludes3preexistingAdobe identities and proves33genuine owned processes/endpoints absent5.172s. Stageclose/QA2-to-0/sourceISO100/disk pass; candidate3-to-0 NOT_CAPTURED. Fresh1273+230+8preservation exact. QA timing/lifetime/lineage/readers corrected or recorded cost0 without rerun.

Fresh independent141/full379/offline proof and corrected basicdesktop smoke PASS retained; fullscientific/head/driver/stereo/desktopafter/edges NOT_EXECUTED, no overall readiness. Signed report `docs/qa/evidence/TASK-0028/qa_repair_3/acceptance/meta_visible_diagnostic_1/runs/20261003T221724485563Z-4f5bc687317b4506bd8627fdab59921d/qa_report.md`, sibling qa_verdict.json. Owner newly authorizes a separate comparative MetaVRGlasses diagnostic; this Quest3FAIL/history is immutable and no repair counter reset is implied. QA awaits Root verified device selection before that distinct run.

### Owner-authorized Meta VR Glasses comparison -2026-10-03

FAIL (UNKNOWN), exactactual_native_output_and_calibration. Fresh run20261003T223604139381Z-0ce3384739b241d0bef2c5d5c00ee115/Kit32240 independently verifies public runtime device.name Meta VR Glasses, configured90.0Hz (not achievedFPS). All11 samples displayFalse/session65537/calibration0; no eligible colorcapture/compositorrecord. Actual stop46.641s within50; native inactive/19originalsettings restored/strict sourceISO100/ownershipclear/stageclose/QA2-to-0 PASS. Publicdisabled/singletonNone; callback3-to-0 exactcount NOT_CAPTURED. NaturalKit1/no force; all33 genuine births/endpoints absent7.672s, ownerMeta preserved/noHub. NativeErrors0. Fresh1273+230+8scope exact.

Output remains absent versus Quest3; successful later teardown does not establish device-change causality. Prior Quest3FAIL and setup/UI-interruption/late-ack evidence preserved. Fullscientific/head/driver/stereo/desktopafter/edges remainNOT_EXECUTED, not manual-ready; original3/3TRIPPED unchanged, no new repair. Signed report `docs/qa/evidence/TASK-0028/qa_repair_3/acceptance/meta_vr_glasses_comparison_1/comparison/runs/20261003T223604139381Z-0ce3384739b241d0bef2c5d5c00ee115/qa_report.md`, siblingqa_verdict.json. Root owner/vendor route, no further launch byQA.

### Owner override1 preparation -2026-10-03

Read-only preparation, not QA execution/verdict. Existing Task2 publicOpenXR enumeration succeeds historically on110.2/XR109.0/CloudXR6.0.7/D3D12; no successful scene/submission proof and no currentMeta110.3/XR109.1runtime validation inferred. Reuse archived metadata rather than repeat; current379/141unchanged offline proof retained. Independent inventory hashes all787priorTask3 and896Task2rows exactly; originals remain immutable. New evidence owner_override_1_20261003/qa/task2_openxr_evidence_inventory.json and public_observation_plan.md prepare installedpublicCLI runtime/layer and RootGraphicsDetails observations, actualcolor controls/strictsource/settings/naturalshutdown guards. No tests/gate/native/production actions; await reviewedexactRootdiagnosticdesign. Historical3/3TRIPPED and ownerextra1/1unchanged.

### Owner override1 public submission diagnostic -2026-10-03

Narrow diagnostic collectionFAIL/partial, not final overridecycleverdict. Run20261003T225808267821Z-690931666799492b9022d29b6056eafc/Kit30928: displayFalse/calibration0/noeligiblecolor persists. Validhead raw196623 with emptyanchorpath/actualphysical-to-virtualNone; serializationvalid only, no transform/cause claim. Completeenabledgraph no livestreampair, renderer/Hydra/core/OpenXR/CloudXR identities preserved. Publicinfo/status/list succeed; two layerlist6s timeouts=>UNKNOWN, notemptylayers. RootGraphics projection fields NOT_CAPTURED due UI timing. ExactendpointPID/birth correlation notexposed; soleendpoint/time provisional.

Stop43.437s, nativeinactive/19restore/ownershipclear/strictsourceISO100/disk/stage/QA2-to-0PASS. NaturalKit1/noforce; 31genuineownedbirths/endpoints absent7.672s, Meta preserved/noHub; nativeErrors0. Exactcandidate3-to-0NOT_CAPTURED, publicdisabled/singletonNone captured. Prior787+1503+8exact. New signed diagnostic_report.md/diagnostic_verdict.json under owner_override_1_20261003/qa/submission_diagnostic_1/runs/20261003T225808267821Z-690931666799492b9022d29b6056eafc. Research/root routing continueswithinoneextra1/1, no further launch without approveddesign, no finaloverallPASS/newcycle.


### QA override1 controlled initial view — 2026-10-03T23:23:33.289108+00:00

Evidence-only diagnostic `docs/qa/evidence/TASK-0028/owner_override_1_20261003/qa/initial_view_diagnostic_1/runs/20261003T231745989821Z-bd0f08120b214302b6b656abfcda1ac9/diagnostic_report.md`: FAIL for unproved Meta compositor/frontend delivery (public record exit1 unsupported runtime), with native initial-view/color and strict source/cleanup PASS. QA1 at13.282s led to actual displayTrue before candidate calibration0 under verified order-1, then candidate1; both genuine eye PNGs show the research scene. Stop30.469s, nineteen settings restored, QA1+2 callbacks released, sourceISO100 exact, naturalKit0/31owned absent7.875s, ownerMeta preserved. Exact candidate3-to-0 and two later transform fields NOT_CAPTURED. This is not candidate acceptance or terminal override QA; prior failures/counters stay intact. No further launch authorized by QA.


### QA override1 revised-candidate preparation — NOT_EXECUTED

Prepared new owner_override_1_20261003/qa/candidate_initial_view_acceptance_1/preparation.json and acceptance_preparation.md. Zero QA view setters/anchor helper imports, no unsupported MP4 retry; fresh independent150 receipt and Root supplied readiness required before launch. Public candidate attempt/initialization/output counts and real eye scene, Meta actual delivery, strict source/19setting/callback/process gates and all remaining baseline/head/driver/desktop/edges remain required. Waiting reviewed Implementation and freshRootgate; no candidate validation or runtime execution occurred.


### QA successor151 final preparation — NOT_EXECUTED

Fresh wrapper requires151/literalc202882adeec130ad6b02f6e88067199b8dd1846884281a9156be2d8146068aa and a fresh independent named receipt/Root readiness path. Preserved150 predecessors. Root-approved public named callback3-to-0 snapshot integrated with all holder references dropped before disable; unknown remainsNOT_CAPTURED and no post-destruction status read occurs. Actual-session marker precedes graph collection and wrapper emits immediate run/PID/session notice for Root UI inspection without extending43/45/50 bounds. Final checkpoint preparation_final151_r2.json; zero QA view setters and no unsupported MP4 retry. Waiting explicit reviewed successor dispatch; no candidate validation/native launch.

### Extra-cycle1: corrected-candidate scoped smoke and desktop-after (independent QA)

Fresh independent frozen151 gate/full383 units/validators/deterministic builds/8dryruns PASS in `owner_override_1_20261003/qa/candidate_initial_view_acceptance_1/tier1_initial_view_pin1_summary.json`. Corrected candidate run `20261003T235207638953Z-49843779b6f24752b66ce4e53fc8d138` has scoped native initial-view color/source/lifecycle PASS: zero QA setters, candidate counts1/1/1/outputTrue, both genuine scene-eye PNGs independently viewed, actual Meta Projection enabled with endpoint/birth correlation, exact19restore/public named subscriptions3→0/source/ISO/stage/naturalKit0/33ownedabsence6.109s. Report `qa_smoke_report.md` and `scoped_smoke_result.json` retain the49.812s stop-by45 QA collection timing miss (max50 met). Owner's firsthand intermittent scene delivery is attributed separately; active automatic frontend pixels NOT_CAPTURED. Protected1273/prior230/current9 and787historical artifacts match. No overall Task3 PASS inferred.

Current standalone desktop-after run `owner_override_1_20261003/qa/desktop_after_initial_view_1/desktop_smoke/20261004T000433332444Z-ca62cc931b0a4f5c85785aec89e5e9ef` independently PASS:24checks/no native Error/Fatal/Traceback, basic open/play/stop/reopen/source/ISO, naturalKit0/30ownedabsence7.719s, ownerMeta/sharedprofile scope preserved. Read `qa_desktop_after_result.json`. Full saved scientific trials/config/provider/lifecycle/driver/head/reconnect acceptance remains unexecuted. Supported automated head preparation uses Root-verified live controls, strict source boundaries and a separate approved120s bound; no launch is implied by preparation. Prior3/3 history and owner extra1/1 authority unchanged; QA probe corrections cost0.

### Extra-cycle1 final independent QA handoff — input intervention stop

**FAIL / ENVIRONMENT_ERROR**, signed `owner_override_1_20261003/qa/final_intervention_handoff/qa_verdict.json` and `qa_report.md`. Corrected candidate once-only native stereo scene color and contemporaneous Meta frontend scene delivery passed in observed scopes; current desktop-after basic24checks/natural0 passed. Full final Task3 acceptance remains incomplete.

Head attempt1 preserved Root Help-vs-InputBindings navigation fault/zero keys/deadline, cost0. Exact same reviewed probe retry run `head_observation_1/runs/20261004T001546071932Z-52eb97903acb4f859cac770ac18412a3` verified current Right/W bindings and received one supported Right41ms press; next public orientation remained baseline, so `actual_public_head_pose_changed_rotation` failed. No translation/inverse or later keys. No candidate production defect inferred; safe sustained input remains owner intervention. Root instructed stop; no further launch.

Retry nativeinactive/19actual restore/public named candidate3→0/QA2→0/strict sourceISO/disk/stage passed. NaturalKit1 is the observation assertion; all33 exact owned births/endpoints absent15.875s within30, no native errors/forced cleanup. **Ownerfrontend preservation FAIL:** originalMeta3308 exact birth/exe absent afterward, causeUNKNOWN; no QA/Root termination action, independently confirmed by Root final OS inventory. Prior owner-preservationPASS remains scoped to earlier runs.

Final protected1273/prior230/current9/refs and787 historical evidence hashes match. Required head effects/ego isolation, realPhysX driver carry, reconnect/two-session/tracking loss, full saved scientific matrix and applicable adversefixtures remain unproven/NOT_EXECUTED; no manual readiness. Original3/3 history plus extra1/1 stop authority remain Root-owned; all QA probing faults cost0. Smallest next owner step after explicit resume: reopen Meta and demonstrate sustained arrows/W/S during a monitored observation. Signed independent QA; no further action.

### QA final same-extra-cycle closeout — 2026-10-04

Independent signed **FAIL**: `docs/qa/evidence/TASK-0028/owner_override_1_20261003/qa/final_cycle_handoff/qa_verdict.json` and `qa_report.md`. Current manual normal-owner run `20261004T014035473131Z-107b3b801d124002b16fc19a31a0375f` established native both-eye color, actual Meta frontend scene and owner-confirmed rotation. Ordinary translation changed, but Up Arrow pitch confounds isolated image response; documented 100-fold metric mapping inference is retained with its measurement/version caveats.

The actual required shutdown gate failed: same owned Kit32224 plus four children and eight endpoint rows remained at quit +31.625s, actual poll null, no forced termination. Eventual exit code NOT_CAPTURED. Classification recommendation **UNKNOWN** for shutdown cause; no unsupported production/vendor causality. Later Root Kit/Hub absence and owner Meta27884 preservation do not retroactively pass the deadline. Native inactive, actual19 restoration, named candidate callbacks3→0, QA2→0, source/ISO/disk and stage-close checks passed narrowly. Independent final preservation:1273 protected +230 prior +9 candidate +787 historical rows, zero mismatches.

Fresh151/full383 offline proof and prior current-candidate basic desktop-after PASS retained with exact scope. PhysX carry, reconnect/tracking loss, full applicable scientific/provider/config/lifecycle runtime matrix and final desktop-after this run are NOT_EXECUTED after the failure. Same owner extra1 history and original3/3 remain unchanged; no new cycle, repair, launch or commit. Root owns final routing/state. Signed: Independent Omniverse QA Agent /root/qa.

### QA owner additional cycle2 preparation — no execution

New preparation only: `docs/qa/evidence/TASK-0028/owner_override_2_20261003/qa/preparation_plan_r1.md`. Existing extra1 actual30s shutdown FAIL remains intact. Future QA collector corrections proposed: tiny markers bracketing the unchanged public quit call, parent/owned-endpoint observation during the existing30s interval, bounded primitive lifecycle receipts instead of large synchronous shutdown-callback JSON writes, and independent operation timing. No old failure relabeled, deadline extended, production edit, test/native launch or candidate verdict. Existing scale/head, genuine PhysX carry, explicit connection lifecycle, applicable unchanged baseline cases and final desktop/cleanup criteria are inventoried without new requirements. Prior offline/basic desktop/render positives retain exact limited scope; successor obligation-relevant changes invalidate their affected assertions. Await Root reviewed candidate/design and fresh frozen PRE_QA_READY before execution. Signed: Independent Omniverse QA Agent /root/qa; owner additional cycle2 only, no further cycle authority.

### QA additional cycle2 minimal probe prepared — launch HOLD

New `owner_override_2_20261003/qa/scale_shutdown_smoke_1` has exact old-to-new probe/wrapper diffs, checkpoint and intended command. Prepared probe3ec9d72413af9f806a45c5706d9514754e068f15a626b88c421e074c6adf43c2; wrapper231d90cc5f830ff7a35243772fd5c3b03b2b69862b656501b0cab3d9d2cac00d; public scale collector9fce99e88f0141e2f2287b99c1496e131530e5dd36b85490852f7c00ff7960fa. Static AST-only preparation parsed9 helper files; no candidate tests, native imports/calls or launch. Initial automated stop45/max50 smoke retains source/ISO/19settings/namedcallbacks/owner/provenance gates and genuine one-eye-pair capture, adding at most3 public coordinate MPU and physical/virtual head/eye/transform observations. No QA setter/teleport or new acceptance threshold. Future small quit-call interval and lifecycle receipts remove full-report IO from shutdown callbacks; original30s acceptance and prior actualFAIL unchanged. Fresh154 readiness with independently supplied91ca90c1b20b2b3e69569e022e0de908edf3742c228fec33bf0531bbaf350bf5 and current source/Tier1 admission remain required. Owner's new keyboard boundary is explicit: stop for fresh specific approval before any input-dependent phase; earlier Ready is not reused. Await Root review/dispatch. Signed Independent Omniverse QA Agent /root/qa.

### QA additional cycle2 independent offline and automated smoke checkpoint

Independent fresh154 gate/full384 discovery/project-USD-application validators/two deterministic builds/eight dry-runs PASS, receipt `owner_override_2_20261003/qa/tier1_scale_override2_summary.json`. Trusted external canonical91ca90c1b20b2b3e69569e022e0de908edf3742c228fec33bf0531bbaf350bf5 verified without candidate default. Installed public core109.1 README124–125/tokens89–90 establish eye paths; current runtime then provided actual valid physical/virtual head and eye descriptors.

Scoped automated smoke PASS only, run20261004T022954989169Z-3713f364816d47adbd9e21a1a3482631/Kit23672; signed `qa_smoke_report.md` and `scoped_smoke_result.json` under `qa/scale_shutdown_smoke_1/runs/<run>`. Native relativeTrue/factor1, source/stage/XR MPU all.01, physical-to-virtual row gains100 with exact floating residuals retained. Genuine1680x1760 both-eye color and Root's contemporaneous actual Meta scene screenshot directly reviewed by QA. Dynamic translation-only gain/actual PhysX isolation are not inferred. Configured90Hz is not measured FPS; startup no-frame warning and after-stop ready screen remain distinct observations.

Stop45.031s (45 target, hard50 passed), no runtime exceptions. Loaded source/ISO/ego-camera/edit target and disk closure, native inactive, exact19 restoration, named candidate3→0/QA2→0 and stage-close passed. NaturalKit0 and33 exact owned births/endpoints absent5.016s within unchanged30s; owner Meta27884/shared profile rows retained. No forced cleanup/new exception/waiver. Independent post-run1259 historical+1273 protected+230 prior+9 candidate hashes match. Prior failures remain unchanged.

Task3 overall is not PASS: stop at explicit owner keyboard-approval boundary within this same active additional cycle2. No manual input/new launch authorized. Next input-dependent observation is an approved translation-only W hold/release, no extra arrow/mouse rotation, with actual public pose/virtual-eye/source/PhysX guards and image/frontend evidence. Await owner approval and Root reviewed dispatch. Carry/reconnect/tracking loss, remaining existing runtime baseline and final desktop-after remain NOT_EXECUTED. Root owns BLOCKED/resumption status; no new cycle or commit. Signed Independent Omniverse QA Agent /root/qa.

### QA owner additional cycle2 — monitored translation scoped result

Independent scoped observable PASS, not overall Task3 approval. Run `owner_override_2_20261003/qa/translation_observation_1/runs/20261004T025009834885Z-4d75b98230214121a20b33105125bea2`, signed `qa_translation_report.md` / `scoped_translation_result.json`. Owner acknowledged W movement while vehicle remained fixed; no vehicle-control change is authorized. Genuine before/after two-eye scene images and Root's actual frontend scene directly corroborate viewpoint travel. Ordinary physical head dz -5.211097717285156 maps virtual dz +521.1097717285156 (sourceMPU .01/gain100); upper3x3 orientation unchanged. Loaded source/ISO/ego-camera/edit target and paused timeline remain exact.

Both optional paused public PhysX reads returned ret_valFalse and caused exactly four retained Error rows (two paired failures, duplicated in console). These are the matching QA reader TEST_ERROR/NOT_CAPTURED gap, not zero-errors or a general log waiver; actual dynamic PhysX isolation remains unproven. NaturalKit0,31 exact owned births/endpoints absent3.344s, ownerMeta27884 preserved, native inactive/exact19 restore/named candidate3→0/QA2→0/stage-close passed. Independent current1259 historical+1273 protected+230 prior+9 candidate hashes match. Earlier failures/counters unchanged.

Remaining existing carry/reconnect/full applicable runtime baseline/current-candidate desktop-after are not inferred PASS. Preparing the reviewed unchanged saved-case/public-only carry fixture; no next launch or manual input from this record. Signed Independent Omniverse QA Agent /root/qa.


### Owner additional2 independent final QA — 2026-10-04T04:02:56.154057+00:00

**FAIL**, Tier3 AC5 vehicle-carried driver view. Actual running PhysX/public driver-world motion plus both genuine AFTER eye images and static eye/capture poses establish failure to preserve driver placement. Classification recommendation API_ASSUMPTION_ERROR; no exact native cause inferred. Signed final records: `docs/qa/evidence/TASK-0028/owner_override_2_20261003/qa/final_extra2_handoff/qa_verdict.json` and `qa_report.md`.

Offline384/frozen154 and scoped stereo/scale/head-isolation successes retain exact limited reuse. r7 natural assertion exit1/owned+endpoints absent7.141s/owner Meta preserved; raw failed combined exit0 flags and all QA errors remain unchanged. Native inactive/19settings/named3→0/service1→0/disk closure recorded; playing-source and pre-abort logger collection faults explicit, authored-value attribution still PENDING. Reconnect/final desktop-after/remaining applicable saved-case runtime regression NOT_EXECUTED after failed tier. Final1259+1273+230+9 preservation matches. No launch/repair/commit/push or new cycle. Signed Independent Omniverse QA Agent /root/qa.

### Owner additional3 QA evidence-reuse preparation

Preparation only under section68: `owner_override_3_20261003/qa/evidence_reuse_ledger_r1.md` and `candidate_reuse_facts.json`. Nine current predecessor hashes match Root's preserved source_before.json. Failed AC5 visible driver carry is first; historical384/154/static, genuine stereo/scale/owner head-isolation receipts are mapped for exact affected-check reuse. No default full-suite/smoke/manual rerun, new requirements, tests, gate or runtime execution. Reconnect/current desktop-after/remaining applicable saved-case migration baseline remain NOT_EXECUTED. The stable r7 fixture and zero-cost QA timing/unique-artifact corrections are retained. Future cleanup observes actual public ABORT/update/logger chronology and saves source before independent comparisons; no source reset/write or moving-value waiver. Exact successor helper changes await reviewed design/readiness. Signed Independent Omniverse QA Agent /root/qa; no candidate verdict.

### Owner additional3 controlled diagnostics — QA evidence-only closeout 2026-10-04T05:01:14.237306+00:00

Preserved diagnostic1 no-event result (mechanism NOT_EXECUTED) and diagnostic2 pre-activation missing-sidecar QA_TEST_ERROR, zero cycle cost. Diagnostic3 copied the exact missing approved receipt; direct installed public pre-sync member/order-1 delivered54 matching events and54 completed all-zero navigation calls. The original AC5 view-follow criterion remains FAIL, supported by real PhysX movement, stationary virtual eye/head and independently reviewed displaced cockpit in both AFTER eyes. No production correction or repaired-candidate verdict is issued.

Signed diagnostic3 report/result: `docs/qa/evidence/TASK-0028/owner_override_3_20261003/qa/idle_navigation_diagnostic_3/runs/20261004T045557639395Z-cfb746352e384e5fbffe29e18813807d/qa_diagnostic_report.md`. Narrow native inactive/19settings/candidate3->0/service/QA subscription release/source-disk/paused ISO and stage-close checks passed; natural assertion exit1, exact owned processes/endpoints absent5.078s, owner preserved. Clean native log independently FAILS on production `_stop_done` AttributeError after disable (exact trace preserved); no waiver. Nine candidate and1932 prior evidence hashes match. Driving authored-value/writer attribution remains PENDING_REVIEW, not PASS from key sets. Reconnect/current desktop/applicable migration cases remain NOT_EXECUTED. Hold further launches/production for Root review, same additional3; no counter/state changes by QA.

### Owner additional-cycle3 final independent QA — FAIL / REGRESSION_ERROR

Current candidate-only carry/reconnect has a signed scoped PASS (`owner_override_3_20261003/qa/moving_ego_acceptance_4/qa_report.md`): genuine stereo cockpit correspondence while real PhysX ego moves, exact ego native anchor/DriverCamera initial view, fixed-head evidence, one initialization per connection, two connections,19 settings restored and three named candidate callbacks released. Current normal desktop-after also has scoped PASS24 (`qa/desktop_after_moving_anchor_1/qa_report.md`), natural exit0, actual owned/endpoints absent8.266s. These scopes do not constitute full Task3 PASS.

The remaining admitted saved migration matrix stopped in its first case, `ego_automation_test/fixed_visual_only`, run `20261004T055830377193Z-51ef5ff7406c453d82e278f707745efd` / Kit6532. Prepared loaded DriverCamera `exposure:iso` had authored default100; ordinary desktop play first observation at trial1.60963s reports missing authored default despite composed100. Full retained post-ABORT/post-service USD corroborates exact `float exposure:iso = 100` → `float exposure:iso`. Disk source, DriverCamera local transform and composed100 remain unchanged. This is a protected loaded-source invariant failure; exact writer and Kit1103-versus1102 causality remain UNKNOWN.

Signed overall **FAIL / REGRESSION_ERROR**: `owner_override_3_20261003/qa/final_extra3_handoff/qa_verdict.json` and `qa_report.md`. All5 independent service/logger/callback/disk/stage cleanup checks pass; QA subscriptions2→0. Natural assertion exit1 keeps the combined zero-exit gate failed, while separate exact owned-process/endpoint observations show absence5.219s after quit; no leak or forced termination inferred. OwnerMeta27884/shared profiles preserved. No complete saved-case PASS claimed; all12 complete-case criteria remain NOT_EXECUTED after first failure. Current affected30 tests/validators/161 readiness and valid unaffected earlier proofs remain separately reusable. All original3/3,extra1/extra2 failures and the same additional3 history are preserved. No further launch, repair, test, commit or push; route HUMAN_REVIEW_REQUIRED at the protected-source boundary.

### Owner additional-cycle4 QA preparation — no execution/verdict

Read section71, exact owner authorization and XR governance. New `owner_override_4_20261004/qa/preparation_plan_r1.md` maps valid historical scoped carry/reconnect/head/desktop/offline proofs, conditional design-driven invalidations and the unchanged12 unfinished saved cases. `current_source_facts.json` independently records allnine current source hashes matching Root's preserved pre-cycle checkpoint; no successor readiness or QA PASS claimed. Exact authored ISO loss observation interval is05:59:03.394530–05:59:05.198210Z: the intervening paused updates/control-return boundary did not sample ISO, so writer/synchronous-run attribution remains UNKNOWN. A minimal existing first-case before/return/ordinary-update diagnostic is proposed only if Research/Root requests it. No tests, gate, native launch, settings/source edits, manual input or new criteria. Prior2556 snapshot and every earlier FAIL remain immutable; waiting for reviewed design/explicit dispatch in this one additional4 cycle.

Additional4 successor harness preparation: `owner_override_4_20261004/qa/saved_migration_cases_1/prepared_checkpoint.json` pins probe f21af486b2a887f5fd74887e032492a73b2f535cd459957e86506fe0c132b74b, core1323074fba4d274b5cfe5daceb8cc362b578d383556d1aee64b38ee8b0c047ba and wrappera60065e1e04acf0a6768067f11edfafccf975b424cdc1f1d521c30d2cdf98f84. Root reviewed narrow desktop effectiveFalse assertion, primitive first-case transition receipts and exact-session/protected-source ISO split. Full raw layers/specs remain; only exact public stage session renderer opinions are separately attributed, all other ISO defaults/composed100/local-camera/edit/root/disk guards remain strict. Original12 case inputs/semantics/bounds and approved helpers are copied unchanged, prior files immutable. Read-only current owner identity remains Meta27884/exact prior birth/exe and requires fresh launch admission. Wrapper is explicitly PREPARATION_ONLY pending successor trusted digest/current pins and actual Root168 readiness; no test/gate/native execution or candidate verdict.

Additional4 admission successor preparation now pins wrapper6eb67717982f3e687607b18b0470cf62b77b7350d1a282f9f573d27cfe9942b3 with unchanged reviewed probe/core. Exact independently supplied anchor b19fe0e63edaca6003efb54014500da2532fca93b5db24358558c02fee920533, Root authority9c4c0eaed230dbf81cc07d3b5bb9561d1a0468d495d836a79bbb49018f81adf2, obligationd60a3c6641fb51aaf3b2556815bbff34840ee1c11cb82fd4d457baa6048b7c47 and three new/six unchanged source pins are literal admission expectations. The requested future receipt is `pre_qa_desktop_routing_2.json`; actual Root168 READY, fresh independent affected QA receipt and explicit dispatch remain required. Prior Root NOT_READY/timeout remains intact, with no concurrent tests or native work by QA. Preparation-only receipt-field correction and unused wrapper predecessors/diffs are preserved; no candidate verdict or cycle increment.


### Owner additional4 final independent QA closeout - 2026-10-04

**FAIL / UNKNOWN - required acceptance coverage missing; no implementation regression established.** Signed Independent Omniverse QA Agent `/root/qa`. Final signed `owner_override_4_20261004/qa/final_extra4_handoff/qa_verdict.json` and `qa_report.md` reconcile AC1-12 with exact fresh/reused paths and limitations. Scoped desktopFalse source-ISO repair PASS, all twelve original saved observations/reset/logger predicates collected, current genuine ordinary desktop color independently viewed. Required actual TOR release/selected-HMI execution remain NOT_EXECUTED because saved contingent predicates never became eligible; this blocks AC10/full Task3 PASS without implying a project HMI defect. No forced trigger, protected study/threshold change or extra campaign.

Current resumed run20261004T194533037591Z-66c6ab82629448dbbe70d31356136079:4478 checks pass, no native Error/Fatal/traceback, service1-to-0/QA2-to-0, exact source ISO authored100/composed100/camera/edit/closure/reset protection and full normal traffic-value writer review. Natural Kit0; all35 exact owned identities/endpoints absent at completed query3.890s, no Hub, owner Meta27884 preserved. Independent final2556 prior +1273 protected +9 candidate rows match, branch/HEAD/Task2 ref unchanged. Current desktop renderer/session routing evidence is separate from unchanged reused stereo/frontend/manual-head/carry/reconnect proof. Configured90Hz is not achieved90fps; no numerical cross-version trajectory or heard-audio claim.

Digest-helper, unconditional-event and host-capture QA faults remain preserved, cost0, with no prior verdict rewrite. Smallest owner decision: focused nativeTOR/HMI validation path without protected study scenario/threshold changes or targeted baseline investigation; no presumed implementation repair cycle. All authorized indices complete; no further launch/testing/repair/commit/push. Root status/counters/section73 remain untouched.

### Owner additional5 early TOR/HMI QA preparation - 2026-10-04

Preparation only: `owner_override_5_20261004/qa/early_tor_evidence_plan_r1.md`. Separate explicitly labelled early time-TOR diagnostic through sole existing public StudyService/PlatformRuntime preparation/run/EventScheduler and frozen WarningPlan/HMI; four short exact selected visual/audio/both/no-warning Conditions proposed, no protected scenario/threshold/Condition rewrite or direct TOR call. Observe real pre/post automation/authority, actual event/plan/backend/window/pixel/log provenance, source/session/ISO and existing natural30s cleanup. Native HMI window pixels require a supported complete Kit/UI capture; viewport LDR is not warning-window proof and heard-audio is not claimed. Exact fixture/API/bounds remain Research/Root-reviewed before launch. Current168/production proof and valid prior Task3 positives are reused with exact hash admission, no sixteen/full-suite/twelve-case/driver replay or invented blanket gate. No native/tests executed, new cycle, production edit or candidate verdict. Signed Independent Omniverse QA Agent `/root/qa`.

### Independent additional5 final QA reconciliation (2026-10-05)

Signed **PASS** for the current owner-approved scope: `docs/qa/evidence/TASK-0028/owner_override_5_20261004/qa/final_extra5_handoff/qa_verdict.json` and `qa_report.md`. Actual native automation→TOR→manual authority release, one sealed warning-plan execution and visible **TAKE OVER NOW** main-swapchain pixels close the previously missing mechanism coverage. Owner explicitly stopped remaining modality-specific trials; no fresh audio/tactile/heard-audio claim. Unaffected actual stereo/frontend/head/isolation/scale/driver-carry/reconnect, desktop and twelve saved-case evidence is reused with exact current candidate/readiness preservation.

Detached full source review confirms only normal real PhysX ego velocity/pose and four wheel-pose output changes; every other authored text, protected camera-local/ISO default100/composed100 and disk closure remain preserved. Native Error/Fatal/traceback0. All six independent cleanup records and service/QA callback release pass. Current naturalexit1 was explicitly requested by a QA context-path assertion, retained as **QA_TEST_ERROR** with zero additional cycles; actual exact owned identities/endpoints absent5.891s, owner Meta preserved, no forced termination. Raw aggregate exit0-dependent false/timeout flags remain intact. Unchanged-production additional4 naturalexit0/3.890s cleanup is reused, not claimed freshly executed here. Root final preservation matches3249 prior,1273 protected and9 candidate rows; all prior failed verdicts/counter history remain immutable. No further native launch or test campaign.

## 11. Orchestrator routing decision

**Route:** Original repair3/3 and the separate Meta VR Glasses comparison remain FAIL as recorded in sections43-45. The researcher now explicitly authorizes exactly one additional full cycle under section46. Investigate the common native render/submission boundary; implement only a supported concrete project-owned correction, then frozen readiness and independent QA. Prior counters and failures are unchanged.

**QA-triggered repair/retry cycles used:** 3 / 3

**Retry circuit breaker:** Original automatic breaker TRIPPED; explicitly overridden for one additional owner-approved cycle only under section46.

**Owner-approved extra repair cycles used:** 1 / 1 authorized; override cycle 1 ACTIVE. Original automatic counter above remains exactly3 / 3.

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
## 24. Researcher approval: supported Kit110.3 XR/runtime migration (2026-10-03)

The researcher explicitly approves Kit110.2 -> Kit110.3 through the supported Kit/App Template upgrade path for OMPE-79040 render-settings session-layer routing. This resolves the owner-controlled baseline boundary in section23. Resume the existing incomplete repair2: its investigation had stopped before implementation or acceptance QA. Counter remains2/3, original history unchanged, third unused; this approval neither resets history nor grants an extra cycle. QA-only probe faults remain uncounted.

Scope is XR/runtime baseline and required documented dependency resolution. Record every Kit/XR/Meta/vendor dependency version change and retain rollback/reproducible provenance. Preserve every previous Task3 evidence file (snapshot and original manifest in orchestrator/kit1103_owner_approval_20261003), allTask2 evidence/history, sourceUSD/cameraISO/physics/scenarios/TOR/HMI/logging/governance. No manualcamera rewriting, stage locking, privateAPI or vendorpatch. Use documented110.3 routing, with exact native version/setting verification; no success inferred from release notes.

Validate migration first: automated/app validation, desktop launch/representative scenarios/source fingerprints/physics-scientific invariance. Any protected scientific or desktop regression stops for owner review; never weaken acceptance. Only baselinePASS permits Meta XR acceptance: real visible stereo, rotation/translation/egoisolation/ego.camera/vehiclecarry/authoredISO source preservation/ownedsettings-callback cleanup/naturalshutdown/desktopafter. Ordinary project-owned issues may use remaining normal workflow, preserving counts. No merge before manualacceptance, commit/push only normalworkflow afterPASS.

Research must establish exact supported upgrade/version/dependency/session-routing path and propose bounded project/runtime changes. Implementation only after rootdesignreview. Original read-only105anchor and digest remain immutable evidence; baseline changes invalidate relevant old QA provenance. Root will freeze any required migration-specific obligation supplement/new authority under this explicit researcher approval before implementation, preserving original obligations/protections rather than weakening them.

## 25. Approved migration phase A: acquisition and static inspection only

Root reviewed and made read-only Research kit1103_migration/phase-a-acquisition-plan.md. Authorize Implementation to create new side-by-side D:/ov/kit-app-template-llmpda-1103 at official upstream commit0a1c5e8d9b87decf77c59e5d3c8b79d2b56ec1de and use its official Packman pull for the declared Windows110.3 release kernel, including declared bootstrap tooling. Preserve old D:/ov/kit-app-template and its110.2 linked runtime, all project production/app/Task2/USD/scientific/governance/vendor bytes and owner processes. No in-place upgrade, hand-edited dependency/version substitution, Kit execution, build/precache, lock regeneration, registry change or renderer control in this phase. New unique runtime/tool cache acquisition is authorized; existing vendor source patching is not.

Acquisition is environment preparation under section24, with original frozen105 production obligations unchanged. Require exact checkout/kernel/archive/toolchain/link/version and before/after preservation receipt, plus static shipped public setting contract discovery before phase B. Public kernel ZIP availability is established; actual resolved bytes/build and transitive dependencies remain unverified. If a required login/license interaction stops supported tooling, report only that external action. Do not bypass license controls. Root must approve and freeze phase B source/app/routing obligations before any production edit. Same incomplete repair2/3, no increment or acceptance claim. QA baseline-first preparation is complete; no validation delegated yet.

## 26. Approved migration phase A2: isolated official dependency resolution

Root read and froze Research phase-a2-resolution-plan.md SHA2565f17d76ecaa9f0565eaa422e54a6792ecd934d731aac03475f702a7ea09b6386. Kernel acquired as110.3.0+feature.371399.00c488ae.gl with Python3.12.13; renderer/PhysX/XR graph and OMPE-79040 value contract remain unresolved. Under section24 migration authority, Implementation may perform the exact external-only configuration and official tool pull/precache plan, preserving all project source and original105 obligations. Root independently read NVIDIA's shipped kit-upgrade skill, same-major toolchain and lock-regeneration procedures; user migration approval already covers supported changes.

Frozen scope: new checkout source/apps copies of the two protected app inputs; only package versions0.1.1 and XR desktop dependency=0.1.1 semantic delta, followed by official generated lock replacement. New checkout premake registers exactly those two apps; repo_precache_exts lists exactly them, disables only generated helper app, appends process-local cachePruneFalse and child Hubdisabled. No renderer setting yet. Use pinned official repo-deps Packman pull, inspect actual1.21.4 tool contracts/help/effective arguments, then repo.bat precache_exts -c release -u. Verify configured cache resolves inside new checkout and is not a shared/old link before tool-owned cleanup. Never delete old/shared cache or source. No project production files, vendor implementation, source scene, simulator extension, Task3 adapter, native XR activation or Meta controls are authorized in this step.

Kit may execute solely in documented ext-precache-mode to resolve/download dependencies and generate locks. This is package preparation, not desktop/XR QA, and conveys no runtime PASS. Preserve complete command/exit logs, exact new app semantic diffs, dependency/version/ABI/hash graph, old/new provenance and process cleanup. Official lock-regeneration/tool faults are environment preparation failures, not new QA repair cycles. Report unsupported contract or required external access accurately. Phase B production routing still requires supported contract, root design approval and new frozen additive obligations. Counter remains2/3; all earlier evidence/history remains immutable.

## 27. Baseline QA admission method approval (preparation only)

Root reviewed Research desktop-service-binding-design-r1.md and QA baseline_first_plan.md. Old TASK0024 timing/backend/logger-mutating fixtures cannot establish unchanged scientific behavior. Under the researcher's automatic full baseline-validation request, approve the bounded exclusive QA interval using existing public StudyService.for_stage exactly once with its default factory only after zero-existing-owner admission. Root instructed the user to leave simulator controls untouched during automated checks; this protocol does not lock/disable UI or prevent human interference. No private project helper or vendor API invocation, manager factory injection, editor assignment, production getter or modified scientific input is authorized.

Permit bounded read-only Python observation of exact project class/source/owner identities as specified in Research plan (maximum250000 gc objects, no gc.collect/referrers/vendor internals; release temporary references). Confirm actual editor.manager is None and no stage-bound StudyService/PlatformRuntime/ScenarioManager exists before the public factory. Inspect editor ownership before each control and on main-thread updates, and revalidate ownership inventory at control/stage/re-enable boundaries; do not run a whole gc inventory every frame. Foreign/UI owner appearance stops and cleans up the QA service; monitoring detects interference and does not prove prevention. If unambiguous admission is unavailable, use the documented owner PREPARE WARNING path later; do not silently construct another manager.

Run exact saved scenarios/conditions through public StudyService lifecycle, preserving timings, physics, TOR/HMI and logging semantics. Authorize only new uniquely named QA_TASK0028_MIGRATION session/trial outputs under the existing configured experiments root, with absent-path preflight and no existing participant overwrite, logger-root monkeypatch or science change. QA-created service requires its own public finally cleanup and owner/subscription/worker/logger release proof before returning UI control. State that backend-facade tests do not prove mouse-button wiring; required UI-specific evidence stays separate. No native QA execution is delegated by this preparation approval: new production design, frozen Pre-QA and baseline-first dispatch still required. QA-method faults are uncounted; cycle2/3 unchanged.

Admission method narrowing: automatic approval review rejected QA's proposed private _scenario_editor field observation. No rejected file was created. Use a new safer collector with no private project field traversal: exact public ScenarioEditor class/source inventory must yield exactly one editor with public manager=None and appropriate manager_stage, and zero StudyService/PlatformRuntime/ScenarioManager owners before the one public factory. Extra/ambiguous/stale objects fail admission; do not inspect private closed state to dismiss them. Retain same public editor identity and monitor public manager fields and exact known service identities/counts. No extension-private field, private method or vendor-private API is needed. This narrows the collection method and preserves the original rejected attempt; it does not relax sole-owner admission or consume a repair cycle. Owner UI fallback remains available if public observation is insufficient.

## 28. Approved phase B implementation and additive frozen authority

Root reviewed phase-b-production-design-r1.md SHAd220afa051dc892aa4db4d6060a5961a90e1177cf32f47858b0bb68d075db734 and independently inspected shipped viewport2.1.0 public False/session-layer implementation and tests. Approve its exact nine-file scope: five additive migration app/provenance/launcher/test files and four Task3 launcher/adapter/test/doc modifications. Original config/init, Task2, desktop app pair/provenance, simulator/scientific/physics/USD/governance and QA rules remain unchanged. Official resolved204-package receipt SHA8067267038a8a992d3839a1ed63e6a4a06f7447aeed8f11a9770a3db5b40eef0 is frozen read-only, with separate Windows junction interpretation correction retained. PhysX110.3.2 and other solver-required binary changes are disclosed, not scientific behavior approval.

Set exact boolFalse saveUsdAttributes only in new XR app startup, entire XR-process lifetime; desktop remains True/default. Use strict supported public runtime/package/routing readbacks before XR acquisition/activation, preserve original nineteen mutable setting ownership and all lifecycle/source guards. No project edit-target switch, schema-helper call, ISO rewrite, vendor patch, private API or source cleanup workaround. ISO-native-writer coverage is unproven and remains mandatory runtime evidence. Original legacy launch argv stays compatible; migration is explicit, mismatches fail closed and unsupported110.2 viewing does not silently proceed.

Freeze new revision/trust xr-task-03-kit1103-r1 under explicit approval2026-10-03-researcher-approved-kit1103-runtime-migration, same sourceHEAD663bc46017d6ddff83acb283a8615e2e9c90b546. New read-only external anchor xr-task-03-kit1103-r1-preqa-anchor.json canonical SHA d60c753418f1fac95fd103c78d9400633aab7c4601d0482bb6744a067000213d contains127 obligations: all original105 entries exactly unchanged, five new file checks, eight named test existence/pass pairs and root migration-authority exact-value check. Original anchor/canonical31c304... and pre-migration manifest remain immutable history. Root authority is read-only migration_authority.json rawSHA8afe1ad9f3dab771bb0277db3e9596575f3ef82b0803ccda0234deff84c78d5d. Independently supplied canonical digest must never be defaulted from candidate files.

Root freeze verification preserved an initial metadata-only helper error: obligation digest omitted freeze_authority. Before delegation, corrected manifest digest from parsed authoritative record to9839406503d5d7708630a24cfb5857e139818e11ddb89bc12a38389d7768a2e2; anchor/obligations/scope unchanged, validate_pre_qa_record errors empty. Original helper/receipt and correction retained in approval folder. This is orchestration evidence error, not candidate failure/cycle. Fresh full frozen gate is still required after Implementation; no PRE_QA_READY or QA approval claimed now.

Implementation may synchronize only approved new app inputs into separate110.3 checkout and use normal supported release build for staging, without blind -u re-resolution. Any graph/version/semantic delta returns to root before QA; no new component substitution by hand. Run required offline checks and dry runs, report source/graph preservation and READY_FOR_PRE_QA. Root then validates127, dispatches independent baseline-first QA with exact receipt and admission method. Same incomplete repair2/3, third unused; no commit/push/merge/tag before applicable gates.

Supported build staging clarification: normal official build-r under the already authorized isolated child PM_PACKAGES_ROOT relinked ONLY the new110.3 checkout kernel into its own _verification/packman-isolated/chk/kit-kernel/110.3.0+feature.windows-x86_64.release. Root approves final provenance pinning that physical target only after all4959 frozen archive member hashes and all204 resolved package bytes/IDs match. This is cache relocation, not version/graph substitution; frozen runtime_root/build/archive/receipt protections remain unchanged, and earlier physical-target receipts remain preserved. Old110.2 runtime and links stay untouched. Creating an empty new release/exts directory is approved to satisfy the unchanged launcher contract; no production extension or vendor source is added there. New byte/graph discrepancy still blocks readiness.

## 29. Phase B frozen readiness and baseline-first independent QA dispatch

Implementation READY_FOR_PRE_QA handoff is recorded in implementation/kit1103_migration/phase_b/README.md and source_checkpoint.json. Root independently verified all nine final source hashes, unchanged config/init, all1273 protected rows and230 earlier evidence files. Preservation report is orchestrator/kit1103_owner_approval_20261003/preservation_before_migration_preqa.json. Branch/HEAD and Task2 reference remain unchanged. Full374 units, validators, deterministic ZIP and eight dry-runs passed at implementation; native acceptance remains unexecuted.

Root independently ran the new127-obligation gate using external read-only xr-task-03-kit1103-r1-preqa-anchor.json and separately held canonical SHA256 d60c753418f1fac95fd103c78d9400633aab7c4601d0482bb6744a067000213d. Result PRE_QA_READY127/127, failed_required_ids empty, exit0, preserved in orchestrator/kit1103_owner_approval_20261003/pre_qa_phase_b.json. Transition READY_FOR_PRE_QA -> READY_FOR_QA -> QA_RUNNING. Candidate production is frozen at the nine hashes in the reviewed checkpoint, provenance SHA0b5af1af0f31a78b671e1682af0ebf64a9226424a706aca3e4d3ccb0778e115e. Same repair2/3; no new cycle.

Delegate independent QA with the completed exact baseline/runtime identity and original105 plus22 supplemental obligations. Follow baseline_first_plan.md and public_binding_integration_r2.md narrowed public-only admission. Independently verify readiness, offline integrity, then visible110.3 desktop smoke. Full applicable desktop/scientific regression and edges must PASS before any Meta activation. Source-authoring/ISO, exact scientific contracts, ownership and natural shutdown remain strict; protected baseline regression stops for owner review. No inherited110.2 shutdown exceptions without independently established exact applicability. QA must complete task-local probes/readers/fixture provenance within the approved public mechanisms; no private fields, science changes or weakened gates. Preparation/probe mistakes preserve evidence and are corrected by QA without consuming a project cycle.

Root authorizes the already reviewed exact eleven saved-case matrix, separate legacy rawConditionNone case, per-case180s wall/120s simulation/18000updates/2048samples ceilings, and unique absent QA_TASK0028_MIGRATION session beneath the actual public configured experiments root C:/Users/Dhru/LLM_PDA_Simulator_Data/experiments. No shortened saved triggers or logger-root patch. Independently pin files/class sources/configurations and exact launch argv before native execution. Additional external-provider/config/lifecycle fixtures need concrete provenance review before execution; partial case PASS is not full baselinePASS. QA may perform unrelated admitted tiers while preparing these fixtures. Source/world/release readers must use established public APIs and retain NOT_CAPTURED rather than invent missing values. Fresh110.2 desktop reference is available only if comparison requires it and Root dispatches it separately.

Researcher confirms availability for later Meta keyboard/mouse head rotation/translation when prompted; no action requested now. Root coordinates actual input after real stereo render evidence and baselinePASS. Keep ownerMeta frontend and unrelated processes, all prior histories, sourceUSD/scientific behavior and governance intact. No commit/push/merge/tag or manual acceptance readiness until appropriate gates.

## 30. Repair2 QA FAIL and final normal repair3 dispatch

Root accepts independent qa_repair_2/kit1103_acceptance/qa_verdict.json and signed qa_report.md FAIL. First failing tier is desktop smoke clean_native_dependency_resolution, ENVIRONMENT_ERROR: inherited shared llmpda.sim/0.1 profile autoload requests omni.physx.vehicle110.1.1 tied to PhysX110.1.1 while the migrated app pins110.3.2. Kit logs automatic fallback and persistent-autoload exclusion; current user config preserved, before bytes NOT_CAPTURED. Native scene/prims/version loaded, but no scientific trial/physics behavior was exercised. Root does not label this an established110.3 scientific behavior regression. The user's stop-on-protected-regression boundary remains mandatory if subsequent valid evidence establishes one.

Additional actual FAIL: owned Hub14520 survived natural shutdown deadline. Exact post-FAIL identity cleanup was authorized and performed only after confirming no other Kit/client/child; all31 owned identities and endpoints subsequently absent, ownerMeta3308 preserved. Natural shutdown remainsFAIL. QA-only fingerprint.verify typo is separately TEST_ERROR cost0, corrected in a new probe revision with old run/file/diff retained; missing loaded-source observations remainNOT_CAPTURED. Root post-failure preservation verifies1273 protected,230 prior evidence,9 candidate hashes and refs unchanged.

Repair2 now ends with this independent FAIL. Under the previously authorized up-to-three normal workflow, dispatch Research for the final repair3/3 to investigate supported per-process/profile isolation, compatible vehicle dependency resolution and Hub lifecycle. Increment once at this dispatch; no reset/reinterpretation of repair2 or earlier cycles, and no cycle charge for the QA typo. The technical corrective path is UNKNOWN; this is evidence-backed design investigation, not permission to weaken native errors, replay with silently altered settings, or waive cleanup. BreakerOPEN while cycle3 runs; a downstream FAIL trips HUMAN_REVIEW_REQUIRED, with no fourth cycle authorized.

Research scope is read-only public documentation/runtime configuration/manifest investigation and a concrete minimal corrective design. No native launch, old user-config reset/delete/restore, vendor patch, private API, production change or scientific mutation. Determine whether a supported isolated110.3 profile plus coherent public vehicle extension selection and owned Hub lifetime is possible entirely within the existing runtime migration approval. Preserve old runtime/user data and exact all earlier evidence; unknown before user-config bytes cannot be fabricated/restored. If the only fix requires a new protected baseline/scientific decision, exception, vendor patch or incompatible unsupported mechanism, stop at that boundary. Any approved obligation-relevant successor must preserve original anchors/checks and receive Root-frozen authority before Implementation; independent full baseline must still precede Meta acceptance.

## 31. Final repair3 supported environment acquisition approval

Root reviewed and froze read-only Research repair3-isolation-and-vehicle-design-r1.md SHA10733ab26645aeceb1be4f71fb3b3c2a0eb17f809768736e6274030b4c22cf00. Approve Stage A3 only now under the existing owner Kit110.3 runtime migration approval: preserve current9 candidate/project app/provenance and all prior receipts, record current shared profile hashes/absence, and modify ONLY the new external checkout app copies by adding exact omni.physx.vehicle110.3.2 to desktop dependencies. Official registry metadata and archive HEAD establish a published compatible Win/cp312/USD25.11 vehicle package, not installed runtime proof.

Implementation may perform the same isolated official precache_exts -c release -u resolver-only flow under existing child PM_PACKAGES_ROOT/config/cache-pruneFalse/Hubdisabled. Preserve before-app/lock copies in new _verification/repair3 and evidence; confirm only new cache is tool-owned before any supported cleanup. Do not hand-patch vendor packages, delete shared cache, touch old runtime/profile, or launch scene/scientific/Meta/XR acceptance. Capture complete new graph/file hashes/origins and every delta from204 packages, exact vehicle dependencies/public driving API contracts, current profile preservation and owned process cleanup. Unexpected kernel/Meta/scientific change stops review.

Stage B3 source correction is approved in principle only as the exact design, pending actual A3 graph review and Root successor frozen authority. It uses documented portable-root to newcheckout/_profiles/task3-1103 with persistence defaults retained, explicit matching vehicle dependency, and child-only OMNICLIENT_HUB_MODE=disabled. No old profile reset or copied preferences, no speculative load suppression flag, no silent vehicle omission, no promise of global cache isolation. Only the six listed migration files and if needed one literal peer fixture in test_meta may change after final freeze; original adapter/view/19settings/science logic remains unchanged. Original105/127 anchors and results remain immutable. Same final repair3/3, no additional count; native baseline and scientific behavior remain unverified.

## 32. Final repair3 production design approval and frozen132 gate

Root independently inspected A3 receipt SHA58c2eb230be7fc53750cdaa27a4412222a4869899db159964b76d7812ad6f13f and acquired vehicle public manifest/API/docs. Approve214-package graph: all original204 IDs retained, ten exact documented additions, no removed/replaced IDs or modified/removed frozen common files. Added1635 common generated __pycache__/.pyc files are recorded separately and are not attributed to this acquisition. All4959 kernel members, current23 shared-profile paths, protected1273/prior230/candidate9 and old331critical/217links matched. Vehicle110.3.2 requires exact PhysX/property.physics/demos/ui110.3.2. Static compatibility is not native science proof.

Approve exact StageB3 design: six mandatory migration files, plus only the literal added-peer fixture in tests/test_meta_xr_simulator.py if required. Adapter/view/19setting implementation SHA6c6c93c85fb357a1a06e913e36d155af4cba992e100620cf9af148d908a2b4d0 remains unchanged. Use explicit vehicle dependency and approved resolver locks, complete successor provenance, original two-substitution argv prefix with exact portable-root suffix to D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103, child-only Hubdisabled, normal settings persistence/load defaults. Profile must be absent or proven task-owned; a narrow exclusive task-owned marker at this new root is permitted at actual launch, not dry-run. Reject reparse escape or unowned profile. Preserve parent environment and both old shared profiles; no reset/suppression/scientific/vendor changes.

Root froze successor revision/trust xr-task-03-kit1103-r2 under the same explicit researcher110.3 approval and sourceHEAD663bc46017d6ddff83acb283a8615e2e9c90b546. Read-only external xr-task-03-kit1103-r2-preqa-anchor.json canonical SHA512c6d64392e9a4b16b5dc1d54ea2316d5b8bb2e704e5e286ce44cefd54dc1c3 retains all127 prior obligation objects exactly, adds two named existence/pass pairs and one root authority check:132 total. Old105/127 anchors and results remain immutable. Root authority repair3_runtime_correction_20261003/migration_authority.json rawSHA8f46e6a433aacae3cceef2adc234a0034a64356fd7bcc8a016953b8850ecd03c; obligationdigest a7000d2b90446fda088ec3b69f8dfade64214a0dd2a8b1eaed3850445e77d5a0; parsed validationerrors[]. Exact design successor strengthens existing eight migration tests with approved suffix/environment/214graph assertions rather than allowing arbitrary argv/dependencies, and retains all original9Meta assertions. Old runtime/source protections persist.

Implementation may now make these bounded changes and stage exact final apps through normal official build-r without-u; any new graph/version delta returns to Root. Run meaningful targeted tests and required validators/full units/deterministic packaging/dryruns, preserve all prior evidence, return READY_FOR_PRE_QA. FreshRoot132 gate precedes independent baseline-first QA. No native acceptance by Implementation, no commit/push/merge/tag, same finalcycle3/3OPEN. Any subsequent protected behavior regression stops; downstreamQAFAIL ends automatic repair authority.

## 33. B3 first-Meta-launch profile admission addendum

Before editing the additional file, Root/Implementation identified a concrete entry-path gap: Task3 Meta launcher builds migration argv but owns its own Popen. A read-only command constructor must not create profile state, so the actual Meta launch needs the same supported profile admission as the migration CLI. Approve only an actual-migration prepare_profile helper call in tools/launch_meta_xr_simulator.py after the dry-run return and immediately before existing Popen, using pinned migration provenance. Existing legacy argv/environment/wait/Meta runtime selection remain unchanged. No native launch, new configuration flag or scientific behavior is authorized. The already frozen profile-isolation test must verify this order, first-launch admission, dry-run zero mutation and unchanged legacy behavior.

Root verified pre-addendum Meta launcherSHA54c798ee4ed262fdc729b6b71731308589d64047e93be1e6672be3d4ef734eda and froze narrow additional authority meta_profile_entry_authority.json rawSHAf80744e1f4b0fe3475b4a3d6d3db087c894fc7a2311e3a0359c4756c19a60eb9. Successor external read-only xr-task-03-kit1103-r3-preqa-anchor.json canonicalSHA3d52110bd4b97a608bb302d00dba08a3906766e983806ad35658d90d4ac777a6 retains all132 prior objects exactly and adds one exact-value scope authority:133 total. Revision/trust xr-task-03-kit1103-r3; same researcher approval and sourceHEAD. Original105/127/132 anchors remain preserved. Current obligatory gate is133 with independently supplied newdigest; no QA was delegated against the superseded132 draft. This is a design-entry correction within the same finalcycle3/3, not anothercycle or test relaxation. Candidate B3 scope is now seven mandatory files plus optional literal test_meta peer fixture; adapter/view/science source remains frozen.

## 34. Final-cycle readiness and independent QA handoff

Root reviewed B3 source_checkpoint.json and checks_receipt.json: seven mandatory files plus one literal Meta test fixture changed, exact reversal proves the fixture and Meta launcher addendum contain only approved deltas, and adapter remains unchanged. All376 unit tests, original9 Meta tests, strengthened10 migration tests, validators, deterministic package and eight dry runs passed. The profile remained absent throughout dry runs. Final candidate provenance SHA d72b249c243179a78d0d0740e3b480f96cab7a8aaf1345392b6cf05bb358c1a4. Root source_review_before_qa.json independently matches all eight final source hashes,1273 protected files,230 prior evidence files and unchanged branch/HEAD/Task2 reference.

Fresh Root frozen gate PRE_QA_READY133/133, exit0, no failed IDs is preserved in orchestrator/repair3_runtime_correction_20261003/pre_qa_b3.json. Independently held canonical anchor digest 3d52110bd4b97a608bb302d00dba08a3906766e983806ad35658d90d4ac777a6; exact external read-only xr-task-03-kit1103-r3-preqa-anchor.json. This permits final-cycle independent QA, not runtime acceptance. Candidate source is frozen at the reviewed checkpoint.

QA first independently verifies gate/static integrity, then corrected visible desktop smoke. Its own process wrapper must invoke the candidate public prepare_profile at actual-launch boundary and use candidate build_child_environment, exactly as real launchers do; no constructor/dry-run profile creation or hidden configuration override. Record actual portable config/token/cache paths, retained persistence defaults, required vehicle110.3.2 identity and complete enabled graph, unchanged old shared profiles, canonical loaded source/authored ISO, genuine timeline/reset and natural owned shutdown/Hub absence. No fallback or legacy error waiver.

Only smoke PASS permits full baseline regression/edges, and only full baseline PASS permits Meta activation. Preserve the original baseline_first_plan and public-only binding method; remaining_fixture_plan plus raw_none_and_world_guard_erratum_r1 define proposed additional cases. The m7 raw-None case observes retention of an explicitly selected public Condition, not an invented default after reset. C/P/L fixture scope is approved in principle; exact new external-condition/response bytes and public release/world-reader details still require Root review before those cases execute. No shortened scientific triggers, logger-root patch, private access or fabricated numeric tolerances. Missing required proof stays NOT_EXECUTED. QA may correct its own probe faults while preserving failures, with zero project-cycle cost. A substantive downstream final-cycle FAIL trips the breaker; no further automatic repair is authorized.

## 35. Repair3 QA probe corrections and preservation review hold

Independent Tier1 passed the frozen133 gate,376 tests, validators, deterministic builds and eight dry runs. Native attempt20261003T205252614481Z-df960a199ff04880b6c0e0fbf2e13516 confirms actual110.3 runtime, portable paths and matching vehicle stack, but its source collector failed on an accidental unary-plus string expression. A separate wrapper collection-order fault omitted the final process exit code. QA preserved both originals and corrected only its own helper revisions; these TEST_ERROR corrections consume zero project repair cycles. All34 observed owned process birth identities and listeners are absent, ownerMeta is preserved, and1273 protected/230 prior evidence/eight candidate file hashes remain unchanged. The stage-close timeout and missing exit-code/ISO observations remain explicit; this attempt is not native acceptance.

Root holds native rerun pending scope classification of one raw hash mismatch among23 snapshotted shared-profile paths. Its logical old-profile uiapp extension.gen.toml resolves through a junction into global ov/data/exts/v2 cache; the exact observed delta reverses the order of the same two Kit hashes. Both old user.config.json files remain unchanged. Existing log shows official registry installation links this global package into the new portable profile. Root has requested narrow read-only Research classification of the frozen preservation scope and public metadata semantics; no exception, metadata restoration, production edit or new repair cycle is approved. Original snapshots, raw mismatch and logs remain evidence. Current counter stays3/3 and no final candidate verdict has been issued.

Researcher confirmed availability for later manual Meta head rotation/translation when prompted. No input is requested while baseline QA is held, and this confirmation does not establish any head-tracking result.

## 36. Frozen QA scope approval required; no correction applied

Root independently inspected the public NVIDIA registry writer and vendor test cited in Research repair3-shared-generated-cache-classification-r2.md SHA35531620b13ccd7eb51825911ad9639ee914097212e0492af57d841734d980a4. The exact shared generated-file delta preserves both Kit targets and every other byte. Root reproduced the required test_meta_and_old_baseline_preservation failure at tests/test_kit1103_migration.py191: actual49d0c63ec1f2e30a4a39f2a2fde3f4263c56e1ae8610f3f4248c826acbeaff2f differs from original1698ffa59ce3e89cef447b29d43fe6ecc1fdcd62e1f57c80e5fa8cfbf6f65618. Earlier133/376 PASS remains historical evidence, not current readiness after this environment change.

QA prepared review-only metadata_assertion_proposal.md/json and proposed_test_kit1103_migration.diff SHA4e7f14d3bdac095d8455c1fb2b1158a7c659968608568b10badf8ea2243c266a. Proposed source SHA45b460adec399d310fe66c78c9d29a168ecaeb09bff3f1a653545571f721e111. The proposal retains the original test and all23 existence checks, keeps all22 other raw rows strict, and permits only the two preserved byte variants for the exact logical alias/canonical generated-cache target with a reparse guard. One added negative test rejects changed alias, target, baseline, unknown digest, membership, duplicate/removal, archive and other metadata. Original raw failure and missing retrospective archive/junction-history coverage remain explicit.

Root attempted to create an additive frozen-authority preparation script under Orchestrator evidence, interpreting this as an overinclusive QA predicate correction under the researcher's probing-fault instruction. Automatic approval review rejected the action: "This is not merely a probe fix: it rewrites the frozen Pre-QA authority and adds an exception for a previously failing protected-path hash check without explicit researcher approval for that scope change." The requested file creation was not applied. No successor anchor, authority, test correction, vendor restoration or native rerun occurred. Root will not bypass this rejection.

Status BLOCKED pending explicit researcher approval of this exact narrow frozen-test/scope correction and corresponding additive authority before resuming the same cycle. Current133 anchor and all prior evidence remain unchanged. Counter stays3/3, breakerOPEN; QA probe faults cost0, no final candidate verdict or fourth repair cycle is invented. No protected scientific regression is established by this metadata ordering change. Native baseline/Meta stereo/head/driver acceptance remains incomplete. No commit, push, merge or tag. All specialist work is held; owner Meta window remains available.

## 37. Researcher-approved exact QA correction and same-cycle resumption

On2026-10-03 the researcher explicitly approved the linked metadata_assertion_proposal.md: "yes apply the prepared QA correction and resume this cycle". This resolves the exact approval-review boundary recorded in section36; it does not authorize another repair cycle, broader metadata changes, vendor restoration or production changes. Counter remains3/3 and all previous failures/evidence stay intact.

Before Implementation, Root froze read-only successor xr-task-03-kit1103-qa1-preqa-anchor.json at the existing external anchor directory, independently held canonicalSHA85bf0b54455ef68012c7957690b506f731a1c181e0a26f99672f0168d9498124. All133 previous obligation objects remain exact, plus the approved scope authority and one new test existence/pass pair:136 total. Root qa_metadata_authority.json rawSHA11ce7862a4b5dea808f3cea7df0957533304c6684d98b230db4fee180c08bc31, obligationdigest1f0ac2ec097b24247b0362308ff76fbe31f4759077cd95f0601a9ed4d3d38223. Old anchors and manifest/source snapshots are preserved; no predecessor is overwritten. freeze_qa_metadata_correction.py and qa_metadata_freeze_receipt.json record the approved operation.

Implementation is delegated only the exact reviewed tests/test_kit1103_migration.py diff4e7f14d3bdac095d8455c1fb2b1158a7c659968608568b10badf8ea2243c266a, expected finalSHA45b460adec399d310fe66c78c9d29a168ecaeb09bff3f1a653545571f721e111. Required original test remains, other22 raw rows remain strict, and new fail-closed coverage verifies the two exact generated variants and rejects all specified mutations. Full units and affected tests precede Root fresh136 gate. QA may prepare only separate wrapper/collector revisions meanwhile; native resumption awaits PRE_QA_READY. QA keeps raw mismatch distinct from approved scope validity and captures complete actual enabled graph with supplemental package provenance. No stage-close/shutdown/scientific/source requirement is waived.

## 38. Approved QA correction applied; separate launch admission readiness failure

Implementation applied exactly the approved test bytes SHA45b460adec399d310fe66c78c9d29a168ecaeb09bff3f1a653545571f721e111. Root source_review_after_qa_correction.json independently confirms all1273 protected files,230 prior evidence files and eight candidate files match expected state, with only the approved test hash updated; branch/HEAD/Task2 reference unchanged. The metadata preservation check and its new negative tests pass.

Fresh Root136 gate using independently supplied canonical85bf0b54455ef68012c7957690b506f731a1c181e0a26f99672f0168d9498124 returned PRE_QA_NOT_READY exit1, with exactly XR3-1103-TEST-PASS-3 and XR3-R3-TEST-PASS-1 failing. Evidence pre_qa_metadata_correction.json. Existing production validate_profile at tools/launch_kit1103.py118 recursively rejects the NVIDIA registry-created uiapp junction inside the new task-owned portable profile. This is a distinct repeat-launch admission issue; it is not corrected or waived by the approved generated-metadata assertion change.

Under DEVELOPMENT_WORKFLOW section4a, failed readiness returns to Implementation without a QA-triggered cycle increment. Root routes narrow Research API/design review inside the ongoing3/3 cycle before further source edits. No new independent native QA has started and no final-cycle verdict is invented. Preserve pinned root/ancestor/ownership protections, source/user-profile bytes, metadata's exact approved two variants and all prior evidence. No profile deletion, vendor rewrite, broad reparse allowance or configuration workaround is approved. QA remains held until a reviewed correction and fresh readiness pass.

## 39. Pinned registry junction lifecycle correction within Pre-QA

Root approves Research repair3-profile-registry-junction-design-r1.md SHAc0db2d0330e07d09eb7cf26f918a681be8b7221f1b090e3646f4b464e1cded8d with one narrowing: only the observed supported Windows mount-point directory-junction mechanism is admitted at the two exact desktop/XR uiapp installation paths; ordinary copied directories at those special entries are rejected. Root independently read public registry cache.install/create_link behavior and checked current manifest/generated/license hashes plus official cached metadata. The supplemental package is the existing uiapp0.0.0+00c488ae bundle, not a new runtime version; current pins do not invent missing historical archive/license proof.

Exactly four existing migration files may change: tools/launch_kit1103.py, apps/kit1103/application_provenance.json, tests/test_kit1103_migration.py and docs/XR_META_SIMULATOR.md. Root-pinned supplemental policy adds only two literal allowed link paths, exact canonical target, mount-point tag, three exact file hashes/sizes and two allowed directories. No-follow traversal rejects all other links and nested target links, changed target/ancestry, unknown/changed files, absent ownership or root escape; recheck identity after reading. Marker, app locks,214 original package graph,4959 kernel members, adapter/scientific/source/settings/vendor/old-profile protections remain unchanged. Owner-approved metadata QA correction remains exact. Dry-run remains read-only and actual launch revalidates.

Root froze read-only approved_profile_application_provenance.json SHA2ff26dbe769d44e7c04fcac47ad6dcd42b4cf3a5a3de8847b9f7dbf969e46151 before Implementation, retaining all original provenance fields and appending only profile_registry_packages. New profile_admission_authority.json rawSHAc565b3048f06b9a355129b53d4f14ca7fdbed72dbc20078971a0f255dff5bd57 records the exact scope. Successor external xr-task-03-kit1103-profile1-preqa-anchor.json canonicalSHA2b68f69478feae079d3f774b4f4e9fb1317bfdf03cf0f7cf44bde87b57b510d0 preserves all136 previous obligations and adds authority plus two test existence/pass pairs:141 total, obligationdigest95852a8f0b510f6ab4bb5e63e49dea79266ed26d39636db2fe6834d88a7df021. All predecessor anchors/source/manifest snapshots remain intact.

Implementation is dispatched within the ongoing3/3 Pre-QA return, with no additional repair count. It must run affected/full tests and required validation/build/dry-runs, preserve all failures and return readiness. Root fresh141 gate is required before independent QA resumes. This correction addresses an ordinary project-owned repeated-launch defect within the approved110.3 migration; no native/scientific/cleanup PASS or further repair cycle is implied.

## 40. Fresh141 readiness and resumed independent final-cycle QA

Implementation froze the four-file profile correction with source_checkpoint.json under implementation/kit1103_migration/profile_registry_correction. Root reviewed the validator and tests; the owner-approved metadata helper/preservation method/new negative test remain exact against approved45b460 source. All original tests remain, and only two authorized profile tests were added. The first new fixture attempt failed on cmd forward-slash path parsing; preserved targeted_1.log records the test-only fault. Corrected targeted13 and full379 tests, original9Meta tests, validators/application validation, deterministic builds and eight dry-runs pass. No profile reset/vendor/scientific change or native acceptance occurred during this correction.

Root independent source_review_after_profile_correction.json verifies1273 protected files,230 prior evidence files and all eight candidate hashes against reviewed scope, with unchanged branch/HEAD/Task2 reference. Exact four changed hashes: provenance2ff26dbe769d44e7c04fcac47ad6dcd42b4cf3a5a3de8847b9f7dbf969e46151; launcherc9961b8f1018756c6700ab8eed0102c2ac585ab66b1eb2e776fbb70a5f053ebb; tests32dc7c94ca04379f9ccd1a6992bce603e3e9297f0696c80e887ae3abdd3c7fcb; developer doc4f176805ec6fe4c9f40f85f9f8ab7769f66db4781abe91940c97708c479e5674. Adapter and other candidate files remain unchanged.

Fresh Root pre_qa_profile_admission.json reports PRE_QA_READY141/141, exit0 and no failed IDs, using independently held canonical2b68f69478feae079d3f774b4f4e9fb1317bfdf03cf0f7cf44bde87b57b510d0 and the external read-only profile1 anchor. QA is now delegated fresh independent offline gates and corrected desktop smoke using a fresh named receipt; historical Tier1 PASS cannot authorize the new launch. Complete public enabled graph and supplemental uiapp provenance must be observed. Previous raw metadata mismatch, source/collector errors and stage-close timeout remain preserved and unwaived. Baseline-first, actual stereo/source/head/driver/shutdown requirements are unchanged. Same cycle3/3, breakerOPEN; QA-only probe faults cost0, a substantive final QA FAIL stops automatic repairs.

## 41. Researcher prioritizes functional visible output; viewport size nonblocking

Independent fresh141/full379/offline/build/dry-run checks passed. Corrected desktop run20261003T215224528093Z-bf696fde70cc46f5a1c1773e9c929842 reached the app and stopped on loaded_root_matches_disk_canonical. Exact retained diff is only the pre-existing viewport RenderProduct resolution1378x720 becoming949x577; DriverCamera root authored default100, composed100, ego/camera local state, disk fingerprints and source closure remain unchanged. Stage close passed and Kit exited naturally with assertion code1. All34 owned identities/endpoints were later absent, but the telemetry child's disappearance within the original30-second bound was not captured; this remains NOT_CAPTURED, not a cleanup PASS. QA is correcting the observer to poll exact owned identities through the unchanged quit-request+30s deadline.

The researcher then explicitly instructed: "the resolution does not need to be perfect. i wanna see if it actually streams/works". Root records exact desktop viewport dimensions as nonblocking and prioritizes a visible-output diagnostic in Meta XR Simulator. This remains Task3 native OpenXR; Task2 CloudXR history is not reopened. QA may revise only its probe's startup comparison for the existing /Render/OmniverseKit/HydraTextures/omni_kit_widget_viewport_ViewportTexture_0.resolution opinion, retaining the raw diff and public viewport/product observations. All other source/scientific/ISO/ego protections remain; no actual layer normalization, source write, renderer setting change or broader exception is authorized. Prior failure evidence is not rewritten.

After corrected basic desktop play/stop/reopen/source/shutdown checks pass, QA may run the already bounded Meta visible-output diagnostic promptly, before the remaining full scientific regression. This order prioritizes the owner's functional question; it does not establish full baseline or Task3 acceptance. Full applicable desktop regression, actual stereo/head/driver/source/cleanup/desktop-after checks and independent overall PASS remain required before readiness/manual acceptance. Production remains frozen at section40,141 authority unchanged; QA-only probe corrections consume no new cycle. Same3/3, no further repair authority or protected scientific change is granted.

Scope clarification for this owner instruction: the same exact desktop viewport resolution property is nonblocking at paused/reopen comparisons as well as initial load. Record every raw value/diff and compare all other root opinions and protected state exactly. This permits comparison-only handling of desktop presentation size, not any change to the real stage, XR source-routing checks, camera settings, scientific state or shutdown deadline. Complete graph classification must use actual public package identities; a captured loop-default name contains a hyphen and belongs to the frozen214 graph, so an earlier split-on-first-hyphen bucket is a QA naming error rather than an additional package/version.

## 42. Corrected desktop smoke PASS; early Meta diagnostic dispatch

Independent QA reports basic desktop smoke PASS for run20261003T220756467419Z-0b3a7f720dda435485c020c98b43e5b4. Public viewport product, stage and context match the exact authorized presentation property; live and composed dimensions both949x577. Play/stop/reopen, authored cameraISO100, remaining loaded-source opinions and on-disk source closure pass. Stage closes, Kit exits naturally0, and all observed owned process identities/endpoints are absent at8.032seconds from quit request, within the unchanged30-second bound. Owner Meta remains open and shared-profile scope checks pass. Independent log review reports no native Error/Fatal/GPU entries. This is basic smoke PASS, not full scientific baseline or Task3 acceptance.

QA-only probe revisions owner_r5/observer_r8 preserve their predecessors and raw evidence. Fresh source admission retains1503 protected/prior files and all eight candidate hashes; unchanged141/379 evidence is reused with its existing authority. No production or vendor correction, new repair count or reset is involved. Counter remains3/3, breakerOPEN.

Under section41 researcher priority, Root dispatches the bounded Meta visible-output diagnostic before remaining full regression. Root reviewed prepare_meta_visible_diagnostic.py: current public adapter status/start/stop, public XRCore eye-color capture only on actual display/session/calibration, strict XR source serialization/ISO/ego-camera guards,19-setting restoration and public callback release. Retired private tracing and old constant assumptions are excluded. Native bound50seconds and one correlated10-second Meta compositor recording remain; collector completion must be observed before wrapper exit. No resolution tuning, rendering claim or manual acceptance readiness is implied. Required remaining head/driver/scientific/desktop-after/cleanup acceptance stays outstanding.

## 43. Final repair3 Quest3 FAIL preserved

Root accepts independent signed qa_report.md/qa_verdict.json in qa_repair_3/acceptance/meta_visible_diagnostic_1/runs/20261003T221724485563Z-4f5bc687317b4506bd8627fdab59921d. Six native samples show enabled XR/session65537 and valid pose, but displayFalse/calibration0 and no eye-color capture or Meta recording. The owner screenshot independently reports no frames received. Native disable timed out,19 settings remained owned and11 values/types differed from originals. Source serialization/ISO100/editTarget/ego-camera and disk closure remained exact. Stage closed and Kit exited naturally1; no forced cleanup. Corrected saved process evidence proves33 genuine owned identities/endpoints absent5.172seconds after quit. Three pre-existing Adobe processes were erroneously included through reused parentPID and are excluded with exact before identities, never terminated. Callback release is NOT_CAPTURED. Full remaining acceptance is unexecuted.

The native-wait bound overrun, post-destruction QA status read and process-lineage collection errors are separately preserved QA faults costing0. They do not remove the substantive missing-output/native-disable/settings failures. Protected1273/prior230/candidate8 hashes and branch/Task2 reference match. Original3/3 history remains unchanged and automatic repair breaker is nowTRIPPED; no additional full repair cycle is granted.

## 44. Explicit owner Meta VR Glasses comparative diagnostic

After the Quest3 result, the researcher identified the exact upcoming Meta VR Glasses simulator profile and explicitly requested: "you can ask the qa to do the run again with this profile and see if it produces any different error or works". This authorizes one comparative diagnostic with that profile and frozen candidate, not a new full implementation/repair cycle, altered acceptance, or reinterpretation of the Quest3 result. StatusQA_RUNNING now applies only to this owner-requested comparison; Task3 remains unaccepted. Preserve all earlier artifacts and record new output separately.

Official Meta xrsim-intro documentation lists Meta VR Glasses and requires application restart after device change because the OpenXR instance captures the profile. Root inspected the owner frontend through supported Computer Use and the installed public metavr CLI: input/device controls are disabled without a connected application; CLI reports the departed runtime endpoint unavailable. No device change has yet been claimed. Root authorizes the minimal same-candidate public setup connection needed to expose Device controls, supported UI/CLI selection of exact Meta VR Glasses, ordinary stop/quit/owned cleanup, then the fresh comparison instance. This setup is not Glasses rendering evidence. No vendor/preferences-file patch, private API, registry activation, production/scientific/USD change or hidden renderer switch is allowed.

QA must independently verify the actual selected/runtime device identity before attributing the comparison, retain bounded native/color/Meta recording and source/ISO/ego/settings/process guards, correct known QA-only collection faults without cycle cost, and compare actual errors/output with the preserved Quest3 run. Root may use the now-available Computer Use skill for authorized device UI observation/selection; this does not waive evidence requirements. After one valid comparative outcome, stop and report; any further repair requires new explicit authority.

Resume note (2026-10-03): the first profile-selection setup was interrupted when Computer Use reported the owner's physical Escape input. Run20261003T222709571932Z-103fa26f98e6420db86994250d48cd2e has no profile-selection acknowledgement and is not a Glasses test. QA records native inactive/19settings restored/ownership clear/source and stage-close PASS, natural Kit26400 exit1,31 genuine owned identities/endpoints absent7.453seconds, owner Meta preserved and1503+8 hashes unchanged. The researcher then explicitly said "resume". Root resumes the same authorized profile-selection setup and one comparison in new evidence, without erasing the interruption, changing production or adding/resetting a repair cycle.

Researcher refresh-rate note (2026-10-03): explicitly retain the Meta VR Glasses profile's configured90Hz refresh rate for possible later use. Supported public metavr runtime status readback at2026-10-03T22:32:38Z reported device.name="Meta VR Glasses" and device.refresh_rate=90.0, preserved in setup_resumption_1/runs/20261003T223131844848Z-fe41014c318a4e27b9ff11e40f75ca59/profile_selection_complete.json. This is a device/profile configuration observation, not measured sustained rendering, decoded video, display timing, or a new scientific timing requirement. Any later use must distinguish configured90Hz from actually measured app/runtime FPS and verify the setting remains current. No code, renderer setting, physics or experimental semantics are changed by this note.

## 45. Meta VR Glasses comparison complete: FAIL, HUMAN_REVIEW_REQUIRED

Root accepts the signed independent comparison report at qa_repair_3/acceptance/meta_vr_glasses_comparison_1/comparison/runs/20261003T223604139381Z-0ce3384739b241d0bef2c5d5c00ee115/qa_report.md and sibling qa_verdict.json. A fresh application instance independently reported Meta VR Glasses with configured refresh_rate90.0Hz through the supported public CLI. This90Hz configuration remains recorded for the researcher's later reference; it is not achieved rendering FPS or a scientific timing requirement.

All11 observed samples retained displayFalse and calibration0. No left/right color image or compositor recording was produced. The profile change therefore did not resolve visible scene delivery. In this run the stop request occurred at46.641seconds, native XR became inactive, all19 owned setting values/types restored, transient ownership cleared, the extension disabled, and source ISO/default100, source serializations/edit target/ego-camera and disk closure passed. Stage close and QA-owned2-to-0 release passed. Native error count0; Kit exited naturally1 due to failed visible-output assertion. All33 genuine owned processes/endpoints were absent7.672seconds after quit; owner Meta remained open. Exact candidate callback3-to-0 remains NOT_CAPTURED. The improved cleanup outcome cannot be attributed solely to the profile, since QA stop ordering also changed.

Fresh preservation verifies1273 protected files,230 prior evidence files and eight frozen candidate hashes unchanged. Branch remains codex/xr-task-03-meta-xr-simulator; Task2 and all original3/3 repair history remain preserved. This owner-requested comparison added no production/vendor/USD/scientific change and did not reset or reinterpret repair cycles. Only task/evidence/probe records and the explicitly requested simulator device selection changed during resumption. No commit/push/merge/tag or further launch occurred.

Task3 returns to HUMAN_REVIEW_REQUIRED, not ready for manual acceptance. Visible stereo, head movement/ego isolation, driver carry, full scientific regression and desktop-after remain unproven/unexecuted. The shared native display/render path remains the unresolved blocker; no project-owned corrective mechanism has been established. Next work requires new explicit researcher authority for further supported investigation, potentially with NVIDIA/Meta support using both exact-profile reports and raw logs. Do not start another automatic repair or diagnostic run.

## 46. Owner-approved extra full cycle 1: shared render/submission boundary

On2026-10-03 the researcher explicitly authorizes exactly ONE additional full XR Task3 repair cycle. Original automatic3/3 failures, the separate Quest3/Meta VR Glasses comparisons and all prior evidence/counters remain unchanged. Count this as owner override cycle1 of1, dispatched once here; no second extra cycle is authorized. Entry manifest and every existing Task3 evidence file are snapshotted under owner_override_1_20261003 before this update. StateRESEARCHING; the historical automatic breaker remainsTRIPPED with only this explicit scoped override active.

Requested workflow: investigation -> evidence-backed corrective design -> implementation only if a concrete supported project-owned correction is established -> frozen Pre-QA -> independent QA. Investigate XR display activation, OpenXR projection/composition layers, actual color swapchain creation/acquisition/submission, Hydra/renderer/XRCore registration, output-resolution initialization, runtime selection and Kit110.3/XRCore-OpenXR109 compatibility. Determine actual enabled livestream.webrtc/livestream.app involvement; do not remove/change components merely because listed. Use Meta Graphics Details/public layer observations where available. Independently test the Meta/OpenXR runtime with a supported minimal sample such as Khronos hello_xr if available. Sample rendering with failed Omniverse output narrows toward integration; sample failure narrows toward the environment/runtime without inventing a project defect. Absence of a sample is not a failure of that runtime.

The common render/display/submission boundary is a hypothesis from preserved session/tracking-without-scene evidence across Task3 profiles and Task2's archived outcome, not an established root cause. Task2 stays closed and immutable. Meta VR Glasses90Hz remains configured provenance, not proof of frames or an explanation. Actual visible stereo scene/color output is mandatory; sessions/poses/stereo metadata/capability queries/render-call counts never substitute.

No vendor patch, private ABI/vtable, USD/physics/scenario/TOR/HMI/scientific/governance change, QA weakening/new exception or fabricated frame evidence. Runtime/GPU baseline replacement remains outside this scoped repair approval. Source edits require Root-reviewed concrete design and frozen additive obligations before Implementation. QA owns independent diagnostics/tests and fixes its own probing faults without extra cycle cost. Exactly four existing roles are reused; preserve source hashes, runtime identities, all prior failures and raw logs. PASS permits manual-acceptance readiness only after all required gates; FAIL ends HUMAN_REVIEW_REQUIRED with exact blocker and smallest owner/NVIDIA action, and stops automatic work. No further cycle without new explicit researcher authorization.

Task2 reuse clarification: the researcher directs reuse of already-tested OpenXR evidence. Research and QA independently identify the preserved Task2 native metadata diagnostic as successful stereo/format queries on Kit110.2/XR109.0/CloudXR6.0.7 with D3D12, while display remainedFalse and visible color was unproven. Reuse those historical facts and negative Eco/public-pipeline observations; do not repeat enumeration as a new success. They do not establish standalone sample rendering under the current Kit110.3/XR109.1/Meta207 combination. No hello_xr run was found in the scoped prior-evidence inventory. New diagnostics must address the remaining submission/color boundary, not merely reconfirm connection/tracking.

## 47. Override1 public submission diagnostic design approval

Root approves Research common-output-boundary-diagnostic-r1.md SHA12e0c38e0f527964147b4f1db4720fc98a63f8df0c57a92804203152d0025767 under owner_override_1_20261003/research, together with the independent QA public_observation_plan.md. This is one unchanged-candidate diagnostic within the active extra cycle, not an implementation correction or final acceptance. Registered left/right LdrColor targets1680x1760 do not establish actual submitted projection layers. No supported project-owned correction is established yet.

QA may prepare separate public read-only probes for the actual enabled extension graph, anchor/physical-to-virtual validity and two correlated Meta layer/status snapshots5–10seconds apart. Keep native50second bound, stop by45seconds, source/ISO/ego/settings and independent cleanup checks. Root may inspect the Meta Graphics panel, select layer/eye previews solely to view details, and preserve visible facts; no layer toggles, renderer controls, private API or profile change. No UI wait may delay stop. Missing or uncorrelated fields remain UNKNOWN/NOT_CAPTURED. No hello_xr sample was verified in the scoped installed inventory; no install is proposed. Historical Task2 enumeration is reused without another ABI query.

Production and existing141 obligations remain frozen; Root fresh gate and exact probe review precede launch. Initial Root gate invocations failed before Python execution: PATH did not expose python; the absolute Python invocation then hit the host StandardOutputEncoding launch error. Their empty output files remain preserved; these are host invocation faults costing zero repair cycles. The installed Python gate is retried through the supported escalation mechanism. Original3/3 and extra1/1 history remain unchanged.

Root fresh gate completed with PRE_QA_READY141/141, exit0 and zero failed required IDs in owner_override_1_20261003/pre_qa_diagnostic_elevated.json. It used the external read-only profile1 anchor and independently supplied canonicalSHA2b68f69478feae079d3f774b4f4e9fb1317bfdf03cf0f7cf44bde87b57b510d0. No source or obligation change was needed. Native dispatch still requires review of the exact newly prepared observer.

## 48. Override1 unchanged-candidate diagnostic outcome; investigation continues

Root reviewed the new independent probe and corrected its import ordering before dispatch; the predecessor is preserved. Final reviewed probeSHAaffa215bbfa217d985c9495c1468eb6f3fa638bc28773d50ff6f4f42d831fcb8. Sampling was narrowed to the first snapshot plus two valid-head phase observations. These QA probe corrections cost zero cycles. Independent admission preserved787 priorTask3 and1503 protected/prior files plus8candidate hashes.

Run20261003T225808267821Z-690931666799492b9022d29b6056eafc/Kit30928 completed with no visible output. Actual enabled graph221 shows renderer/Hydra/XRCore/OpenXR and no enabled livestream.webrtc or livestream.app. Two valid-head observations retained an empty stage anchor path and physical-to-virtual None. Empty path can be default scene-origin; None does not by itself establish the cause. Public getter has no Python display guard but its native implementation is not exposed. Both Meta runtime/status observations succeeded for Meta VR Glasses90Hz; both public layer-list commands timed out after6seconds, leaving actual submitted layers UNKNOWN, not empty. Graphics Details are NOT_CAPTURED; Root's UI host activation timeout/recovery and temporal limits are preserved in ui_observation_1.md.

The signed diagnostic report/verdict under owner_override_1_20261003/qa/submission_diagnostic_1/runs/<run> records stop43.437seconds, native inactive,19settings restored, ownership clear, strict source/ISO/ego/edit-target preservation, stage close and QA2-to-0 release. Kit exited naturally1 for the output assertion;31 genuine owned identities/endpoints were absent7.672seconds after quit, ownerMeta preserved and noHub. Native Error/Fatal count0. Exact candidate callback3-to-0 remains NOT_CAPTURED. Source and prior evidence hashes remain exact.

This is a failed intermediate diagnostic within the authorized override, not its terminal independent QA verdict. Research is evaluating the specific public initial-view ordering difference against NVIDIA's reference. No production change or new repair cycle is approved from the unavailable transform alone. Any controlled initialization test requires separate exact Root design/probe approval and owned cleanup; all existing acceptance criteria remain in force.

## 49. Override1 controlled public initial-view experiment approved

Root approves Research controlled-initial-driver-view-plan-r1.md SHA35ad31e011de13b940048dd4c85ebdcba49cac61b414aa41c0ab47249d7fed73 for one separate diagnostic within this same override. Its evidentiary basis is the current supported public teleport API and the preserved version-qualified NVIDIA reference ordering, together with the current valid-head/unavailable-transform observation. Native getter gating remains opaque; no causal claim or production change is approved.

QA may prepare a separate owned read-only update observer at documented order-1, then make exactly one public schedule_teleport_to_view call for the existing validated ego.camera/current rigid driver-world matrix after the complete design eligibility checks. The sole control operation initializes native transient view state; it must never apply head pose to ego, author source USD, write candidate private flags, change settings or add dependencies. Record attempt/ownership before calling, retain source/root/edit-target/ISO/ego guards, and preserve separate QA attempt and possible candidate calibration attempt. This experimental run cannot certify once-per-connection production acceptance. At most three post-call snapshots; no second probe teleport or retry.

Keep stop-by45/max50seconds and all existing cleanup gates. Public candidate stop remains authoritative. If candidate adopted the anchor, observe its native-inactive detach; otherwise QA must prove inactive/exclusive ownership before one public detach of its own attempted anchor. Uncertain cleanup remains FAIL, never restored by source rewriting. All extra QA observers must be released. Root exact probe review precedes dispatch. The frozen141 production gate remains unchanged because no production/obligation artifact changed; prior snapshots/results stay immutable. A positive actual scene/color result only supports a subsequent narrowly reviewed implementation. Negative or incomplete rendering does not justify a speculative source patch or another repair cycle.

## 50. Native stereo color recovered; narrow production correction dispatched

Root reviewed the controlled probe, added deadline/existing-anchor/session-loss ownership guards before launch, and retained predecessor bytes. Final observerSHAe3202c96a28df301579c4c08c0749a58e7d620483e727fe480a74244b2fc2142 passed ten isolated checks. Run20261003T231745989821Z-bd0f08120b214302b6b656abfcda1ac9/Kit13596 made one public QA teleport at13.282seconds. Native display becameTrue with driver anchor and finite physical-to-virtual transform while candidate calibration_count was still0; actual observer order-1 versus candidate0 was verified. Candidate then performed its separate calibration1. Genuine1680x1760 hmdLeft/right images independently reviewed by QA and Root show cockpit, road, traffic and scene color. Native capture logs distinguish eye poses30.030/29.970; raster differences alone are not the stereo proof. This experiment does not certify one-total-call production behavior.

The signed diagnostic remains partial FAIL: native scene color/source/cleanup passed, but actual Meta frontend delivery is unproven. Its public recording API returned exit1, `Error: this XR Simulator runtime does not support native MP4 recording`. No MP4 exists. Root15 timed UI states overlap the active interval and show the ready screen; the later screenshot is occluded and not scene proof. Do not repeat unsupported recording or treat native PNGs as a Meta frontend screenshot. Exact candidate callback3-to-0 and two later transform fields remain NOT_CAPTURED. Head/driver/fullscience/desktop-after acceptance stays outstanding.

Stop occurred30.469seconds; native inactive, candidate anchor detach, QA receipt cleared,19settings restored, strict source/ISO100/ego/edit target/disk and stageclose passed. Extra QA observer1-to-0 and lifecycle2-to-0 released; Kit exited naturally0,31 genuine owned identities/endpoints absent7.875seconds, ownerMeta retained, noHub/nativeError. Fresh787priorTask3 and1503protected/prior plus8candidate hashes remained exact.

Root approves Research initial-view-production-design-r1.md SHA0d8908bddb0945589d256821081df1c22a9fae32862faf098f3eef2659cc5ec1 for exactly extension.py, tests/test_meta_xr_simulator.py and docs/XR_META_SIMULATOR.md. Initialize the validated driver view once on native/session/head readiness, independently of output; confirm output later without another teleport. Record owned attempt before scheduling; preserve output/loss/source/cleanup gates. This is an evidence-backed project lifecycle correction under the current owner authorization, not a QA exception or Task2 repair. Research's attempted manifest append was rejected as Root-owned; Research left it unchanged, and Root records the handoff here through the authorized role.

Before Implementation, Root froze additive initial_view_authority.json rawSHA3332bfbdcfc6bf0e796a286de73983b8888b5352dba77d7bf9eebd4a305664e4 and external read-only xr-task-03-initial-view-override1-preqa-anchor.json canonicalSHAe67249dec1d4165bdd1decd58a48540d07321b71de1ef91b2a154fe0017fbb01. All141 prior obligation objects are exact, plus authority and four fixed test existence/pass pairs:150 total; obligationdigest a586d4d6bc50d71448f733da71decf3177f2c3ccce3ead5bef93ecca8886e7dc. The obsolete display-before-initialization test assertion is explicitly reconciled with actual recovered scene evidence; every prior test method and output-success/source/isolation/loss/cleanup obligation remains. No broader exception is granted. Prior anchors, manifest and three source files are preserved before edits. Implementation is dispatched; fresh Root150 gate and independent QA with zero QA setters follow. Original3/3 and ownerextra1/1 remain unchanged.


## 51. Orchestrator: exact migration pin reconciliation (same owner override1)

Fresh150 Pre-QA was NOT_READY solely on XR3-1103-TEST-PASS-5; original failure preserved. Research proposal reviewed. Root approves the exact fourth-file proposal and additive authority at owner_override_1_20261003/orchestrator/pin_reconciliation_authority.json. It retains the historical adapter/B3 predicate against the frozen original snapshot and pins the explicitly approved current adapter to c10633ece83077f3c8034a6ebdb1695ff27668b9997771ac138f22f0e929d0ea. No historical authority or other assertion changes; no QA exception. All150 predecessor obligations remain verbatim; successor151 gates independent QA. Original3/3 and active owner extra1/1 unchanged. Implementation applies only frozen proposed bytes, reruns full tests; Root runs fresh gate before QA.

## 52. Orchestrator: fresh151 readiness and independent candidate QA

The exact four-file checkpoint is frozen. Implementation full383, migration13 and affected13 tests PASS; required validators/application validation/build/dry-runs PASS. Root independently ran successor151 with explicitly supplied canonical SHA c202882adeec130ad6b02f6e88067199b8dd1846884281a9156be2d8146068aa: PRE_QA_READY, zero failed IDs, in owner_override_1_20261003/orchestrator/pre_qa_initial_view_pin1.json. State advances READY_FOR_PRE_QA -> READY_FOR_QA -> QA_RUNNING. All predecessor anchors/results and the initial failed150 gate remain unchanged. Original3/3 and extra1/1 ACTIVE preserved.

Independent QA offline validation is dispatched. Revised native smoke has zero QA view setters, exactly one candidate initialization, separate output confirmation, genuine eye color captures, strict source/ISO/19-settings/cleanup guards, and the reviewed public primitive-only named callback snapshot. One bounded public layer-list query after actual displayTrue/current endpoint is authorized; timeout remains UNKNOWN, no retry or unsupported MP4. Root will correlate active Meta UI About/Graphics/Viewport observations using the supported computer-use capability. A native scene capture alone does not establish Meta frontend delivery. Remaining feature/scientific acceptance is not waived. Native dispatch follows final probe review and independent offline PASS; no new repair cycle or acceptance claim.

## 53. Orchestrator: corrected native output and owner observation

Independent offline QA151/151 and383 units PASS. Candidate-only run20261003T235207638953Z-49843779b6f24752b66ce4e53fc8d138 (Kit33116) independently produced actual left/right1680x1760 cockpit/highway/traffic images; Root viewed both. Candidate attempt/initialization/output-confirmation stayed1/1/1 with zero QA view setters. Meta public layer list at exact current Kit-owned endpoint [::1]:50964 returned enabled Projection id0. Layer presence is not continuous-submission/FPS proof. Source/ISO100/disk,19settings restoration, exact named callbacks3-to-0 and clean natural shutdown/owned absence pass scoped QA. Its stop request49.812s stayed within50 but missed intended45; preserve as QA-method timing issue, no new repair cycle.

Owner reported seeing the scene in Meta during that run with intermittent no-frames-received messages; exact statement is preserved in the run's owner_visible_observation.md. Root active UI pixels were occluded and activation timed out; subsequent screenshot was after stop, so active About/Graphics remains uncaptured by automation. Owner testimony is attributed, not fabricated automated evidence. Head movement, driver carry, reconnect/full scientific acceptance are still outstanding.

The owner is now unavailable and directs automated remaining checks only, stopping if intervention is required or this cycle completes. Public documented Meta keyboard controls may be used only after reliable current connected UI/focus/bindings observation with actual head/view/source verification. No guessed global keys. Root approved exact unchanged desktop smoke probe d6b4b2d260b9b89c618a0a44b78954a15104bc1fd651d18aa071e7aea161f489 and fresh151-admission wrapper7be9b1d9acd5b99655a19127cb04cea3520c1eed61556ced310741db18143978 under owner_override_1_20261003/qa/desktop_after_initial_view_1. Next lightweight head observation may use a separately bounded120s total fixture for UI phases; prior50s evidence/bounds remain unchanged, scientific timing/settings are not changed. All source files stay frozen; original3/3 and extra1/1 remain preserved. No overall QA PASS/manual readiness or Task2 repair claim.

## 54. Orchestrator: owner-directed intervention stop, no additional repair

The researcher explicitly became unavailable for manual head input and directed automated remaining checks with a stop when intervention is needed. Root stops further investigation/implementation/native launches at the head-input verification boundary. This is the same owner override1, stopped before full acceptance, with original3/3 and all QA history unchanged. No new repair authorization is inferred; QA navigation/input-method faults cost0. No commit/push/merge/tag.

Desktop-after run20261004T000433332444Z-ca62cc931b0a4f5c85785aec89e5e9ef independently PASS:24 checks, scene/play-stop-reopen, source/ISO, natural0,30exact owned births/endpoints absent7.719s and ownerMeta preserved. This is basic desktop scope, not unexecuted full scientific regression.

Lightweight head run20261004T001047037210Z-d26b2ff46ec740f68f1fb71b784628a5 produced baseline stereo and ACTUAL CONNECTED META FRONTEND SCENE screenshots captured by Root at00:11:26 and00:12:35Z. It ended110.047s with zero keys because Root inspected general keyboard help instead of Input bindings. That QA navigation fault remains preserved, not a candidate defect. Named callbacks/source/19settings/stop passed; natural1 reflected incomplete-head assertion,33owned births/endpoints absent20.922s.

One same-probe QA retry20261004T001546071932Z-52eb97903acb4f859cac770ac18412a3 verified actual Input bindings: Rotate Right=Right arrow, Forward=W. Root focused the observed Meta scene viewport and sent exactly one supported Right key press00:17:23.459-00:17:23.500Z. Public head orientation remained exactly the baseline at the following sample; QA stopped normally on actual_public_head_pose_changed_rotation. No translation/inverse keys or further input were sent. root_current_bindings.png, root_head_input_trace.json and raw observations preserve the boundary. Discrete41ms input/no observed effect does not establish a production defect or prove tracking success. The exposed computer-use API has no documented held-key primitive; smallest next owner action is a sustained manual arrow-key and W/S movement check during a resumed monitored session, with actual head/view/ego/source evidence. No settings change, vendor patch or new runtime installation is requested.

Actual both-eye color, an enabled Meta Projection layer, owner visible-scene testimony and now automated actual Meta frontend scene captures are established. Head rotation/translation, vehicle driver carry, reconnect and outstanding full scientific cases are not accepted. Intermittent no-frame warnings remain recorded; instrumented FPS is not configured90Hz or a stable-performance claim. Task3 is HUMAN_REVIEW_REQUIRED and not ready for manual acceptance. Independent QA may finish only current-run cleanup, final read-only preservation and signed reporting. Root independently rechecked all787 previous Task3 evidence files unchanged and all4 approved source hashes frozen; Task2 ref and HEAD remain663bc46017d6ddff83acb283a8615e2e9c90b546 on codex/xr-task-03-meta-xr-simulator.

### Final cleanup addendum: owner Meta frontend disappeared

Independent QA found the last head retry's owner_meta_preserved=False: exact preexisting MetaPID3308/birth2026-10-02T21:16:22.657114-07:00 was absent afterward. Root independently confirmed at2026-10-04T00:19:34.3936867Z that no MetaXRSimulator.exe, kit.exe or omniclienthub.exe processes remained (orchestrator/final_process_inventory.json); supported UI inventory also had no Meta window. Root and QA issued no Meta app quit/kill/Alt-F4/runtime-toggle action. Earlier closing of an observed settings-modal footer occurred before the retry, not an app-close command. Cause remains UNKNOWN. Last run cannot claim owner-frontend preservation or overall clean lifecycle PASS, even though native candidate settings/source/callback cleanup and owned child absence passed. Preserve this additional independent failure; do not relaunch or attempt recovery without resumed owner direction.

### Independent final handoff received

Root read the independent signed FAIL in owner_override_1_20261003/qa/final_intervention_handoff/qa_report.md and qa_verdict.json. Root retains its narrow results: rendering/frontend scene and basic desktop-after PASS, missing head-input effect requiring intervention, remaining acceptance unproven, owner-Meta disappearance UNKNOWN. No project production defect is established by the discrete-key observation. Final retry native/source/settings/callback cleanup passed with naturalKit1 caused by the explicit QA assertion;33owned births/endpoints absent15.875s. The desktop-after PASS predates the head attempts and is not relabeled as a later desktop test. Protected1273/prior230/current9 and all787 prior Task3 evidence/refs verified. All agents stopped; no further automatic work, commit, push, merge or tag. Task remains HUMAN_REVIEW_REQUIRED; same owner extra1 is stopped pending explicit resumption/intervention, not reset, renumbered or granted another cycle.

## 55. Orchestrator: explicit owner resumption for monitored manual input

The researcher returned, reopened Meta XR Simulator, and explicitly requested resuming arrow-key/input monitoring first while available, then completing remaining authorized checks/evidence and reporting Task3 status. This resumes the same interrupted owner extra1; it grants no additional repair cycle, reset, vendor change or production redesign. All prior signed FAIL/results remain historical evidence unchanged. Candidate adapter and exact migration-test pins verified unchanged; branch remains codex/xr-task-03-meta-xr-simulator. User confirmed Ready now.

QA is preparing a new copy of the already reviewed head probe with only fresh owner-process admission, a300s bounded manual observation window (new phase admission before270s), wrapper420s, and bounded10s actual-effect observation after acknowledged input to avoid sampling before propagation. Same strict head orientation/translation, actual eye images, paused source/ego-camera/ISO,19settings/callback/native shutdown and owner-process preservation gates remain. New reopened Meta identity must be independently recorded; priorPID3308 disappearance remains UNKNOWN, never silently substituted. Root supported UI inventory observes process:D:/MetaXR/MetaXRSimulator.exe/window4786062; OS observes solePID20940/birth2026-10-03T18:21:26.8961200-07:00 with WMI executable field unavailable. Final supported process-path corroboration is pending. No head input before genuine baseline scene readiness. Independent source-admission and frozen151 c202882adeec130ad6b02f6e88067199b8dd1846884281a9156be2d8146068aa authority remain required; no obligation-relevant production changes warrant repeating the already-passed383 suite before this resumed manual check.

## 56. Orchestrator: manual frontend interruption and owner restart

Same owner override1 resumed manual run20261004T012952929030Z-49bc9b47502140deb68d91494f042372 produced native baseline left/right color captures and displayTrue. Root prematurely prompted input from native readiness; owner screenshot and Root actual Meta UI instead showed ready-for-application. No manual input was acknowledged, and no movement result is claimed. Root saved root_meta_waiting.png. Computer Use reported higher Windows integrity for owner Meta20940; this limits automation and is not proof of disconnection cause. Native log explicitly recorded frontend disconnection with runtime continuing. Public default-frontend runtime info returned no app connected while direct current Kit endpoint returned runtime_connectedTrue; these observations remain distinct.

QA requested normal bounded stop and preserved this attempt as frontend/environment interruption, not a new implementation repair cycle. Owner explicitly reports closing Meta and reopening normally after the prompted recovery. New process identity must be admitted separately before retry; prior3308 unexplained disappearance remains unchanged, and20940 replacement is attributed to owner action. Same candidate,151 authority, source guards and manual probe remain frozen; retry requires actual frontend scene observation before any movement prompt. No production/runtime setting/vendor/governance change and no history reset.

## 57. Orchestrator: successful manual capture after normal Meta restart

Normal owner Meta27884/birth2026-10-03T18:34:44.0260680-07:00/exeD:/MetaXR/MetaXRSimulator.exe was independently admitted. Root reviewed retry wrapper1872dc32b8772e68a5d1c38c6dd74bb52a14cada33eaaa29e1df5429d65e9e04, unchanged manual probe109458341dac494ae250cd1df53c9e4a17e8c8eae107da45dce7778a84e54a4c and collector8841480acbbe2228ddbf6767406f8a60c83f0967c2760b7672cd4720c0ff21ce. Wrapper handles owner exit during read-only identity audit without aborting cleanup; admission still requires exact identity. Collector corrects old3308 literal to27884. These QA corrections cost zero cycles; prior attempt and wrapper race evidence remain preserved.

Run20261004T014035473131Z-107b3b801d124002b16fc19a31a0375f (Kit32224) produced actual Meta frontend colored cockpit/highway/traffic scene, captured by Root in root_meta_scene_baseline.png before manual prompting. Meta VR Glasses and90Hz configured were visible; measured90fps is not claimed. Owner confirmed Right Arrow rotated the view; native orientation changed and rotation paired images were saved. Owner first reported W did not visibly move but Up Arrow looked upward. After an explicit continuous W request, owner reported 'its barely moving' and qualified 'ony little , not even noticable'. Both exact statements are preserved. Native translation changed from[0,1.7000000476837158,0] to[18.936721801757812,1.7000000476837158,2.886035680770874] and both translation eye captures/ready marker completed at257.625s. These are raw ordinary device-pose components, not invented physical units or motion precision. The additional upward rotation confounds isolated image attribution; a clear owner-perceived translation PASS is not claimed.

Root informed owner the manual capture portion is complete and no further presence is needed for planned automated checks. QA continues cleanup, image review, vehicle carry/reconnect and remaining baseline acceptance within the same owner extra1. Final overall result remains pending independent QA; native pose alone is not visible-rendering proof and no acceptance gate is waived. No Task2 changes or new repair cycle.

## 58. Orchestrator: owner extra cycle1 closes with independent QA FAIL

The researcher explicitly requested completion of this cycle, no new cycle, and commit only on success. Independent QA issued FAIL on the resumed final manual run: at quit+31.625s its actual process poll was still live, with exact owned Kit32224 plus four children and eight endpoint rows. The required30s shutdown gate failed; no force termination was used. Later normal process absence does not waive the failure. Root read-only observation01:51:45UTC found Kit/Hub absent and the replacement owner Meta27884 still present. The owner20940 replacement is attributed to the explicit owner restart; old3308 disappearance remains separately preserved and unexplained.

Research's manual-head-scale-assessment-r1.md SHA083ff52a37fbcf46bc6ff0819c5980a5c37777a1d6c8e16592df8f6a21eb944c records actual native relativeTrue-to-False/factor1 at activation, source metersPerUnit0.01 and unit-gain physical-to-virtual mapping. This supports a100-fold metric scaling mismatch; exact rendered-eye gain is still not independently measured and the later Up Arrow confounds translation-only image attribution. No scale correction, vendor patch, setting change, QA exception or additional repair is authorized/implemented at this boundary.

Positive evidence remains: frozen Pre-QA151/151, independent383 unit tests and required offline checks; actual both-eye scene/color and Meta frontend delivery; actual head rotation and nonzero ordinary head translation; paused ego/camera/source/ISO preservation;19settings and three-to-zero callback restoration. Full vehicle-carried view, reconnect/lifecycle repetition and remaining scientific/native matrix are NOT_EXECUTED/unproven after the failing tier. Earlier basic desktop-after PASS remains valid only for its earlier run and does not claim a new post-manual desktop test.

Status transitions QA_RUNNING -> QA_FAILED -> HUMAN_REVIEW_REQUIRED. Original3/3 TRIPPED is preserved exactly. Owner-approved extra1/1 now ends FAIL; no new cycle is started. QA probing faults retain zero additional cycle cost. Root verified all787 historical Task3 evidence files and all9 frozen candidate files unchanged in orchestrator/manual_retry_final_preservation.json. All prior reports and Task2 history are preserved. Independent final closeout is qa/final_cycle_handoff/qa_report.md and qa_verdict.json. No commit/push/merge/tag; success condition was not met. Smallest next owner decision is a separately authorized scoped repair cycle for supported XR unit scaling and shutdown investigation, followed by the still-required acceptance checks; no runtime/vendor replacement or new QA exception is presumed. All agents stop after evidence closeout.

## 59. Orchestrator: explicit owner additional cycle2, one cycle only

The researcher explicitly authorizes one more complete XR Task3 repair cycle, prioritizing the scale mismatch, supported implementation, remaining fixes and QA, then stopping. Exact authorization is preserved in owner_override_2_20261003/orchestrator/owner_authorization.md. Original automatic3/3 TRIPPED and owner extra1 FAIL remain unchanged; this is separately recorded owner extra2/1 authorized cycle, ACTIVE, with no further cycle granted. Prior visible scene, rotation and nonzero translation successes are retained without claiming correct metric gain.

Before dispatch, Root preserved1259 existing Task3 evidence hashes, copied the current manifest and9 source candidate files, and recorded Git refs/status under owner_override_2_20261003. Branch remains codex/xr-task-03-meta-xr-simulator, HEAD663bc46017d6ddff83acb283a8615e2e9c90b546. All prior evidence remains in place unchanged. Research must first establish the supported scale correction and required assertions, then investigate shutdown using preserved timing/source evidence. Implementation follows reviewed design with a successor frozen readiness authority; independent QA follows PRE_QA_READY. Full remaining acceptance is still required; no scientific/gov/vendor/Task2 change, gate relaxation, baseline replacement or speculative patch is granted. QA probing faults cost no additional cycle. Stop this additional cycle on final PASS or HUMAN_REVIEW_REQUIRED. Commit only if successful under the owner's prior instruction; no merge/tag.

Owner clarification for section59: do not broaden XR Task3 or add things. No feature, integration or acceptance requirement is added. Scale/shutdown corrections and existing outstanding Task3 checks only; reuse valid unaffected regression evidence and do not invent new testing scope.

## 60. Orchestrator: scale design approval and successor readiness authority

Root reviewed metric-scale-correction-design-r1.md SHA260f039ef1dc3a55f571d8b4cc2266e8240a760f9e4548d8b2c64007216546ba and approved only the existing scale/relative boolean False-to-True. Scale factor/value1, source units, all19 owned settings and initial-view/cleanup behavior remain unchanged. Implementation scope is exactly adapter, focused test, developer documentation and exact current migration-pin reconciliation; historical B3/c106 assertions remain against frozen snapshots. No new acceptance requirement or feature is added.

External read-only successor xr-task-03-scale-override2-preqa-anchor.json canonicalSHA91ca90c1b20b2b3e69569e022e0de908edf3742c228fec33bf0531bbaf350bf5 preserves all151 predecessor obligation objects and adds the reviewed scale authority plus focused test existence/pass (154 total). Root supplied this expected digest independently. Approved adapter SHAefd8e11834e93d19658be6a6b168ca483923af9e95a30b6bd492e8ec0dffdbc5; exact migration-test proposal SHA785251e3c74a5bbfe5d8ee16ad65d23d90ddbad515e7f85550e106be41acc262. Root separately corrected the carried-forward human-readable freeze label to cycle2 and recalculated manifest obligation digest5b0a1b53d6f37e80d7bb86bfe79fc189ac51b296022da546af462ddf797e5112; anchor/obligations unchanged and correction evidence retained.

Root also reviewed shutdown assessment3addd3edb2e85a80e0a160c83f31c6f140eb071bd2ba8300fb57ec753747283f and QA preparationaf3483a0b4bea74df63af97b3b2d76bb95023d33a352d13dbee36bb1aea00a2f. No project production shutdown defect is yet established. Root approves preparation of tiny actualquit-call/lifecycle markers, moving full report persistence outside synchronous shutdown callbacks, and contemporaneous owned process/endpoint deadline sampling. Previous31.625s FAIL remains unchanged; no deadline/exception/forced exit. Exact new QA probe diff review and fresh154 readiness precede native execution. Original3/3 and owner additional1FAIL are preserved; owner additional2 is the single currently authorized ACTIVE cycle. No additional cycle is granted.

Additional owner constraint: "also stop and wait for my approval when and if you need mannual input from keyboard". If validation requires owner keyboard input, stop at that boundary and ask for specific approval; earlier Ready/keyboard assistance does not authorize a new manual run. Non-input automated work within the approved cycle may proceed until that boundary. No new cycle or scope is granted.

## 61. Orchestrator: scale candidate readiness and independent QA dispatch

Implementation froze the exact four-file scale correction and recorded all384 unit tests,14 affected Meta tests,13 migration tests, required validators/application validation, deterministic build and eight dry-runs PASS. Root independently ran the154-obligation gate with canonical anchor SHA91ca90c1b20b2b3e69569e022e0de908edf3742c228fec33bf0531bbaf350bf5 explicitly supplied: PRE_QA_READY, exit0, no failed required IDs; receipt owner_override_2_20261003/orchestrator/pre_qa_scale_1.json. State advances IMPLEMENTING -> READY_FOR_PRE_QA -> READY_FOR_QA -> QA_RUNNING. Independent QA Tier1 is dispatched against the frozen checkpoint; native launch remains pending independent admission and exact probe review. No runtime metric-gain or overall acceptance claim is made. Original3/3, owner additional1FAIL and current single owner additional2 remain preserved. Any owner keyboard-dependent check must stop for new specific approval.

## 62. Orchestrator: automated scale observation and requested manual-input pause

Independent Tier1 PASS confirms154 readiness,384 tests, required validators/application validation, deterministic builds and eight dry-runs; prior1259 history and protected/current checkpoints match. Root approved exact scale smoke probe3ec9d72413af9f806a45c5706d9514754e068f15a626b88c421e074c6adf43c2, wrapper231d90cc5f830ff7a35243772fd5c3b03b2b69862b656501b0cab3d9d2cac00d and read-only helper9fce99e88f0141e2f2287b99c1496e131530e5dd36b85490852f7c00ff7960fa after public eye-path verification. Run20261004T022954989169Z-3713f364816d47adbd9e21a1a3482631 (Kit23672, preexisting Meta27884) had45.031s active duration and no native exceptions. Root and QA viewed actual distinct left/right colored cockpit/highway/traffic images. Root also captured actual Meta frontend scene in root_meta_visible_scene.png with Meta VR Glasses/Left eye/configured90fps visible. Earlier startup no-frames message is separately preserved; no sustained90fps claim.

Public source/stage/XR MPU are all0.01; native relativeTrue/factor1 and physical-to-virtual linear row norms100.0000000000001/100/100.0000000000001 support the intended metre-to-centimetre mapping. Actual head and eye virtual poses were captured. These static observations do not replace the pending controlled movement/visible translation check. Root read source/ISO/19settings/candidate callbacks3-to-0/stage-close cleanup passes and natural exit0; independently observed owned processes/endpoints absent by quit+5.016s within unchanged30s. Owner Meta preserved. Independent scoped report/final preservation remains QA-owned.

The owner then supplied a Meta ready-for-application screenshot. Root explained that this is the expected current disconnected state after the bounded test ended and Kit exited, distinct from captured active-run scene delivery. No further launch or keyboard input followed. Per the owner's explicit keyboard-approval constraint, state moves QA_RUNNING -> BLOCKED pending specific approval for the monitored rotation/translation check. Approval was requested through the user-input tool. This is an intervention pause before completion of the same authorized owner additional2 cycle, not a new cycle, exhausted cycle or overall QA PASS. All original3/3 and additional1FAIL records remain unchanged. No commit/push/merge/tag. Remaining existing Task3 acceptance is preserved; scope is not expanded.

Independent QA then signed scoped smoke PASS in the run's qa_smoke_report.md and scoped_smoke_result.json:180 checks, native/error-log review, actual both-eye and Meta frontend scene,33 exact owned births/endpoints absent5.016s, candidate3-to-0 and QA2-to-0 callback release, all19 settings/source/ISO/stage-close/owner-profile preservation. Final1273 protected+230 prior+9 candidate and1259 historical Task3 hashes match. Root read the signed report. This is scoped PASS only; dynamic translation/head-PhysX isolation, carry/reconnect, remaining existing native baseline and final desktop-after remain unexecuted. QA stopped without further launch. Minimal next owner input is a monitored W hold/release with orientation unchanged after genuine scene readiness; Root must review the phase collector before resumption. Owner approval remains pending; all agents stopped at this boundary.

## 63. Orchestrator: owner approves monitored keyboard resumption

The owner replied "ok i am here" to the pending explicit approval request for the next monitored keyboard check. Root resumes the same owner additional2 cycle at QA_RUNNING; all previous cycle history and scoped smoke evidence remain unchanged. QA prepares a narrow translation-only phase collector for Root review, with fresh frozen154/source/owner admission and unchanged shutdown guards. Owner will be prompted only after Root observes the actual Meta driving scene. No production change, additional cycle or scope expansion is authorized. Paused-world checks must not start physics merely to make a reader available; unavailable physical-state reads remain explicit and existing later controlled carry validation retains its scope.

Root reviewed translation_observation_1/meta_visible_probe.py.diff and approves probe SHA4e99d33c2ab92737778c4d3445e8c9474020a477da6be4192e7c1dfe8cb98b63 with unchanged reviewed wrapper231d90cc5f830ff7a35243772fd5c3b03b2b69862b656501b0cab3d9d2cac00d/helpers. Bounded180s total,150s phase admission cutoff,160s loopstop and10s post-ack actual-effect observation; no source/cleanup/30s shutdown exception. Public baseline/translation scale and genuine eye captures retain exact orientation confound detection, paused source/ego-camera guards, and read-only public PhysX availability distinction. Fresh154/source/owner admission and static parse precede this single launch. No repeated unchanged full offline suite is necessary.

## 64. Orchestrator: owner-confirmed visible translation captured

Run20261004T025009834885Z-4d75b98230214121a20b33105125bea2 (Kit19044) produced actual Meta driving scene before Root prompted input; root_meta_baseline.png and root_input_prompt.json preserve this. Root later observed the forward roadway view with cockpit frame/mirror out of view and saved root_meta_movement_observed.png. Owner replied exactly: "viewpoint moved. but vehicle stayed there( this is for different task so dont fix it in this one ). but yes when i pressed w it moved". The actual acknowledgement is preserved in translation_completed.json; no measured key-down duration is inferred. Root acknowledged the intended view/vehicle separation and will not add vehicle-control work.

Translation phase captured at141.921s with both eye images, unchanged orientation, physical head displacement approximately5.2111 along forward axis and virtual displacement521.1098 scene units under sourceMPU0.01; raw values remain in translation_phase.json. Root viewed the genuine post-input left/right scene images. Source/paused ego-camera guards and native cleanup remain independently assessed by QA. The optional read-only PhysX getter returned ret_valFalse while physics was paused/uninitialized and logged an error; this is explicitly NOT_CAPTURED, never fabricated physical-state isolation or a zero-error claim. Root directed precise QA-probe attribution and preservation; no new repair cycle, blanket exception or production fix is inferred. Actual controlled-trial physics/carry verification retains its existing scope. Owner keyboard input is complete; QA may finish remaining previously authorized automated checks after scoped report/admission, asking again before any new manual input.

Root read independent qa_translation_report.md: scoped translation observations PASS, with the paused PhysX TEST_ERROR/NOT_CAPTURED gap retained. Four native Error rows form two query-error pairs at the two optional QA body-read boundaries; raw logs are preserved, not waived or described as error-free. Active duration150.796s within180; naturalKit0,31 owned birth identities/endpoints absent3.344s, original19settings/named candidate3-to-0/QA2-to-0/sourceISO100/disk/stage/owner-profile cleanup PASS. Task3 overall remains in progress. Root permits preparation of the already-scoped saved-trial carry/reconnect fixture for exact control/reader review; no vehicle-control implementation or additional manual input.

## 65. Orchestrator: existing automated carry/reconnect fixture admission

Root reviewed the exact existing public-control composition in carry_reconnect_1: carry_controls_readonly.py7f625ef7ea370e17a4bc0d84219d854d0a26405ca0b0eecd5b41848f4e4e04e0, public zero-owner binder and exact saved ego_automation_test/fixed_visual_only. One XR-off and one XR-on partial interval use identical unchanged public prepare/run/ABORT/reset controls; <=60s wall/5s simulator time each, no scenario timing or controller modification. Running-only public PhysX reads require real valid pose; paused reads are removed. Genuine carried-eye and explicit stopped reconnect pairs, unchanged driver-local/anchor/head, exact19settings/sourceISO/callback/owner/process gates remain. This partial fixture does not substitute for full required baseline checks.

Root found QA cleanup/identity observation gaps before launch and routed narrow probe corrections without cycle cost. Reviewed revised outer probe a72d5ac2ce5a1acee3f52177ca8428cb4cf050d5d69884b6acf3eead33f1af3b supplies and audits independent service teardown records, post-service loaded source/ISO, actual device identity and typed native scale observations. Moving-source reader retains full opinions/text and explicitly states value equivalence is NOT_ESTABLISHED_BY_KEY_MATCH; common mutation keys are not a scientific-invariance waiver. Current reviewed wrapper231d90cc5f830ff7a35243772fd5c3b03b2b69862b656501b0cab3d9d2cac00d unchanged. Native fixture bounded240s, wrapper420s, shutdown30s unchanged. Exact checkpoint and fresh154/source/owner admission gate the authorized launch. No manual input, production edit, new repair cycle or scope expansion.

First carry run20261004T031316260789Z-d106b625d8fb4407a873b6d0621afd60 (Kit34380) failed before service factory, trial or XR activation: the old QA binder's250000 Python-object collection cap was exceeded. Root classifies QA_TEST_ERROR, zero cycle cost, no established project defect. Used helper/run evidence remains immutable. Root approved preparing a successor bounded1000000 collection budget with actual length/cap and timing recorded, retaining COMPLETE untruncated inventory, all exact source and zero-owner/stale-object predicates, and no factory retry. Exact diff/hash review precedes any retry. Natural exit1 reflects QA assertion failure; the wrapper's combined exit0-plus-absence flag remains false, while actual timed process samples must be assessed separately for absence. Source/ISO/disk/native inactive/candidate callback/stage-close guards passed; no-service cleanup failure is retained rather than hidden. No production or governance change.

Root reviewed successor binder e151c6d3a9fa99faeccd351a3389b2ccf90b923cd2a26bf11095acaf099a74e4 and probe7f1b1c6f36c22f2689fd42503b6132b6989037fcb5b503cdb2cf79a00a23962a; first failed attempt owned resources were absent8.969s despite deliberate QA exit1. Retry20261004T031648652801Z-8151e776b29f4bf8b6b80397c8171688 (Kit34712) scanned complete304640-object inventory and admitted exactly one normal public owner chain, then failed before trial/XR at source_immutable_after_public_factory. Actual diff adds only existingego controller brake/handbrake/steerLeft/steerRight defaults0. Research and Root verified unchanged StudyService91 -> PlatformRuntime defaultfactory -> ScenarioManager152 -> EgoController83/_zero_controls102-118 as the normal writer. These are simulator-owned initialization opinions, not XR authoring. Root classifies the mistaken phase comparison API_ASSUMPTION_ERROR/QA_TEST_ERROR, cost0.

Successor QA design preserves raw opened source, verifies ONLY those four exactzero default additions and allotherfacts/ISO/ego-camera/edit-target/disk unchanged, then freezes the COMPLETE postfactory/postprepare loaded baseline BEFOREXR. Every attribute remains in subsequent paused XR/afterdisable/postservice comparisons; no source rewrite, normalization, ignorefield whitelist, production change or new QAexception. Exactdiff/hash review still required. Failurefiles must become phase-specific. Prior failure writer reused filenames, but preserved checks at allthree phases carry exactsame serializationSHA4d4c314851c7414bd24fb9e9e5727cc37e84ce89fcb329b5845a0d0fbdca214e, allowing explicitly attributed reconstruction from retained rawtext without invented observations. Used evidence remains immutable; current single owneradditional2 remains active.

## 66. Orchestrator: owner scope question and applicability review

Owner asked "is this all even in the scope of the current task?" Root temporarily held new launches and reviewed TEST_MATRIX35-39/53-79, QA_PROTOCOL66-79 and original Task3 criteria. Driver-view following, head/ego isolation, reconnect, source/settings/callback/shutdown and desktop-after are explicitly within Task3. Owner-approved Kit110.3 migration requires applicable protected-baseline regression; this is validation of existing behavior, never authority to change physics/scenarios/TOR/HMI/provider behavior. Prior reports and admitted baseline matrix remain preserved; required but unexecuted criteria are not silently passed or waived. External-provider adversarial requirements are conditional on affected external-provider scope, not an automatic new Task3 campaign, and no such new fixture execution is authorized here.

Root acknowledged that QA probe preparation had become more elaborate than necessary. Immediate work stays the minimal existing saved-case driver-carry/reconnect, exact source/cleanup and current desktop-after requirements. The XR-off paired partial interval only attributes normal source changes for that same carry case; it is not a new scientific scenario. No vehicle-control fix, feature, QA framework expansion, provider/HMI/configuration campaign or additional cycle. User's manual movement evidence remains preserved. Preparation hold lifted only for narrow reviewed factory-predicate correction; exactdiff/source/owner checks still precede launch. Any further required manual input remains separately approval-gated.

Root reviewed carry_reconnect_4 run20261004T032533805192Z-c3c30c983c5d4640b35e356a528d07c0: exact normal-factory attribution and saved-case preparation passed, then the QA Sdf reader incorrectly assumed every Layer.Traverse path had a Python SdfSpec. It stopped on an authored connection-target node before trial run or XR activation. Natural exit1 preserves the QA assertion; exact owned processes/endpoints absent5.109s, owner Meta preserved. Classification is QA API_ASSUMPTION_ERROR/TEST_ERROR, zero cycle cost, no established production defect.

Root reviewed successor carry_reconnect_5 probe a1b97c59b682e68781e2054553ff04fedc22a702c50c7d9fe514d3fc226719e7 and reader530cbd1ba629887ba1b809016e36156176ec3b4d09377d29c3d43abd9e17f64d exact diffs/public API provenance/selfchecks. The reader retains target-node evidence only with public target-path classification, a real parent property and exact authored list membership; unknown missing specs still fail. Complete parent opinions and raw source serialization remain retained. A second narrow correction freezes the real complete reference postprepare source before running, preserving raw opened/postfactory records. Used prior files remain unchanged. Fresh154/source/owner/process admission precedes the same original carry/reconnect validation; no new feature, manual input, production edit, acceptance exception or cycle.

Carry r5 reached real public saved-trial run with a valid finite PhysX pose, but only one sample at time_s41.794503: expensive synchronous QA source-opinion collection before publicrun crossed the intended absolute5s partial interval. Research verified unchanged ScenarioManager1374-1393 consumes app event dt only while playing; existing publicrun starts at0 then plays. Root classifies this probe interference as QA_TEST_ERROR, no production/scientific defect established and zero extra cycle cost. Preserve all raw timing/body/source/cleanup results. The same absolute5sim/60wall limits remain; relative-time reinterpretation is not approved.

Root approves preparing a narrow successor: retain complete raw authored source and identity/ISO evidence, eliminate redundant large-array expansion/repeated evidence serialization, and await two ordinary app updates while still paused after all heavy reads before existing guarded publicrun. Verify public trialtime0 and paused status; do not inject dt, write clocks/timeline, tune scenarios or remove ownership gates. Current lightweight perupdate guard has no GC; complete percontrol inventory remains. Exact diff/hash review precedes retry. This corrects the QA method only and does not authorize features, wider baseline campaigns or another repair cycle.

Root reviewed r6 timing/raw-source diffs: complete authored texts retained, source attribution remains explicitly PENDING_REVIEW and blocking after native exit, same absolute5s/60s bounds and all ownership gates retained. Before launch Root found compact evidence references would overwrite repeated labels (reference/XR running_samples and repeated control records). QA must use unique sequential artifact names and reject existing targets; prior used evidence stays immutable. This preparation-only evidence correction costs0 cycles and does not change acceptance or application behavior.

Root approved final r6 probe d8f0ba1d2a865b3a45683503daf8c281a1b8aac7ec084c878a2090bcee641e9a, controls531c0206862dd91c03a67212991b8df5c7ffd6acf7b502cd2d25ce27a1fe9b0c and raw reader5be3cf46f4de479918a1b75e81e1d04d9ba9d5bbedfa198b6a343eea5b8ebd48. Unique sequential artifacts reject existing paths; wrapper231d90 and bindere151 unchanged. Independent source attribution remains blocking until exact post-exit review. Fresh frozen154/protected/prior/candidate/owner/no-Kit-Hub admission precedes the same automated carry/reconnect run. No manual keys, additional production edit or cycle.

R6 run20261004T034853588085Z-e5c675d081ba41ea95fa715c0ca77ed5 (Kit29488) passed the corrected timing collection: reference actualsim1.652-4.774 and XR1.602-4.800, seven samples each. Genuine initial eye-color files were produced. It then stopped at actual_virtual_eye_travel: valid public PhysX z0.0004485-to49.10936 and driver USD world translation changed, while public virtual-left translation remained[33,182,-64]. Root routes API_ASSUMPTION_ERROR/UNKNOWN to Research to distinguish anchor-relative getter semantics from a real driver-follow defect using supported APIs. This is original AC5, no vehicle-control fix or additional cycle. Reconnect and carried-after images remain unexecuted; no PASS from metadata. Early-assert cleanup source comparisons occurred while ordinary simulation was still active; preserve raw failures without assuming XR source authoring. No further native launch or production change pending this narrow classification.

Research assessment carry-anchor-readonly-assessment-r1.md SHA2dbab485bb872582003526f1109ce274138f85d71ccb5c488c8833199781d0ad confirms public virtual-world descriptors include anchor/scaling; no supported relative-pose reinterpretation. NVIDIA reference idle navigation updates are only an unproven integration lead, not an approved production correction. Root approved diagnostic r7 probe2470845b4a2a6f5f51c3f4f0534bcf7d4c17d706db7bcc09abb500a58abc844c: one public core driverworld read per existing sample and existing genuine AFTER-eye capture before the unchanged failed criterion. Same candidate/control/bounds/source/ownership; no new trial, setter, navigation call, manualinput or cycle. Capture timestamps/native pose logs remain distinct from prior sample time. R6 natural assertion1, owned/endpoints absent6.984s, owner preserved; raw source-phase/cleanup observation failures remain explicit.

## 67. Orchestrator: owner additional cycle2 ends on actual driver-follow QA failure

R7 run20261004T035734181539Z-d46e44e9998b49ffb9ee3403df3dbceb (Kit31140) resolves the reader ambiguity: public core driver-world translation changes from[29.999815,182.74905,-63.99955] to[29.97097,223.08859,-36.91245], agreeing with moving USD/PhysX, while the physical head remains fixed and XR virtual/capture poses remain at their initial positions. Actual both-eye AFTER scene images exist, captured later than the running samples. Independent QA and Root viewed them: cockpit frame/mirrors/dashboard move relative to the fixed view, with the dashboard obstructing the roadway. This is visible AC5 driver-camera following FAIL, not an evidence-reader or metadata-only failure. Root's later Meta UI observation occurred after the brief run stopped and is not claimed as live frontend proof.

The authorized owner additional2 cycle has completed implementation, frozen Pre-QA154 and independent QA. Original automatic3/3 TRIPPED and owner additional1 FAIL remain unchanged; additional2 now ends FAIL. The preceding QA API/timing/instrumentation errors cost zero additional cycles and remain preserved exactly. No further repair, investigation, native launch, production change, commit, push, merge or tag is authorized by this closeout. Status transitions QA_RUNNING -> QA_FAILED -> HUMAN_REVIEW_REQUIRED. Task3 is not ready for manual acceptance.

Positive current evidence remains: one production boolean scale/relative False-to-True,384 offline tests and required validators/build, frozen154 readiness, genuine stereo scene/color and Meta frontend delivery, owner-confirmed rotation and current isolated visible W translation with correct metric gain, paused ego/camera/source/ISO preservation, clean scoped-smoke natural0 shutdown and setting/callback release. Current driving source value attribution is not promoted to complete scientific invariance; failed early-exit source/cleanup observation records remain explicit. Reconnect, final desktop-after and remaining applicable migration runtime baseline are unexecuted at the failure boundary, not waived.

Root independently verified all1259 pre-existing Task3 evidence files unchanged after r7 and both current HEAD and preserved Task2 ref663bc46017d6ddff83acb283a8615e2e9c90b546; receipt is orchestrator/final_extra2_preservation.json. Final independent QA report/preservation are being closed out without further testing. Smallest next owner decision, if pursuing this defect, is explicit authority for a separately bounded driver-anchor-follow repair cycle using supported public mechanisms; cached NVIDIA idle-navigation behavior remains only an unproven lead, not a production fix or permission to patch vendors. Vehicle controls, physics, source USD, scientific behavior and Task2 remain outside that correction. All agents stop after evidence closeout.

Final closeout: Root read the independently signed FAIL in owner_override_2_20261003/qa/final_extra2_handoff/qa_report.md and qa_verdict.json (2026-10-04T04:02:56.154057Z), accepts API_ASSUMPTION_ERROR for the unsupported dynamic-follow assumption while exact native mechanism remains unresolved, and confirms HUMAN_REVIEW_REQUIRED. R7 naturally exited1 on the real assertion; actual owned processes/endpoints absent7.141s. QA independently matched1259 historical/1273 protected/230 prior/9 candidate hashes. Root separately matched both source USD/interface hashes and observed no Kit/Hub process, with owner Meta27884 still open. Reconnect/current desktop-after/remaining applicable baseline remain NOT_EXECUTED. All agents stopped; no further authorized cycle, commit or push.

## 68. Orchestrator: explicit owner additional cycle3, failed driver-follow first

The researcher explicitly authorizes exactly one further cycle to correct the observed fixed XR viewpoint when the vehicle/cockpit moves, then finish remaining XR Task3. Exact authorization is preserved in owner_override_3_20261003/orchestrator/owner_authorization.md. Original3/3 TRIPPED, additional1 FAIL and additional2 FAIL remain unchanged. This is separately recorded owner additional3 ACTIVE, not a reset or permission for another cycle/task. Branch remains codex/xr-task-03-meta-xr-simulator at663bc46017d6ddff83acb283a8615e2e9c90b546. Root preserved1932 existing Task3 evidence-file hashes, prior manifest, Git refs/status and nine candidate source files before delegation.

Begin from established r7 AC5 visible driver-follow failure; do not rerun prior QA from scratch. Reuse valid previous PASS results with source/dependency provenance, rerun only checks invalidated by the approved fix and required frozen readiness, then required NOT_EXECUTED Task3 checks. Research must establish a supported project-owned correction before Implementation; cached idle-zero navigation is an unproven lead, not a confirmed fix. QA owns its probing corrections at zero cycle cost. No production/scientific/vendor/Task2/governance scope expansion. Pause for explicit owner approval before any manual keyboard input. Overall independent PASS permits commit/push under prior authority and then stop for manual acceptance; final FAIL ends HUMAN_REVIEW_REQUIRED, with no further cycle granted.

Root reviewed Research idle-navigation-controlled-design-r2.md SHA25660f6de5d11f7b69afc3950ed65cb885a756f3050f55961ed036055bde5c8f24b. Preparation is approved for one bounded investigation at failed XR-on AC5 on the unchanged candidate, reusing the same-source historical XR-off reference. Current documented xr.pre_sync_update/order0 plus public schedule_apply_viewport_navigation with five zero arguments is a hypothesis, not a confirmed fix or equivalent to the older reference event. No historical event alias/fallback, repeated teleport, anchor setter, input injection, source edit or production change. Exactly one probe-owned callback must stop/release before candidate disable; full paused source/ISO/local-camera/head-offset guards and genuine BEFORE/AFTER color are required. Prior154 readiness may only be cited with verified unchanged source/authority applicability; no fabricated successor gate or repeated prior QA. Exact probe/diff and admission review still precede launch. This preparation is not independent acceptance and does not authorize reconnect/desktop/baseline execution before the hypothesis result is assessed.

Root reviewed final diagnostic probe d3b0ae88d947dca68ce8d58f628227d00e8579ade6962d6777727dc4b53609f9 and15 helper hashes, authorized by controlled_diagnostic_1_authority.md. Run20261004T043854428024Z-8d45c61d5966421d9e0a30a3669922c4 (Kit32320) produced actual initial both-eye images/native output, then current literal pre-sync subscription received zero events over three ordinary paused app updates: attempts0/calls0, no callback loss/error. It stopped before public driving with explicit NOT_EXECUTED/inconclusive phase receipt, not evidence that zero navigation fails or a production repair fails. Named probe ownership released1-to-0. Research is checking exact current supported event binding/scheduling; no production change, historical fallback or further native launch is authorized pending that review. QA probing faults cost zero additional cycles; owner additional3 remains active and all prior history is preserved.

Research r3 addendum9d7ff472b1cebea1de3c10faa703dad67a35c9688943b0566b29c351f76e1223 establishes current installed109.1 NVIDIA test_utils/xr_test.py191 uses XRCoreEventType.pre_sync_update directly/order-1. Root independently read that exact public reference. Prepare a minimal successor using this member without int/str/hash conversion or fallback, with actual delivery/type receipt and all existing zero-call/source/head/carry/cleanup controls. This is a source-backed correction to the probing event binding within the same investigation; production remains unchanged, with final exact diff/hash review required before launch.

Root authorized diagnostic2 exact98c99c probe/ffc56d helper/8ff58f wrapper. Run20261004T045319235399Z-af4004de7b3a45bc8171c1dd2118ab48 stopped before factory/XR because the copied QA folder omitted public_binding_receipt.json. This is QA_TEST_ERROR, zero cycle cost. Used run/code preserved; successor3 restored the identicale010bfd receipt with no code/predicate change under controlled_diagnostic_3_authority.md. Actual diagnostic2 owned processes/endpoints disappeared9.328s, natural assertion exit1; no mechanism result.

Diagnostic3 run20261004T045557639395Z-cfb746352e384e5fbffe29e18813807d (Kit12796) exercised the direct current public event successfully:54 deliveries/attempts/completed five-zero navigation calls, actual typed pre-sync event5310400332753717324, no callback loss/error. Paused source/head/one-initial-view guards passed before driving. Original actual_virtual_eye_travel still fails: virtual eye remains[33,182,-64] while real vehicle/driver move. Root and independent QA inspected genuine BEFORE/AFTER eye images; cockpit dashboard/pillars/mirrors visibly shift relative to the fixed view. This is a negative controlled result, not a supported production correction. Probe subscription releases1-to-0; full source/cleanup review remains in QA's report. Conditional production design96cdb63cba94b9ed569a1d30fd4888d8f7ede5bc9e234c54a5931c52cd636f7a is NOT activated. Research is assessing remaining public anchor/configuration contracts narrowly; no new launch or production change is authorized yet, no new cycle or later acceptance tiers started.

## 69. Orchestrator: supported moving-parent anchor candidate

Owner steering asks whether fixed driver position plus head rotation causes the mismatch, then asks to connect XR eye movement to the driver camera. Root distinguishes fixed-local DriverCamera from its live parent/world pose; the stationary-head diagnostic rules out added head rotation alone as the observed cause. Scope remains existing XR view composition, not gaze tracking or vehicle-control work.

Research moving-ego-anchor-proposal-r1.md SHA25646f9c42a0b65b2e7a7d746a2522265c925eb662d6f6b5d46b2d0ad962407b2f8 supplies a narrow supported candidate: public schedule_teleport_to_view separates anchor prim from initial view. Current SDK permits that separation; compatible NVIDIA reference uses enclosing-model/camera view and demonstrates moving Xform anchors. Root approves preparation of a four-file candidate using the exactly validated existing manifest ego Xform as native anchor and the unchanged validated ego.camera world matrix as the sole initial view. DriverCamera local/source values and native head/eye composition stay untouched. This remains a hypothesis requiring actual rendered follow; no claim Camera anchors are categorically unsupported. No zero-navigation callback, custom flag, settings expansion, repeated teleport, manual pose recomposition, monkeypatch or vendor change.

The successor native-anchor predicate must require exactly the validated ego role, separately from the unchanged driver-role/view predicate ego.camera; no either-path allowance or acceptance waiver. Prior frozen authority/history remain intact. Implementation may prepare proposed copies/diffs only until Root freezes exact successor hashes/authority. Scope is existing adapter, focused adapter tests, exact migration live-source pin reconciliation and Task3 documentation. All prior tests/pins remain with explicit historical snapshots. Focused tests cover distinct anchor/view, invalid role/hierarchy/rigidity and late done-callback ownership.

Diagnostic3 also recorded one real native asyncio Error: _stop_done accesses deleted _stop_task after public extension disable. Root accepts this as a project-owned lifecycle defect, separate from probing faults. Include only the supported minimal identity guard getattr(self, '_stop_task', None); an untracked/completed callback becomes a no-op, while still-owned cancelled/incomplete-task failure and ownership guards remain unchanged. State/source/settings/callback checks passed and owned process/endpoints disappeared5.078s, but this log error prevents clean-shutdown PASS. Its exact traceback and signed QA report are preserved. Owner additional3 remains the sole active cycle.

Root reviewed all four proposed files and froze successor161 obligations before live application; all prior154 are unchanged. Read-only anchor xr-task-03-moving-ego-anchor-override3-preqa-anchor.json has independently supplied canonical SHA256b07d7f492cc878f0e3be2561487d6cd3c6bbae3bee5ee32e3e96f6c669fc2de8. Exact Root authority e8dc205a4596437bbe714cf4e3e8a41ee98eaa22bb717ce43ee6f9aaaad432f0 and approved source hashes are in orchestrator/moving_anchor_freeze_receipt.json. Implementation applied the exact approved four-file proposal, passed17 Meta plus13 migration tests and project/application validators, and preserved1932 prior evidence/1273 protected/896 Task2/331 old critical files. Five other candidate files,214-package provenance/runtime/app inputs and59 effective unchanged package inputs support reuse of earlier unaffected validation. No full384/build/USD/dryrun or earlier native QA was replayed.

Root executed the unchanged harness against the trusted successor anchor: pre_qa_moving_anchor_1.json is actual PRE_QA_READY161, zero failed IDs, exit0. State progresses READY_FOR_IMPLEMENTATION -> IMPLEMENTING -> READY_FOR_PRE_QA -> READY_FOR_QA -> QA_RUNNING. Independent QA is delegated at failed AC5 with candidate-owned anchoring only, no QA navigation/pose setter. Exact native ego anchor and separate DriverCamera view predicates are required; original visible-follow, source, head isolation, reconnect and cleanup acceptance remain intact. Final wrapper admission and independent affected-offline PASS precede the native run; no manual input or later task is authorized.

Root independently reviewed affected offline QA PASS (30 tests and both validators), exact wrapper4 SHA2565b2f26f5f1c64445793684d152b12cf28dcca580de1b46e0bf7b2f1713b507e2 and label-only successor diff. Final dispatch authorizes one existing carry/reconnect run with actual Root161 receipt and trusted digest; no QA view setters, no manual input and no new cycle. Genuine rendered carry remains blocking before reconnect/later cases. Preparation checkpoints remain historical snapshots; current admission is the signed affected receipt plus actual Root gate. If actual candidate carry fails, end this authorized cycle with preserved independent FAIL evidence and HUMAN_REVIEW_REQUIRED.

Run20261004T052806332839Z-aedf1b58d2f140dd8cd5b88af62127e0 (Kit6964) collected current-candidate carry and explicit reconnect with six genuine eye images. Root independently inspected both BEFORE/AFTER eyes: cockpit pillars/header/mirror/dashboard retain their driver-relative placement while exterior scene changes, unlike the prior fixed-view failure. Native collection records carry/reconnect assertions passed; independent source-writer/image/log review still determines scoped QA verdict. Natural Kit exit0, no forced termination, actual owned identities/endpoints absent within30s and owner Meta preserved. This is not a claim of a new contemporaneous Meta frontend screenshot. Root post_carry_preservation.json independently verifies1932 historical evidence files unchanged, both source scene/interface hashes unchanged, HEAD and preserved Task2 ref unchanged. Remaining admitted desktop/migration checks and overall independent verdict remain pending; no additional cycle or manual input.

Root reviewed and conditionally dispatched current desktop-after wrapperd3affe9f5679d0c2cec0663f9ff9e0a710653a23e676825a003ac6451237839f with unchanged approved smoked6b4b2d260b9b89c618a0a44b78954a15104bc1fd651d18aa071e7aea161f489. Launch follows signed scoped carry/source PASS with current161/source/owner admissions; original exact desktop presentation exception and30s shutdown bound remain unchanged. This completes an existing NOT_EXECUTED final desktop criterion, not a replay claimed as new scope. The remaining baseline preparation is limited to the previously admitted eleven saved cases and source-backed corrected m7 raw-None case; separately proposed provider/adversarial fixture plans are not newly activated.

Root read the independent signed scoped_carry_reconnect_result.json/qa_report.md (2026-10-04T05:37:46.495140Z) and accepts scoped AC5/reconnect PASS. All239 assertions, genuine stereo before/after/reconnect review, strict paused source/ISO/local-camera and full moving-source writer attribution pass; no native Error/traceback.19settings, candidate3-to-0/service1-to-0/QA2-to-0 callbacks, inactive native/stage close and natural0 shutdown pass, with exact owned process/endpoint absence6.516s. This is not full Task3 PASS and not a numerical cross-version trajectory-equivalence claim. Desktop-after run20261004T053806933948Z-5f93a600551740f8b8f7ef0d662b3ede is collecting the remaining desktop result. All original cycle counters and earlier failures remain unchanged.

Root accepts independent current desktop-after scoped PASS24/no native errors/natural0/owned absence8.266s at desktop_after_moving_anchor_1/desktop_smoke/20261004T053806933948Z-5f93a600551740f8b8f7ef0d662b3ede. Source/ISO and exact existing desktop presentation exception remain as signed; graph is identical to the prior reviewed desktop graph. Task3 overall remains QA_RUNNING.

Root reviewed and dispatched the remaining existing saved matrix only: saved_cases_probe.py512387b2a9555326d6bb7be49c382209ebba8a4d28e4076a3ff609fae2c8ce4b, corefe923aa8b720bb0dc8eb055ea929b573117532c8e0eb929833cdb7b06500f39e, wrappere1b5261ec93ea2d155e5dd75454cc6118fbca34a86fcd45fa061566a545e73c7, receipt613a1b903dfe91a252a02dc6247e792f95bd40640c9ccd794c7a4d17075887e6. Explicit indices0-11 comprise the eleven exact saved cases plus corrected m7 selected-Condition rawNone retention. Current161/read-only b07d7f authority, source/owner/admission guards precede launch. Exact saved inputs and public lifecycle are unchanged. Root verified manifest traffic roots, normalized selection, actual HMI fields and scheduler/log timing provenance. QA preparation-only schema/path corrections remain zero cycle cost, with unused predecessors retained.

Per-case180wall/120sim/18000updates/2048sample limits remain. The finite aggregate scheduling ceiling is3000s native/3060s wrapper from12 existing cases plus preparation/collection/startup/teardown allowances; actual post-quit process/endpoint absence remains30s. These are QA scheduling bounds, not scientific timing changes. Each case keeps immutable collected evidence and requires independent source/log review. No invented numerical trajectory tolerance or heard-audio claim. No C/P/L campaign, manual input, production change or new cycle is authorized. Real protected baseline regression stops; QA-only method correction preserves evidence and resumes the affected/unexecuted cases without replaying prior PASS.

## 70. Orchestrator: owner additional cycle3 ends at protected desktop-source failure

Saved matrix run20261004T055830377193Z-51ef5ff7406c453d82e278f707745efd (Kit6532) stops in the first exact ego_automation_test/fixed_visual_only case at actual trial1.60963s. The desktop application has no XR adapter enabled. The first playing source guard observes DriverCamera exposure:iso composed100 but authored HasInfo(default)=false/defaultnull, where the prepared source had an authored default100. Root independently confirms the typed before/post-ABORT/post-service-shutdown receipts; source disk SHA25622ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266 remains unchanged. This is a loaded-source authored-opinion failure, not a saved USD mutation, and unchanged composed100 does not satisfy the protected authored-default gate. No version-introduction or vendor-cause claim is established by this run alone.

Per the owner's instruction to stop on protected desktop/baseline regression, Root stops all remaining matrix cases, investigations, implementation and native launches. QA may only finish detached evidence review/signing/preservation. The current owner additional3 cycle ends FAIL, with state QA_RUNNING -> QA_FAILED -> HUMAN_REVIEW_REQUIRED; Task3 is not ready for manual acceptance. Original automatic3/3 TRIPPED, owner additional1 FAIL, owner additional2 FAIL and every prior record remain unchanged. QA-only preparation/probing faults cost zero additional cycles. No additional cycle is authorized.

Positive signed scoped results remain valid within their scope: the current moving-ego anchor with DriverCamera initial view fixes the observed cockpit drift; genuine stereo BEFORE/AFTER and explicit reconnect pass239 runtime assertions, settings/callback/source guards and natural0 shutdown. Current basic desktop-after passes24 checks and natural0 shutdown. Frozen Pre-QA161 and independent30 affected tests/project/application validation pass; unaffected prior evidence is reused with provenance. The first saved baseline case did not complete and the rest remain NOT_EXECUTED, not waived. No current-candidate manual input was requested.

The failed baseline exits naturally1 on the protected assertion, without forced termination. Root reads actual owned process/endpoint absence at5.219s, owner Meta preserved; the wrapper's combined zero-exit/absence flag is false because exit1 is retained and does not itself establish a process leak. Smallest next owner-controlled decision is a separately scoped investigation of the normal desktop camera-authoring/render-settings behavior (or NVIDIA escalation), with explicit authority before any desktop routing/baseline correction. No camera rewriting, QA waiver, vendor patch or scientific change is proposed. No commit/push/merge/tag or new task follows this failed cycle.

## 71. Orchestrator: explicit owner additional cycle4, desktop camera authoring only

The researcher explicitly authorizes one further repair cycle on2026-10-04, narrowly focused on the established desktop camera-authoring failure and then remaining XR Task3 QA. Exact instruction and boundaries are preserved in owner_override_4_20261004/orchestrator/owner_authorization.md. Original automatic3/3 TRIPPED and owner additional1/2/3 FAIL remain unchanged; additional4 is ACTIVE. Root preserved2556 prior Task3 evidence-file hashes, previous manifest, nine exact candidate source copies and Git refs/status before delegation. Branch remains codex/xr-task-03-meta-xr-simulator at663bc46017d6ddff83acb283a8615e2e9c90b546; Task2 ref/history unchanged.

State HUMAN_REVIEW_REQUIRED -> RESEARCHING. Research investigates exact authored DriverCamera exposure:iso default100-to-unauthored behavior under normal desktop110.3 play using existing saved evidence and official/public mechanisms. No source/vendor/scientific/governance changes or QA exceptions. Only a concrete required project-owned correction proceeds through reviewed design, frozen Pre-QA and independent affected QA. Provenance-valid carry/reconnect/stereo/head/desktop/automated positives are reused; affected assertions and unfinished saved cases are rerun only as required. Manual keyboard input remains approval-gated. Final PASS or FAIL completes this one cycle and stops; no further cycle is granted.

## 72. Orchestrator: additional4 desktop routing design and exact freeze

Root approved Research desktop-render-routing-design-r1.md (SHA256 acc88f190c444a2491cd7d50b495bb003970ba3f7f0f38d81b8aa9656b9163d5) under the existing explicit additional4 authorization. The exact native clearing writer remains unknown. The supported prevention changes only the explicit Kit1103 desktop constructor: one final --/app/hydra/renderSettings/saveUsdAttributes=false argument. XR argv, resolved apps/provenance/runtime, source USD/camera ISO values and scientific code remain unchanged. Documentation and migration tests reconcile the exact new desktop argument; historical defaults and evidence remain intact.

Before live implementation Root froze the independently reviewed three-file proposal under desktop_routing_authority.json (raw SHA256 9c4c0eaed230dbf81cc07d3b5bb9561d1a0468d495d836a79bbb49018f81adf2) and read-only external xr-task-03-desktop-routing-override4-preqa-anchor.json, canonical SHA256 b19fe0e63edaca6003efb54014500da2532fca93b5db24358558c02fee920533. All prior161 obligation objects are unchanged, plus seven exact successor authority/test obligations, total168. Frozen manifest digest d60a3c6641fb51aaf3b2556815bbff34840ee1c11cb82fd4d457baa6048b7c47. Implementation applied only the three exact reviewed hashes recorded in the freeze receipt; actual Root readiness is running before QA admission.

Root reviewed the successor saved-case probe. Native effective desktop routing must equal booleanFalse. Full raw layer/source evidence remains recorded; only the exact public stage session layer is separated from protected source ISO comparison, consistent with the approved transient renderer routing. Other layers, composedISO100, authored source default100, local camera, scientific edit target/root and disk closure remain strict. No broad anonymous-layer exclusion or source/physics/scientific waiver is granted. First failed/uncompleted saved case runs first; original12 cases and bounds remain unchanged. Provenance-valid unchanged XR proofs remain reusable. This is the same additional4 cycle; no new cycle or task.

Implementation16 migration tests/project/application validators pass with exact source and preservation receipts. Root first readiness execution was NOT_READY solely because the existing full runtime receipt test exceeded120s while concurrent validation was running; no cause beyond the timeout is assumed and no bound/assertion changed. Root sequential second execution exits0 PRE_QA_READY168/168, raw receipt SHA256 fe4e460869775e0734b70b7bbcb8eae9e3677adfacac0e7e79a4888cd0e133a9. The first result is retained, with zero additional cycle cost.

Root dispatches independent affected QA and, after its offline PASS/admission, the exact existing savedcase0 followed by the unfinished indices1-11. Reviewed wrapper6eb67717982f3e687607b18b0470cf62b77b7350d1a282f9f573d27cfe9942b3, probef21af486b2a887f5fd74887e032492a73b2f535cd459957e86506fe0c132b74b, core1323074fba4d274b5cfe5daceb8cc362b578d383556d1aee64b38ee8b0c047ba. Exact frozen authority/candidate/readiness/owner admission remains required. State READY_FOR_IMPLEMENTATION -> IMPLEMENTING -> READY_FOR_PRE_QA -> READY_FOR_QA -> QA_RUNNING. No production repair, broader QA campaign, manual keys or further cycle is authorized by this dispatch.

Additional4 independent affected offline QA passes16 migration tests and both validators with preserved source/history. A pre-native QA digest-method error was corrected to the public harness digest function without changing the trusted anchor or candidate; fault evidence retained. Native run20261004T192322383135Z-13f7949022f8413393977575bff766d8 (Kit11644) completes original saved cases0-2, preserving authored ISO default100/composed100/local camera/edit target and disk closure through play/reset. Root independently reads the exact first-transition and post-service typed receipts. The new desktopFalse configuration is effective, while readUsd remains absent and useFabric remainsTrue. Exact session opinions are retained separately for attribution.

The same run stops at case3 on a QA assertion that all enabled events must fire. Retained actual logs show min valid frontTTC38.68s, no <=5s crossing, exact lead_brake6.0, and no conditional TOR or dependent end. Protected EventScheduler17-43 explicitly requires the threshold; therefore this assertion is QA_TEST_ERROR, not an established project regression. Six independent cleanup records pass; natural assertion exit1 and actual owned process/endpoint absence3.875s are preserved, ownerMeta unchanged. No repair counter increment.

Root approves the narrow successor QA expectation: check actual eligibility/fired/logged actions and exact trigger timing, preserve untriggered TOR/HMI as NOT_EXECUTED, save before assertion. Previous completed cases0-2 are reused; resume only3-11 with original saved inputs/bounds. No forced hazard, changed threshold, new scenario variant or new acceptance exception. No reusable exact1103 nativeHMI execution evidence was found; if remaining cases do not exercise required TOR/HMI, overall PASS remains unavailable. Current desktop color capture may use one documented public viewport capture inside the same run, no settings or source changes. The Windows Computer Use capture attempt failed with 'Computer Use app approval timed out'; no pixels/inputs or application conclusion, exact host failure preserved separately.

## 73. Orchestrator: additional4 stops at remaining runtime acceptance coverage

Independent QA reports overall FAIL because required native TOR release and selected HMI execution remain NOT_EXECUTED. This is an unmet acceptance-coverage gate, not an established project-owned defect or regression. The supported desktop routing correction itself passes: the authored DriverCamera ISO default100 survives prepare, play, reset and shutdown; composed100/local camera/edit target/source disk remain preserved. Current ordinary desktop LDR pixels show the cockpit/highway/traffic in color. Exactly the three approved launcher/test/documentation files changed; no further production correction was made.

All twelve original saved-case observations are now collected and independently reviewed within their scoped predicates. Original cases0-2 were reused from the first additional4 run; successor run20261004T194533037591Z-66c6ab82629448dbbe70d31356136079 executes only3-11. All nine conditional-warning observations reach the original120s bound without their saved TTC predicate becoming eligible, so actual warning/backend/TOR-release/after-TOR completion coverage remains explicitly unavailable. Existing source-backed event timing, condition selection, ordinary logging, reset and normal traffic writer checks pass. No fabricated warning, heard-audio, forced hazard, changed threshold or cross-version trajectory-equivalence claim.

Successor cleanup passes all six independent records: logger/service/callback/source/stage checks, natural exit0, and exact owned process/endpoint absence3.890s after quit. Owner Meta is preserved. No native Error/traceback or protected source-camera regression is reported. Root final_preservation.json independently verifies2556 prior evidence files without mismatch, all nine current candidate hashes, protected sourceUSD/interface/Task2 helper, HEAD and Task2 ref. Source USD SHA256 remains22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266. Frozen Pre-QA168 and independent16 affected tests/project/application validators pass; valid prior unchanged XR stereo/head/scale/driver-follow/reconnect/settings/callback evidence is reused with provenance.

State QA_RUNNING -> QA_FAILED -> HUMAN_REVIEW_REQUIRED. Task3 is not ready for manual acceptance. Original automatic3/3 TRIPPED and additional1/2/3 FAIL remain immutable; the current owner-authorized additional4 stops here with overall acceptance FAIL and scoped desktop-repair PASS. Readiness timeout, incorrect digest method, and enabled-versus-triggered QA assertion faults consume zero additional repair cycles and remain preserved. No further cycle/task or native run, production change, commit/push/merge/tag is started.

Smallest next researcher-controlled decision: approve a narrowly scoped native TOR/HMI validation fixture or diagnostic path through the existing lifecycle, preserving protected study scenarios/thresholds/scientific behavior, or supply applicable existing native1103 execution evidence. No new implementation defect has been established, so this is not a demand to change camera values or authorize another production repair. Further work requires explicit direction; manual keyboard input still requires approval. Current full evidence and branch remain available for resumption.

Root read and accepts the signed independent final_extra4_handoff/qa_verdict.json and qa_report.md (report SHA2561dc7acbe11881dc7efb617f0ccdc8355b58733b015a2ba67abdf13945d4f0e2f). Final classification UNKNOWN/unmet required runtime coverage, recommendation HUMAN_REVIEW_REQUIRED. Current scoped desktop repair PASS, twelve collected observations, and retained XR positives do not override AC10/AC12. Source history is preserved, no commit/push/merge/tag or further cycle. Work stops for the specifically scoped owner-controlled validation decision described above.

## 74. Orchestrator: explicit additional5, early native TOR/HMI validation only

The researcher authorizes exactly one further cycle on2026-10-04, limited to native TOR/HMI validation without changing protected scenarios/thresholds or repeating the completed12 saved cases/driver-follow evidence. During the same turn the researcher explicitly instructs QA to make TOR early so it can be observed. Exact instructions are recorded in owner_override_5_20261004/orchestrator/owner_authorization.md. Root preserves3249 prior evidence files, before-manifest, nine source copies/hashes and Gitrefs/status. Branch codex/xr-task-03-meta-xr-simulator remains at663bc46017d6ddff83acb283a8615e2e9c90b546, Task2ref unchanged.

Original automatic3/3 TRIPPED and all additional1-4 outcomes remain unchanged; additional5 is ACTIVE, state HUMAN_REVIEW_REQUIRED -> RESEARCHING. Research/QA must propose a separate, explicitly identified diagnostic early-TOR fixture through existing public lifecycle and HMI, not rewrite any protected scenario or scientific threshold. Prior source/desktop/stereo/head/driver-follow/reconnect evidence remains reusable; no broad regression replay. Required actual native TOR automation release and selected HMI execution plus cleanup/source preservation are the sole remaining acceptance focus. No production change is presumed necessary. Root reviews the bounded fixture and freezes appropriate readiness/admission before native QA. Manual keys require owner approval; no further cycle or task is authorized.

## 75. Orchestrator: additional5 early-TOR diagnostic design approved

Research design `docs/qa/evidence/TASK-0028/owner_override_5_20261004/research/early-tor-native-hmi-design-r1.md` SHA-256 `6d19e285434171144751fac155efde754834cc91313f75949de573f26c2324d6` is approved. A separately named evidence-only copy of ego_automation_test adds exactly a time TOR at3s and natural end8s afterward, leaving protected scenarios and four saved Conditions unchanged. This responds directly to the owner's explicit early-TOR request. It is native backend/lifecycle diagnostic coverage, not a claim of saved-study TTC eligibility. No production implementation is necessary or authorized by this coverage gap. Existing implementation stage is reused unchanged.

Public native main-app swapchain capture, already-installed renderer.capture2.0.1, is approved only to observe the unchanged4s warning. Actual image text and disappearance must be inspected; backend success alone does not prove pixels or human-heard audio. No source rewriting, private API, manual keys or settings modification. QA prepares exact bounded fixture/probe copies, then waits for Root frozen admission before native execution.

Root read-only readiness reuse completed exit0: original168 actual PRE_QA_READY receipt and canonical trusted anchor match, current manifest168 obligations match, nine candidate files match, all3249 prior evidence files and1273 protected files match, branch/HEAD/Task2 ref unchanged. Receipt: `owner_override_5_20261004/orchestrator/readiness_reuse.json`. This is PASS_REUSED, not a fresh168-test execution. No completed12-case or XR/head/driver-follow tests are repeated. Diagnostic helper/fixture admission remains required. Cycle remains exactly additional5; all previous counts/outcomes preserved.

## 76. Orchestrator: additional5 frozen focused QA dispatch

Reviewed the exact11 diagnostic/helper files and outer-wrapper diff. Root caught and QA corrected a pre-launch probe state-name error (MANUAL -> MANUAL_DRIVING) using protected trial_state.py; no native attempt or repair cycle charged. Public capture2.0.1 enabled identity/path matches the retained actual desktop graph. No source implementation changed.

Root deterministic diagnostic admission exited0 READY_FOR_FOCUSED_QA, with production PRE_QA_READY explicitly PASS_REUSED. Exact diagnostic authority rawSHA `e2b2ce47f7fa7ca2176c4e409d672baeb77320485c4fe18695e5da7e95512d66`; repository copy `owner_override_5_20261004/orchestrator/diagnostic_authority.json`; independent read-only copy `C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3/xr-task-03-early-tor-override5-diagnostic-authority.json`. Root independently supplies this digest. Admission checked actual fixture delta, unchanged four Conditions, nine current candidate pins and compiled exact reviewed helpers. Trusted168 obligations/anchor/prior actualPASS receipt remain unchanged.

State RESEARCHING -> READY_FOR_QA -> QA_RUNNING. Dispatch only four short diagnostic TOR trials, genuine UI/backend evidence, source/reset/logger/callback cleanup and natural30s owned shutdown. Per-trial20sim/120wall ceiling, native300wall/wrapper330wall; no previous12-case/head/stereo/driver-follow replay. No keyboard input, production modifications or next cycle. QA-owned method faults are preserved and corrected within additional5, zero additional cycles. Independent final QA reconciles new coverage with exact reused prior acceptance; incomplete required coverage remains FAIL.

## 77. Orchestrator: owner narrows additional5 to actual TOR mechanism

Owner steering verbatim: "no need to check for specifics as long as we know that actual tor mechanism works". Stop additional modality-specific trials and successor-launch preparation. No further native launch is authorized by this narrowed scope. Evaluate the already-observed first trial's real AUTO -> TOR -> manual release, actual warning execution and genuine visible warning pixels. Retain scheduled-vs-observed timing distinctions. Do not reinterpret this steering as permission to bypass protected source or shutdown requirements.

The used early_tor_1 run preserves a QA_TEST_ERROR at the log-ownership assertion: the probe supplied diagnostic participant QA_TASK0028_EARLY_TOR while the reused binder reserved QA_TASK0028_MIGRATION. The visible TOR and state changes occurred before that assertion. QA must verify actual unique diagnostic log provenance read-only rather than rerun the case solely for the collector's wrong containment assumption. No production edit, new repair cycle or deletion of the failed collector record.

Root reviewed all three visual-only native main-window PNGs: BEFORE and AFTER have no Participant Warning window; DURING visibly contains TAKE OVER NOW. Receipt `owner_override_5_20261004/orchestrator/visual_only_pixel_review.json`. Independent QA owns final detached evidence/source/process review and full Task3 verdict with valid previous results reused. No new audio-specific trial or new task follows.

## 78. Orchestrator: additional5 PASS and scoped release checkpoint

Root accepts independent signed PASS in `owner_override_5_20261004/qa/final_extra5_handoff/qa_verdict.json` and `qa_report.md` for the owner's current scope. Actual early TOR releases automation to manual and executes the sealed visual warning once; genuine native UI pixels show TAKE OVER NOW and its disappearance. Prior valid automated/stereo/head/scale/driver-follow/reconnect/desktop/reset/shutdown evidence is reused explicitly, not replayed. No fresh audio-specific, tactile, heard-audio, real-headset, achieved90fps or cross-version trajectory-equivalence claim.

The current diagnostic ended naturally1 due solely to the retained QA log-path assertion. Detached real log/context/seal review resolves that collector fault; exact launch-owned process/endpoint absence is5.891s. This does not rewrite the raw combined failure/timeout flags or invent a current natural0. Existing unchanged-production additional4 natural0/3.890s shutdown proof is reused. Full prepared-to-finished source diff consists only of12 normal PhysX ego/wheel output replacements; all other source text, camera ISO/default100, source disk, edit/root identities and callbacks are preserved. All3249 earlier evidence files,1273 protected files, nine candidate files and prior branch refs match Root final preservation.

State QA_RUNNING -> QA_PASSED, ready for researcher manual acceptance. Original automatic3/3 TRIPPED and additional1/2/3/4 FAIL stay immutable; additional5 is PASS under the owner's explicit narrowed TOR mechanism scope. No new repair cycle or task. No merge/tag before manual acceptance.

Release checkpoint is authorized by the prior instruction to commit on success. Stage only Task3's11 source/config/test/doc files, task manifest/evidence, and the unchanged required Task2 pure driver_view helper plus USD fingerprint utility/test. These shared files are included as unchanged dependencies, not Task2 CloudXR acceptance or new implementation. Task2 branch/source/evidence/history and unrelated dirty files remain untouched.

Required packaging-only metadata: append narrowly scoped -text entries to .gitattributes for Task3-owned artifacts/evidence. Existing global eol=lf rules would otherwise normalize the frozen CRLF provenance JSON/launcher/test/evidence bytes and break recorded hashes. No production bytes, settings, scientific rules or native behavior change. .gitattributes is outside the1273 protected authority and the readiness obligations; this is byte-preserving release packaging, not a new repair. Verify staged blob SHA-256 equals the actual validated workspace bytes before commit. No test replay is required for this metadata-only preservation.

## 79. Orchestrator: exact-byte packaging verified; stop for manual acceptance

Independent packaging verification found all2925 validated staged source/evidence files byte-identical to the workspace. Its only initial mismatch was newly added, unfrozen .gitattributes metadata line endings. Root aligned that metadata to its already-staged LF bytes without altering attribute rules or any validated artifact. Independent `staged_packaging_correction_PASS.json` confirms PASS and preserves the initial packaging FAIL receipt. This is packaging verification, not a native repair cycle or changed QA gate.

Task3 current approved scope is QA_PASSED and ready for manual acceptance. Commit only the reviewed task/dependency/evidence snapshot; preserve unrelated .gitignore, Task2 and other-task untracked work. The existing release workflow does not require a branch push here, and the owner's explicit successful-task instruction is to commit and wait. No push, merge or tag is performed in this checkpoint. No further repair cycle, native test or task is started. Original repair history and all prior evidence remain unchanged.

## 80. Orchestrator: researcher manual acceptance and accepted XR integration

On 2026-10-06 the researcher explicitly states: "i manually accept task 3 . so move that first and sav everything before working on current task". This authorizes recording manual acceptance and integrating the existing QA-approved Task3 commit into xr-integration before XR Integration Task4. State QA_PASSED -> READY_FOR_USER -> USER_ACCEPTED. All historical QA reports, failed repair cycles, scoped additional5 PASS, runtime limitations and frozen readiness records remain unchanged. No new runtime result, broader acceptance claim, tag or scientific change is inferred.

The before-acceptance manifest and SHA-256 inventory of3372 evidence/manifest files plus prior Git refs/status are preserved under docs/qa/evidence/TASK-0029/orchestrator/. The manifest moves to completed per the workflow; its only prior-content change is the status field, followed by this append-only acceptance record. New Task3 acceptance evidence is additive. Existing production bytes and unrelated local work remain untouched.
