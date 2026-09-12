# TASK-0013 - U1 Device and Time Integration Foundation

**Status:** USER_ACCEPTED  
**Created:** 2026-09-11  
**Owner:** Orchestrator  
**Baseline version:** post-F1-F4 checkpoint `48a440d`  
**Parent architecture:** TASK-0002 approved R2

## 1. Researcher request

Start U1 under TASK-0002 from the current post-F1-F4 baseline. Create one bounded U1 implementation task
for the Device and Time Integration Foundation. Follow the existing repository harness and governance; do
not add new routing/session-continuity machinery. Implement only vendor-neutral device contracts,
LabProfile bindings, time mapping/synchronization foundation, a single-owner DeviceHub, a deterministic
simulated adapter, and device/time provenance logging. No U2, vendor SDKs, real hardware integration, or
push. If independent QA passes, stop and report results for researcher acceptance.

## 2. Purpose / user value

Add the smallest deterministic, vendor-neutral runtime foundation needed to bind and test future research
devices while preserving the accepted F1-F4 runtime, scientific boundaries, and participant-data safety.

## 3. Classification and scope

**task_class:** `CLASS_C`  
**classification_rationale:** New architecture boundary spanning device lifecycle, time mapping, and
scientific provenance; no exact ACTIVE CLASS A pattern exists.  
**allow_list_pattern_id:** `N/A`  
**allow_list_pattern_version:** `N/A`  
**affected_domains:** platform contracts, LabProfile resolution, runtime lifecycle/composition, time mapping,
device simulation, experiment provenance, tests and QA evidence  
**protected_domains:** Scenario/Condition semantics, HMI/WarningPlan decisions, perception, world/traffic/ego
behavior, stable USD paths/scene, participant-data non-overwrite, legacy exports, F1-F4 authority/mode semantics  
**expected_file_scope:** Add `device_contracts.py`, `time_mapping.py`, `device_hub.py`,
`simulated_device_adapter.py` and their four matching test modules; edits limited to `platform_contracts.py`,
`study_service.py`, `platform_runtime.py`, `scenario_manager.py`, `experiment_logger.py`, and the five matching
existing test modules named in approved design U1-R1; plus this manifest and Orchestrator/QA evidence only  
**known_pattern_reused:** `None`

### In scope

- Versioned vendor-neutral device descriptors, bindings, lifecycle/health, samples, and time-domain contracts.
- Deterministic LabProfile binding resolution using explicit identities and fail-closed ambiguity/missing rules.
- Pure deterministic source-to-host/simulation time mapping with explicit mapping revision and uncertainty.
- One lifecycle owner (`DeviceHub`) with bounded deterministic ingestion, reset epochs, and idempotent shutdown.
- One deterministic simulated input adapter with controlled samples and fault/loss behavior for QA.
- Device/time provenance records through the existing truthful, non-overwriting logging path.
- Deterministic offline tests and applicable real-Kit runtime/lifecycle QA through the existing harness.

### Out of scope

- U2, study-builder/preflight UX, deployment workflow, or replay UI.
- New routing, remote control, session-continuity, command receipt, or network API machinery.
- Vendor SDKs, USB/serial/network/ROS/LSL clients, sidecars, real hardware, or hardware support claims.
- Physical device control of ego, new takeover policy, HMI/tactile output adapters, AI/provider work.
- Changes to Scenario/Condition semantics, experimental factors, thresholds, participant wording, or safety behavior.
- Scene/USD/physics/traffic/perception/HMI changes, alternate backends, release/tag/push.

## 4. Protected baseline behavior

- The accepted F1-F4 behavior at `48a440d` remains the compatibility baseline.
- Ego remains the PhysX vehicle at `/World/WizardVehicle1/Vehicle`; its automation/manual/TOR behavior and
  `EgoControlAuthority` exclusivity remain unchanged.
- Traffic remains deterministic and kinematic; perception remains read-only; stable USD paths remain unchanged.
- Scenario and Condition remain independent; `WarningDecisionManager` creates and HMI executes `WarningPlan`.
- Existing CSV fields/order and current log semantics remain compatible; participant data is never overwritten.
- Runtime modes and resolved-plan freezing retain accepted F4 semantics.
- Startup/reset/abort/shutdown/re-enable remain deterministic, leak-free, rerun-safe, and single-owner.
- No optional-device absence or fault silently changes a scientific condition or transfers ego authority.

## 5. Researcher-controlled decisions

- No calibration threshold, loss tolerance, device rate/latency requirement, or hardware binding is invented.
- This foundation may define explicit policy fields and deterministic simulation fixtures only; actual study
  values and future hardware/vendor selections remain researcher-controlled and separately authorized.

## 6. Acceptance criteria

- [ ] AC-1 Vendor-neutral, pure-Python, versioned contracts represent descriptor/identity, explicit binding,
  health/lifecycle, timestamped sample, clock domain/mapping, calibration reference, and loss policy without
  importing Omniverse or a vendor/transport SDK.
- [ ] AC-2 LabProfile bindings resolve deterministically and fail closed on missing required capabilities,
  ambiguity, identity mismatch, invalid calibration reference, incompatible direction/unit/channel, or an
  unapproved degradation/loss policy; no first-enumerated or silent fallback occurs.
- [ ] AC-3 A single-owner DeviceHub exclusively owns adapter lifecycle and bounded ingestion, rejects duplicate
  binding ownership, preserves deterministic ordering, marks connection/reset epochs, clears transient state on
  reset, and shuts down idempotently without stale samples/callbacks.
- [ ] AC-4 A deterministic simulated input adapter supports seeded/scripted samples plus explicit disconnect,
  stale/out-of-order/overflow fault cases without wall-clock nondeterminism or hardware dependencies.
- [ ] AC-5 The time foundation preserves source timestamp, host monotonic receive time, simulation step/time and
  phase, mapping revision, offset/drift representation, uncertainty, validity/health, and deterministic conversion;
  it never fabricates synchronized time when mapping is unavailable or invalid.
- [ ] AC-6 Device/time provenance logging records resolved redacted binding identity, adapter/version, device and
  connection/reset epochs, health/loss/fault/overflow events, raw timestamps, mapped time and mapping uncertainty,
  while preserving existing non-overwrite/finalization and legacy CSV compatibility.
- [ ] AC-7 Runtime integration is additive through the accepted PlatformRuntime/ScenarioManager compatibility
  seam, creates one DeviceHub owner, and preserves F1-F4 lifecycle, authority, world, traffic, HMI, and logging parity.
- [ ] AC-8 Repeated start/reset/abort/shutdown/re-enable and required/optional simulated-device loss cases are
  deterministic, bounded, observable, and do not leak owners, adapters, samples, or subscriptions.
- [ ] AC-9 All release-blocking offline commands, task-specific tests, real-Kit smoke, applicable runtime regression,
  device/time feature cases, and adversarial cases execute and pass under the existing TASK-0001-derived harness.
- [ ] AC-10 The actual diff contains no U2, vendor SDK/transport client, real-hardware integration, new routing or
  session-continuity machinery, scene/USD change, participant-data access, release/tag, or push.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`  
**pre_qa_obligations_frozen:** YES  
**pre_qa_freeze_authority:** Orchestrator under explicit bounded U1 foundation authorization  
**pre_qa_task_revision:** `U1-R1`  
**pre_qa_source_commit:** `48a440de2275ed5241ba589d15694308a4256107`  
**pre_qa_researcher_approval_reference:** `U1-FOUNDATION-AUTHORIZATION-2026-09-11`  
**pre_qa_obligation_digest:** `785a3ecfe9059d139e74ae232ffd57d997ceb80e99be0e7aece1a661763f8c85`

Approved read-only anchor path: `docs/qa/pre_qa_anchors/TASK-0013-v1.json`  
Expected canonical anchor SHA-256: `a32149aa5371015284cc79d3f87dc663eb00e797bfdac2cae7eef2325218ca09`,
held and supplied independently by the Orchestrator.

```json
{"schema":"llm_pda_pre_qa_v1","task_id":"TASK-0013","obligations":[{"requirement_id":"PREQA-001","description":"Pure vendor-neutral device contracts exist","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/device_contracts.py","required":true},{"requirement_id":"PREQA-002","description":"Pure integer time mapping foundation exists","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/time_mapping.py","required":true},{"requirement_id":"PREQA-003","description":"Single-owner DeviceHub exists","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/device_hub.py","required":true},{"requirement_id":"PREQA-004","description":"Deterministic simulated input adapter exists","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/simulated_device_adapter.py","required":true},{"requirement_id":"PREQA-005","description":"Device contract validation and pure import tests pass","verification_type":"test_passes","target":"tests.test_device_contracts","required":true},{"requirement_id":"PREQA-006","description":"Integer time mapping validity and uncertainty tests pass","verification_type":"test_passes","target":"tests.test_time_mapping","required":true},{"requirement_id":"PREQA-007","description":"DeviceHub ownership lifecycle ordering reset and loss tests pass","verification_type":"test_passes","target":"tests.test_device_hub","required":true},{"requirement_id":"PREQA-008","description":"Simulated adapter reproducibility and fault tests pass","verification_type":"test_passes","target":"tests.test_simulated_device_adapter","required":true},{"requirement_id":"PREQA-009","description":"LabProfile v1 parity v2 binding and plan v3 tests pass","verification_type":"test_passes","target":"tests.test_platform_contracts","required":true},{"requirement_id":"PREQA-010","description":"StudyService resolution and migration tests pass","verification_type":"test_passes","target":"tests.test_study_service","required":true},{"requirement_id":"PREQA-011","description":"PlatformRuntime additive lifecycle tests pass","verification_type":"test_passes","target":"tests.test_platform_runtime","required":true},{"requirement_id":"PREQA-012","description":"ScenarioManager one-hub ordering loss and baseline authority tests pass","verification_type":"test_passes","target":"tests.test_scenario_manager_authority","required":true},{"requirement_id":"PREQA-013","description":"Device time provenance redaction legacy CSV and non-overwrite tests pass","verification_type":"test_passes","target":"tests.test_experiment_logger","required":true},{"requirement_id":"PREQA-014","description":"F4 runtime mode regressions pass","verification_type":"test_passes","target":"tests.test_runtime_modes","required":true},{"requirement_id":"PREQA-015","description":"F4 ego authority remains isolated from device adapters","verification_type":"test_passes","target":"tests.test_ego_control_authority","required":true},{"requirement_id":"PREQA-016","description":"F3 world ownership regressions pass","verification_type":"test_passes","target":"tests.test_world_control","required":true},{"requirement_id":"PREQA-017","description":"F3 traffic provider regressions pass","verification_type":"test_passes","target":"tests.test_traffic_provider","required":true},{"requirement_id":"PREQA-018","description":"F3 manager seam regressions pass","verification_type":"test_passes","target":"tests.test_scenario_manager_seams","required":true},{"requirement_id":"PREQA-019","description":"Approved TASK-0002 R2 parent authority remains unchanged","verification_type":"path_unchanged","target":"docs/tasks/active/TASK-0002-target-modular-platform-architecture.md","reference":"48a440de2275ed5241ba589d15694308a4256107","required":true},{"requirement_id":"PREQA-020","description":"Saved highway scene remains unchanged","verification_type":"path_unchanged","target":"scenes/highway_v4_physics.usda","reference":"48a440de2275ed5241ba589d15694308a4256107","required":true},{"requirement_id":"PREQA-021","description":"Stable USD paths remain unchanged","verification_type":"path_unchanged","target":"docs/USD_PATHS.md","reference":"48a440de2275ed5241ba589d15694308a4256107","required":true},{"requirement_id":"PREQA-022","description":"HMI implementation remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/hmi.py","reference":"48a440de2275ed5241ba589d15694308a4256107","required":true},{"requirement_id":"PREQA-023","description":"Warning decision implementation remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/warning_decision.py","reference":"48a440de2275ed5241ba589d15694308a4256107","required":true},{"requirement_id":"PREQA-024","description":"Condition implementations remain unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/condition_model.py","reference":"48a440de2275ed5241ba589d15694308a4256107","required":true},{"requirement_id":"PREQA-025","description":"Scenario implementation remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/scenario_model.py","reference":"48a440de2275ed5241ba589d15694308a4256107","required":true},{"requirement_id":"PREQA-026","description":"Perception implementation remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/perception.py","reference":"48a440de2275ed5241ba589d15694308a4256107","required":true},{"requirement_id":"PREQA-027","description":"Traffic implementation remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/traffic_provider.py","reference":"48a440de2275ed5241ba589d15694308a4256107","required":true},{"requirement_id":"PREQA-028","description":"No CLASS A pattern is activated","verification_type":"value_equals","target":"docs/qa/class_a_patterns.json#patterns","expected":[],"required":true}]}
```

## 7. Research / Solution Design

**Research Agent status:** COMPLETE

### Recommended design

Baseline `48a440de2275ed5241ba589d15694308a4256107` supports an additive U1 seam. Preserve
`PlatformRuntime -> ScenarioManager` ownership and the manager's sole Kit update subscription. Add exactly
one `DeviceHub` per manager. The hub exclusively owns adapter configure/connect/poll/reset/close, bounded
queues, epochs, and time mapping. It creates no callback/thread and cannot mutate USD, ego, traffic, HMI,
Scenario, or Condition.

Add pure immutable canonical v1 contracts for capability requirement, device descriptor/identity,
calibration reference, explicit binding, clock domain/mapping, mapped timestamp, sample, health, step context,
and provenance, with closed direction/lifecycle/health/loss/overflow enums. The adapter protocol is limited
to descriptor/configure/connect/poll/reset/close and imports no Kit, vendor, transport, socket, or hardware
package.

Preserve `llm_pda_lab_profile_v1` and `llm_pda_resolved_trial_plan_v2` bytes, parsing, digests, and F1-F4
behavior. Add explicit LabProfile v2 and ResolvedTrialPlan v3 only for device-enabled trials. V3 freezes
requirements, redacted descriptors, exact bindings, adapter versions, calibration references, policies,
mappings, capacities, seed, and digests. A pure v1-to-v2 migration requires every absent fact from its caller,
returns a report, never guesses, and never reinterprets a v1 binding ID as a complete device binding.

Resolution is stable-ID sorted and requires exactly one compatible candidate across version, direction,
channels/units, explicit rate/latency, adapter/identity, calibration, clock domain, and supported loss policy.
Zero or multiple matches fail closed. Optional absence requires explicit optional plus `CONTINUE_DEGRADED`.
U1 supports required `ABORT` through the existing abort path and optional `CONTINUE_DEGRADED`; representable
`PAUSE` and `SAFE_OUTPUT_THEN_ABORT` fail preflight because those behaviors are not approved.

### Time semantics

Use integer timestamps and a reduced rational affine mapping:
`target = target_anchor + round_half_even((source - source_anchor) * numerator / denominator)`.
Mappings carry source/target domains, connection/reset epochs, increasing revision, valid interval, maximum
extrapolation, health/reason, base uncertainty, and drift uncertainty in ppb. Mapping and conservative
uncertainty composition use integer arithmetic only. Invalid/missing/stale mappings or epoch/revision/interval
failures preserve raw source and host-receive timestamps but yield null mapped time with an exact reason.
No estimator, wall-UTC alignment, cross-machine synchronization, or bitwise-PhysX claim is added.

`StepContext` records integer step, simulation ns, injected host-monotonic ns, frozen runtime mode, reset
epoch, and phase `POST_SCENARIO_UPDATE_PRE_LOG`. Existing Kit `dt` remains a loop delta, not synchronization
evidence. Tests and simulation inject scripted clocks.

### Lifecycle, simulation, and logging

Data flows from requirements and LabProfile v2 through StudyService resolution and frozen plan v3, then
PlatformRuntime arm, ScenarioManager prepare, the sole DeviceHub, the existing update callback, deterministic
validation/ordering/mapping, and ExperimentLogger events.

Connect occurs in binding-ID order with reverse cleanup on failure. Duplicate binding, adapter instance,
identity, or capability ownership fails before side effects. Reset finalizes an active old log first, advances
reset epoch once, and clears queues, ordering, mappings, cursors, and transient faults. Successful reconnect
alone advances connection epoch; old-epoch samples/mappings are invalid. Update polls in stable order after
scenario work and before logger update, enforces frozen capacity, and orders accepted samples by reset epoch,
connection epoch, source timestamp, channel ID, adapter sequence, then ingress sequence. Reject and record
duplicates, out-of-order/stale, invalid-channel/unit, and wrong-epoch samples. U1 supports `DROP_NEWEST` only.
Required loss flushes provenance and aborts once; approved optional loss continues degraded. Shutdown flushes,
reverse-closes once, clears references, and is idempotent.

The only adapter is deterministic `simulated.input.v1`. Immutable script/seed controls samples, release step,
timestamps/mappings, disconnect/reconnect identity, duplicate/out-of-order/stale/invalid/overflow/exception
faults. It uses only instance-local `random.Random(seed)`: no wall clock, sleeps, threads, I/O, enumeration,
transport, or hardware.

Extend ExperimentLogger with optional redacted binding provenance and an allowlisted device/time event method.
Persist actual lifecycle/health/sample/mapping/loss/fault/overflow outcomes, epochs, raw and mapped timestamps,
mapping revision/uncertainty/validity, and simulation step/time/phase. Reject secrets, endpoints, and raw
serials. Preserve CSV fields/order, unique-run naming, atomic JSON, non-overwrite, and finalization semantics.

### Exact expected file scope

Add `device_contracts.py`, `time_mapping.py`, `device_hub.py`, and `simulated_device_adapter.py`. Permit edits
only to `platform_contracts.py`, `study_service.py`, `platform_runtime.py`, `scenario_manager.py`, and
`experiment_logger.py`. Add `test_device_contracts.py`, `test_time_mapping.py`, `test_device_hub.py`, and
`test_simulated_device_adapter.py`; permit test edits only to `test_platform_contracts.py`,
`test_study_service.py`, `test_platform_runtime.py`, `test_scenario_manager_authority.py`, and
`test_experiment_logger.py`. Apart from this manifest and Orchestrator-owned Pre-QA evidence, any other file
requirement is a `DESIGN_BLOCKER`.

### Required tests and risks

Automated tests cover canonical/pure contracts, golden v1/v2 parity and migration, every resolution mismatch,
integer mapping boundaries/composition/uncertainty/invalidity, ownership and sorted lifecycle, partial-connect
rollback, bounded ordering/overflow, reset/reconnect epochs, exceptions/idempotent shutdown, reproducible
simulated faults, unchanged one-subscription runtime order, no world/ego/HMI calls, one-shot loss, provenance
redaction, unchanged CSV/non-overwrite/finalization, all F1-F4 regressions, and four blocking commands.

After `PRE_QA_READY`, real-Kit QA covers leak-free re-enable; legacy Participant parity; deterministic
Validation simulation/reset; required/optional loss; reconnect identity; duplicate/out-of-order/stale/unmapped/
revision/overflow/exception cases; reset while logging; abort/finalize/repeated shutdown; and bounded maximum
burst with stable drop counts. Required `NOT_EXECUTED` runtime cases block PASS. Adversarial tests include
malformed IDs/numbers, secret-like keys, forged digests, old-epoch/late samples, mapping rollback, partial
connect failure, and loss concurrent with reset/abort/finalize.

Material risks are silent v1 changes, lifecycle races, misleading float timing, hidden degradation, and JSON
growth. Controls are explicit schema revisions/golden fixtures, the existing sole callback, integer mappings
with null invalid results, frozen logged degradation, and simulated QA rates. High-rate raw recording is later.

Sources: NVIDIA update-event and Kit `IEventStream` documentation for update-loop, holder, and ordering
semantics; Python `time` documentation for monotonic integer nanoseconds and undefined origin. Installed Kit
110.2 remains runtime QA evidence. No vendor API assumption exists.

Explicitly prohibited: U2; vendor/plugin/SDK/transport/sidecar/real hardware; routing, remote control/API,
deployment, or session continuity; device-to-ego/HMI/AI integration; scientific/participant wording changes;
USD/scene/physics/traffic/perception changes; participant-data migration/overwrite; release/tag/merge/push.

### Research handoff

`RECOMMEND_DESIGN_REVIEW`

## 8. Orchestrator design decision

**Decision:** APPROVED  
**Approved design revision:** U1-R1  
**Acceptance criteria frozen:** YES

The design is the smallest compatible implementation of the researcher's authorized U1 subset. It preserves
the existing sole update subscription, introduces no routing/session-continuity mechanism, makes no physical
device or synchronization-performance claim, and fails closed where a researcher-owned policy is absent.
Implementation is limited to the exact file scope and frozen obligations above. The anchor is read-only to
Implementation; any required anchor or obligation change is a `DESIGN_BLOCKER` requiring renewed authority.

## 9. Implementation record

**Implementation Agent status:** COMPLETE

### Files changed

- Added `extension/llm_pda.simulator/llm_pda_simulator/device_contracts.py`.
- Added `extension/llm_pda.simulator/llm_pda_simulator/time_mapping.py`.
- Added `extension/llm_pda.simulator/llm_pda_simulator/device_hub.py`.
- Added `extension/llm_pda.simulator/llm_pda_simulator/simulated_device_adapter.py`.
- Updated `extension/llm_pda.simulator/llm_pda_simulator/platform_contracts.py`.
- Updated `extension/llm_pda.simulator/llm_pda_simulator/study_service.py`.
- Updated `extension/llm_pda.simulator/llm_pda_simulator/platform_runtime.py`.
- Updated `extension/llm_pda.simulator/llm_pda_simulator/scenario_manager.py`.
- Updated `extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py`.
- Added `tests/test_device_contracts.py`.
- Added `tests/test_time_mapping.py`.
- Added `tests/test_device_hub.py`.
- Added `tests/test_simulated_device_adapter.py`.
- Updated `tests/test_platform_contracts.py`.
- Updated `tests/test_study_service.py`.
- Updated `tests/test_platform_runtime.py`.
- Updated `tests/test_scenario_manager_authority.py`.
- Updated `tests/test_experiment_logger.py`.
- Updated this implementation/status record only.

### Implementation summary

Implemented pure immutable device, identity, capability, binding, calibration, health/lifecycle, sample,
clock-mapping, step-context, loss/overflow, and provenance contracts. Added deterministic rational integer
time conversion/composition with half-even rounding, conservative uncertainty, explicit invalid results,
epoch/revision/interval enforcement, and no synchronization fabrication.

Added deterministic LabProfile v2 resolution, explicit v1-to-v2 migration, and device-enabled resolved plan
v3 while retaining the existing LabProfile v1 and resolved plan v2 implementations and canonical behavior.
Added the sole adapter owner with sorted configure/connect/poll/reset/reconnect/close lifecycle, duplicate
ownership rejection, rollback, bounded `DROP_NEWEST` ingestion, stable ordering, one-shot required loss,
optional degradation policy, epoch invalidation, and idempotent cleanup. Added the scripted/seeded pure
simulated input adapter and explicit fault cases.

Integrated one hub additively through PlatformRuntime/StudyService/ScenarioManager without another Kit
subscription. Polling occurs after scenario/perception/event work and before legacy logger sampling; devices
have no USD, ego, traffic, HMI, Condition, or WarningPlan authority. Logger metadata/events add allowlisted,
redacted actual device/time provenance without changing legacy CSV fields, unique naming, atomic JSON, or
non-overwrite/finalization behavior.

### Tests added/updated

- Added deterministic pure-contract validation/import/immutability tests.
- Added integer mapping rounding, validity, epoch/revision/interval, composition, and uncertainty tests.
- Added DeviceHub ownership, lifecycle, ordering, overflow, loss, reset, reconnect, and shutdown tests.
- Added simulated adapter reproducibility, disconnect, and exception tests.
- Updated platform-contract tests for v1/v2 canonical parity, v2 resolution, v3 freezing, and migration.
- Updated StudyService/PlatformRuntime tests for additive pre-arm device composition.
- Updated ScenarioManager authority tests for one existing subscription and device-before-log ordering.
- Updated ExperimentLogger tests for redaction, device/time events, legacy CSV parity, and non-overwrite safety.

### Commands executed

- `python -m unittest tests.test_device_contracts tests.test_time_mapping tests.test_device_hub tests.test_simulated_device_adapter tests.test_platform_contracts tests.test_study_service tests.test_platform_runtime tests.test_scenario_manager_authority tests.test_experiment_logger -v` - PASS (51 tests at targeted checkpoint).
- `python -m unittest tests.test_device_contracts tests.test_time_mapping tests.test_device_hub tests.test_simulated_device_adapter tests.test_platform_contracts tests.test_study_service tests.test_platform_runtime tests.test_scenario_manager_authority tests.test_experiment_logger tests.test_runtime_modes tests.test_ego_control_authority tests.test_world_control tests.test_traffic_provider tests.test_scenario_manager_seams -q` - PASS (72 tests).
- `python -m unittest discover -s tests -v` - PASS (185 tests, final candidate).
- `python tools/validate_project.py` - PASS (`v0.8.0`; 29 Python modules; 8 scenarios; 5 conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` - PASS (required interface declarations found).
- `python tools/build_extension.py` - PASS (`dist/llm_pda.simulator-0.8.0.zip`).
- `git diff --check` - PASS.
- Protected-path diff from `48a440de2275ed5241ba589d15694308a4256107` for PREQA-019 through PREQA-027 - PASS (no changed paths).

### Deviations / blockers

No deviations and no design blocker. No U2, vendor/transport/SDK/sidecar/real-hardware, routing/session-
continuity, device control of ego/HMI/AI, scene/USD/physics/traffic/perception, scientific-policy,
participant-data, release/tag/merge, or push work was added. The Orchestrator-owned anchor was not modified.
Real-Kit smoke and runtime/adversarial acceptance remain for independent Omniverse QA after the anchored
Pre-QA gate.

### Researcher-authorized exception repair 1 implementation record

**Status:** COMPLETE; ready for anchored Pre-QA replay  
**Authority:** Section 11 `IMPLEMENTATION_AGENT_EXCEPTION_REPAIR_1`; exception cycle 1 / 1

The QA-cycle-4 failure was reproduced and repaired without changing `ScenarioManager`. `DeviceHub.reset()`
now resets every owned adapter in stable binding-ID order, including adapters not yet connected. Therefore a
reset before first connect synchronizes the deterministic simulated adapter's reset epoch and cursor with the
hub before its first sample. Existing hub validation remains unchanged and continues to reject deliberately
old-epoch samples as `reset_epoch_mismatch`.

Repair files changed:

- `extension/llm_pda.simulator/llm_pda_simulator/device_hub.py`
- `tests/test_device_hub.py`
- `tests/test_simulated_device_adapter.py`
- This implementation exception record/status only

Focused coverage added:

- Reset-before-first-connect accepts the valid sample carrying the hub's current reset epoch.
- A stale sample carrying the preceding reset epoch remains rejected with exact reason
  `reset_epoch_mismatch` in the same deterministic test.
- Direct simulated-adapter reset-before-configure/connect propagates the reset epoch through connection health
  and emitted samples.

Repair validation:

- Exact prior failure regression:
  `python -m unittest tests.test_device_hub.DeviceHubTests.test_reset_before_first_connect_accepts_current_epoch_and_rejects_old_epoch -v`
  - PASS (1 test).
- Affected U1 modules:
  `python -m unittest tests.test_device_hub tests.test_simulated_device_adapter -v`
  - PASS (7 tests).
- Affected runtime/provenance/F3/F4 modules:
  `python -m unittest tests.test_device_hub tests.test_simulated_device_adapter tests.test_scenario_manager_authority tests.test_platform_runtime tests.test_study_service tests.test_experiment_logger tests.test_runtime_modes tests.test_ego_control_authority tests.test_world_control tests.test_traffic_provider tests.test_scenario_manager_seams -v`
  - PASS (53 tests).
- `python -m unittest discover -s tests -v` - PASS (187 tests).
- `python tools/validate_project.py` - PASS (`v0.8.0`; 29 Python modules; 8 scenarios; 5 conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` - PASS.
- `python tools/build_extension.py` - PASS (`dist/llm_pda.simulator-0.8.0.zip`).

No deviation or design blocker. The prior QA FAIL evidence, exhausted 3 / 3 retry history, tripped breaker,
and prior `HUMAN_REVIEW_REQUIRED` status remain preserved. No QA evidence, anchor, frozen obligation/design,
protected runtime domain, or out-of-scope feature was edited.

### Implementation handoff

`READY_FOR_PRE_QA: YES`

## 10. QA record

**QA Agent status:** COMPLETE  
**QA cycle:** 6  
**Overall verdict:** PASS

### Orchestrator Pre-QA readiness gate

- Initial metadata attempt: `PRE_QA_NOT_READY` because the Orchestrator-authored frozen flag was
  backtick-wrapped and the declared digest omitted `freeze_authority`; no implementation or anchor changed,
  QA was not delegated, and no QA repair cycle was consumed.
- Corrected metadata replay: `PRE_QA_READY`; PREQA-001 through PREQA-028 passed.
- Evidence: `docs/qa/evidence/TASK-0013/pre_qa_readiness.json`.
- Approved anchor SHA-256: `a32149aa5371015284cc79d3f87dc663eb00e797bfdac2cae7eef2325218ca09`.
- Obligation digest: `785a3ecfe9059d139e74ae232ffd57d997ceb80e99be0e7aece1a661763f8c85`.

QA must follow strict tiers, require Orchestrator-issued `PRE_QA_READY`, verify the approved anchor and
independently supplied digest, preserve raw evidence on disk, make no production repairs, and issue only
PASS or FAIL.

### QA cycle 1 result

- Independent trust replay: PASS. The approved anchor canonical SHA-256 was
  `a32149aa5371015284cc79d3f87dc663eb00e797bfdac2cae7eef2325218ca09`; the obligation digest was
  `785a3ecfe9059d139e74ae232ffd57d997ceb80e99be0e7aece1a661763f8c85`; the approval tuple and candidate
  obligations matched; PREQA-001 through PREQA-028 passed.
- Tier 1: PASS. Both validators passed, all 185 discovered tests passed, packaging passed with ZIP SHA-256
  `b8a15dccd1c9eeab3b9c183f13e93ca99aec22a994781e0c2b6db30cddcac842`, the diff matched the exact approved
  implementation/test scope plus governance/QA evidence, and protected/prohibited scope checks passed.
- Tier 2: PASS. Real-Kit smoke run
  `20260912T040557575Z-83a3d4eb0c574dd6adfec3928e9a3b13` used `llmpda.sim` 0.1.0 on installed Kit
  `110.2.0+feature.342835.698af100.gl`; exact repository-extension provenance, saved scene/stable prims,
  play/stop/reopen, stage close, observer release, bounded log capture, zero unexpected errors, and natural
  exit 0 all passed.
- Tier 3: FAIL at QA-only check `legacy_participant_f1_f4_runtime_parity`, run
  `20260912T041421946Z-c8c818fa004d440f974182ba7ff2f142`, process 22684. The runtime objectively reported
  canonical mode `PARTICIPANT`, automation active, five legacy traffic actors moving, and no device bindings.
  The newly authored QA probe incorrectly required lowercase `participant`, raising `ProbeFailure` at probe
  line 186. The same early-failure teardown emitted `Destroying busy TaskGroup!`; the user observed the modal
  assertion for process 22684 and preserved
  `docs/qa/evidence/TASK-0013/qa_cycle_1/user_observed/destroying_busy_taskgroup_assertion.png` with SHA-256
  `bcbbc2bc8246dc81b4e1e82a1b991c71693117b07f51845f66a0eb6da3ca4a44`. Kit exited `-2147483645`; no Kit
  process remained.
- Tier 4: `NOT_EXECUTED` under the mandatory stop-at-first-failing-tier rule. Remaining U1 runtime and
  adversarial checks therefore do not have PASS evidence.
- Full evidence: `docs/qa/evidence/TASK-0013/qa_cycle_1.json`; raw Kit log and structured probe/wrapper
  records remain beneath `docs/qa/evidence/TASK-0013/qa_cycle_1/`.

**Failure classification recommendation:** `TEST_ERROR`  
**Recommended route:** QA Agent corrects the QA-only enum assertion and reviews early-failure teardown
handling, then a new strict QA cycle begins at Tier 1. No production or implementation-test repair is
supported by this failure evidence.

### QA cycle 2 result - repair cycle 1

- Frozen Pre-QA replay: PASS with the same independently supplied anchor SHA-256 and obligation digest;
  PREQA-001 through PREQA-028 passed.
- Tier 1: PASS. Exact scope/protected paths and diff checks passed; both validators passed; all 185 tests
  passed; packaging passed with SHA-256
  `b8a15dccd1c9eeab3b9c183f13e93ca99aec22a994781e0c2b6db30cddcac842`.
- Tier 2: PASS. Fresh real-Kit smoke run
  `20260912T042050656Z-de092ea0eb864780959b63e3b5734f17` passed every probe, provenance, lifecycle, log,
  error-scan, and natural-exit gate with zero unexpected errors.
- Tier 3: FAIL at QA-only check `legacy_tor_manual_no_warning_parity`, run
  `20260912T042126859Z-b5874fa3b592402bb7baa100982398b3`. The runtime reached the expected manual and
  no-warning behavior, but `trial_status()` already serialized state as the string `MANUAL`; the QA probe
  incorrectly dereferenced `.value`, raising `AttributeError: 'str' object has no attribute 'value'` at line
  194. The corrected bounded failure cleanup passed: timeline stopped, stage closed, Kit exited naturally
  with code 1, no busy-TaskGroup assertion/modal recurred, and no Kit process remained.
- Tier 4: `NOT_EXECUTED` under the strict stop rule.
- Evidence: `docs/qa/evidence/TASK-0013/qa_cycle_2.json`.

**Failure classification recommendation:** `TEST_ERROR`  
**Recommended route:** QA Agent corrects only the QA-only serialized-state assertion, then begins a new
strict QA cycle at Tier 1. No production or implementation-test change is supported.

### QA cycle 3 result - repair cycle 2

- Frozen Pre-QA replay: PASS with the independently supplied anchor SHA-256
  `a32149aa5371015284cc79d3f87dc663eb00e797bfdac2cae7eef2325218ca09` and obligation digest
  `785a3ecfe9059d139e74ae232ffd57d997ceb80e99be0e7aece1a661763f8c85`; PREQA-001 through PREQA-028 passed.
- Tier 1: PASS. Both validators, all 185 discovered tests, packaging with SHA-256
  `b8a15dccd1c9eeab3b9c183f13e93ca99aec22a994781e0c2b6db30cddcac842`, exact scope, protected-path, and
  diff checks passed.
- Tier 2: PASS. Fresh real-Kit smoke run
  `20260912T042811269Z-a3c57bd11d5b463fa6060d1d8a6e4b3c` passed required runtime, provenance, lifecycle,
  log, error-scan, and natural-exit gates with zero unexpected errors.
- Tier 3: FAIL at QA-only check `legacy_tor_manual_no_warning_parity`, run
  `20260912T042841503Z-02ef7e8bde26464db49f4b18597754fb`. The routed probe expected serialized state
  `MANUAL`, but installed Kit returned the canonical trial-state serialization `MANUAL_DRIVING`.
  The intended behavior was otherwise directly observed: automation was inactive, and HMI recorded
  `presented=false` with an empty modalities list. Failure cleanup stopped the timeline, closed the stage,
  exited naturally with code 1, left no Kit process, and did not reproduce the busy-TaskGroup assertion.
- Tier 4: `NOT_EXECUTED` under the strict stop-at-first-failing-tier rule; required adversarial acceptance
  therefore lacks PASS evidence.
- Evidence: `docs/qa/evidence/TASK-0013/qa_cycle_3.json`.

**Failure classification recommendation:** `TEST_ERROR`  
**Recommended route:** Orchestrator review under the retry circuit-breaker policy. No production or
implementation-test defect is supported by this failure evidence.

### QA cycle 4 result - repair cycle 3

- Frozen Pre-QA replay: PASS with the caller-supplied anchor SHA-256
  `a32149aa5371015284cc79d3f87dc663eb00e797bfdac2cae7eef2325218ca09` and obligation digest
  `785a3ecfe9059d139e74ae232ffd57d997ceb80e99be0e7aece1a661763f8c85`; PREQA-001 through PREQA-028 passed.
- Tier 1: PASS. Both validators, all 185 discovered tests, packaging SHA-256
  `b8a15dccd1c9eeab3b9c183f13e93ca99aec22a994781e0c2b6db30cddcac842`, exact scope, protected-path, and
  diff checks passed.
- Tier 2: PASS. Real-Kit smoke run
  `20260912T043258200Z-1a5f2a7ae7ff49b4908dce53ebf4e682` passed all runtime, provenance, lifecycle,
  error-scan, and natural-exit gates with zero unexpected errors.
- Tier 3: FAIL at `validation_sample_present_run_2`, run
  `20260912T043327221Z-a67460c2a21043919f2ff6463b4ed259`. The corrected legacy Participant/manual/no-warning
  checks passed, but the first deterministic simulated validation run logged zero accepted samples and an
  explicit `sample_rejected` event with reason `reset_epoch_mismatch`. Evidence supports an implementation
  lifecycle defect: `ScenarioManager.run()` resets the hub before its first connection; `DeviceHub.reset()`
  advances the hub epoch but calls adapter reset only for already-connected adapters, so the newly connected
  simulated adapter emitted reset epoch 0 while the hub required epoch 1. Cleanup stopped the timeline,
  closed the stage, exited naturally with code 1, left no Kit process, and did not reproduce the busy-TaskGroup
  assertion.
- Tier 4: `NOT_EXECUTED` under the strict stop-at-first-failing-tier rule; required adversarial acceptance
  remains unpassed.
- Evidence: `docs/qa/evidence/TASK-0013/qa_cycle_4.json`.

**Failure classification recommendation:** `IMPLEMENTATION_ERROR`  
**Recommended route:** `HUMAN_REVIEW_REQUIRED`; the third and final automatic repair cycle failed, so the
retry circuit breaker is `TRIPPED` and no further automatic specialist dispatch is permitted.

### QA cycle 5 result - researcher-authorized exception cycle 1 / 1

- Independent post-repair Pre-QA replay: PASS with caller-supplied anchor SHA-256
  `a32149aa5371015284cc79d3f87dc663eb00e797bfdac2cae7eef2325218ca09` and obligation digest
  `785a3ecfe9059d139e74ae232ffd57d997ceb80e99be0e7aece1a661763f8c85`; PREQA-001 through PREQA-028 passed.
- Repair impact/scope: PASS. Repair-time evidence matched exactly `device_hub.py`, `test_device_hub.py`, and
  `test_simulated_device_adapter.py`; no protected path or scope broadening was found. QA reused no PASS
  checkpoint because no independently replayable pre-repair source snapshot was preserved.
- Exact prior failure first: PASS. The reset-before-first-connect regression accepted the valid current-epoch
  sample and rejected the deliberately stale old-epoch sample with exact reason `reset_epoch_mismatch`.
- Invalidated/full checks: PASS. All 53 related U1/runtime/logging/protected-baseline tests and all 187
  discovered tests passed; both validators passed; packaging passed with SHA-256
  `d82912fe538d12a8c200b436b5c55f78ed86142f04a8ca912ca2cf9418ce47ba`.
- Tier 3: FAIL at QA-only check `optional_loss_continue_degraded`, run
  `20260912T045650288Z-d699875d0f514ea7b6223caa22da3158`. Before the failure, 15 checks passed, including
  legacy Participant/manual/no-warning parity, exact reset cleanup, accepted post-reset samples in both
  deterministic runs, repeatable value/source timestamp/mapping, unique finalized log paths, and one required
  device-loss ABORT. The probe then called `.value` on `TrialStateMachine.state`, which is canonically a
  string, raising `AttributeError: 'str' object has no attribute 'value'` at line 337 before it could record
  the optional-loss result. Cleanup stopped the timeline, closed the stage, exited naturally with code 1,
  left no Kit process, and did not reproduce the busy-TaskGroup assertion.
- Tier 4 adversarial cases and the final real-Kit confidence gate: `NOT_EXECUTED` under the mandatory strict
  stop rule. Required checks therefore remain unpassed.
- Evidence: `docs/qa/evidence/TASK-0013/qa_exception_cycle_1.json`.

**Failure classification recommendation:** `TEST_ERROR`  
**Recommended route:** `HUMAN_REVIEW_REQUIRED`; exception cycle 1 / 1 failed, the original repair history
remains 3 / 3, the breaker remains `TRIPPED`, and no further automatic specialist dispatch is permitted.

### Additional exception cycle 2 - QA-only repair readiness

`READY_FOR_PRE_QA: YES`

- Production, scene/configuration, tools/development sources and implementation tests were archived and
  SHA-256 fingerprinted before QA repair: 86 files. After readiness checks, every source/test hash and
  snapshot hash matched, with no added or removed source paths.
- A new probe copy under `qa_exception_cycle_2` removes only the two authorized `.value` dereferences
  in the optional-loss condition and evidence serialization. The exact two-line diff is preserved.
  Timeline/logger-active, non-ABORTED, and exactly-one-loss assertions are unchanged.
- Focused QA-only regression: PASS (2 tests). It executes the exact probe AST with canonical string states
  and verifies that ABORTED, inactive timeline/logger, and zero/duplicate loss counts remain rejected.
- Affected regression: PASS (53 tests). Full discovery: PASS (187 tests). Both validators and packaging
  passed; package SHA-256 remains
  `d82912fe538d12a8c200b436b5c55f78ed86142f04a8ca912ca2cf9418ce47ba`; `git diff --check` passed.
- No runtime was launched. Independent runtime QA waits for the Orchestrator's anchored Pre-QA replay and
  explicit continuation approval. Prior FAIL/HUMAN_REVIEW_REQUIRED records, exception-1 failure, original
  3 / 3 repair history, and TRIPPED breaker remain preserved.
- Evidence: `docs/qa/evidence/TASK-0013/qa_exception_cycle_2/qa_repair_readiness.json`;
  `source_freeze_before.json`, `source_snapshot/`, `exact_probe_repair.diff`, and raw offline logs remain
  in that same cycle-specific directory.

### QA cycle 6 result - additional researcher-authorized exception cycle 2

- Verdict: `PASS`. Independent anchored replay passed PREQA-001 through PREQA-028 with the unchanged
  caller-supplied anchor and obligation digests. All 86 frozen production/source and implementation-test
  hashes remained unchanged before and after runtime; no scope broadening occurred.
- No `PASS_REUSED` was claimed: prior full dependency fingerprints were insufficient, so applicable checks
  were executed freshly. The same cycle's offline readiness passed the focused 2-test exact-AST regression,
  53 affected tests, full 187-test suite, both validators, packaging, and diff integrity.
- Failure-first runtime suffix: PASS, run `20260912T051609902Z-fd9a843b53e849efb4e408def195607b` (8 checks).
  The dispatcher selected unchanged optional-loss and remaining Tier-3 statements; no acceptance semantics
  were changed beyond the exact authorized two-line string-state repair.
- Full Tier 3: PASS, run `20260912T051641020Z-f533dfe541734ee29252760b5860b5cc` (19 checks). One DeviceHub
  uses the existing manager subscription; legacy Participant/TOR/no-warning parity, deterministic reset,
  accepted repeatable post-reset mapped samples, unique finalized logs, required one-shot ABORT, optional
  CONTINUE_DEGRADED, reconnect identity/epochs, repeated shutdown, and extension re-enable all passed.
- Tier 4: PASS, run `20260912T051710471Z-506edb8c11574c78ae8618530815d0cc` (12 checks). Required malformed,
  secret/forged provenance, invalid channel/unit/order/epoch/revision, unmapped/rollback, bounded burst and
  stable overflow, exception/loss, partial-connect rollback, and reset/final-close adversarial cases passed.
- Final fresh real-Kit confidence gate: PASS, run `20260912T051728221Z-7fd28aabd1934f32824a957d9d1f8940`.
  Exact repository provenance, stable saved scene, play/stop/reopen, observer release, stage close, lifecycle
  markers, bounded log capture, and natural exit 0 passed. Every current Kit run exited naturally with code 0,
  zero unexpected errors, no residual Kit process, and no busy-TaskGroup assertion recurrence.
- No required check remains `NOT_EXECUTED`. Full evidence:
  `docs/qa/evidence/TASK-0013/qa_exception_cycle_2.json`; raw logs and structured records are preserved beneath
  `docs/qa/evidence/TASK-0013/qa_exception_cycle_2/`.
- Prior failures, exception-1 FAIL, researcher-observed assertion evidence, original 3 / 3 repair history,
  and TRIPPED breaker history remain preserved. QA stops for Orchestrator researcher handoff; no U2 or push.

## 11. Orchestrator routing decision

**Route:** QA_ONLY_EXCEPTION_REPAIR_2  
**QA-triggered repair/retry cycles used:** 3 / 3  
**Retry circuit breaker:** TRIPPED

### Researcher-authorized exception repair cycle

**Authorization:** EXPLICIT; 2026-09-11 researcher message authorizing one exception beyond the 3/3 breaker  
**Exception repair cycles dispatched:** 1 / 1  
**Exception cycle status:** FAIL; HUMAN_REVIEW_REQUIRED  
**Prior HUMAN_REVIEW_REQUIRED status:** PRESERVED  

The researcher explicitly authorizes one bounded exception repair cycle without resetting or erasing the
3/3 history or tripped breaker. Route the QA cycle-4 `IMPLEMENTATION_ERROR` to Implementation. Fix only the
epoch mismatch: after `DeviceHub.reset()`, a newly connected deterministic simulated adapter must emit the
hub's current reset epoch so valid post-reset samples are not rejected as `reset_epoch_mismatch`. Add focused
regression coverage. Allowed repair scope is limited to the affected U1 device lifecycle modules and focused
tests already authorized by U1-R1; no anchor/design weakening or unrelated refactor is permitted.

After repair, rerun the frozen anchored Pre-QA gate because obligation-relevant artifacts changed. Then run
fresh independent QA using valid unaffected PASS reuse only after independent provenance/impact verification;
run the exact prior failure first, invalidated related checks, required Tier 4 `NOT_EXECUTED` checks, and a
real-Kit confidence gate. No U2, vendor/hardware/routing/session-continuity work, release/tag/merge, or push.
If exception-cycle QA fails, restore `HUMAN_REVIEW_REQUIRED`, keep the breaker `TRIPPED`, and stop.

Post-exception anchored readiness: `PRE_QA_READY`; PREQA-001 through PREQA-028 passed with unchanged anchor
SHA-256 `a32149aa5371015284cc79d3f87dc663eb00e797bfdac2cae7eef2325218ca09` and obligation digest
`785a3ecfe9059d139e74ae232ffd57d997ceb80e99be0e7aece1a661763f8c85`. Evidence:
`docs/qa/evidence/TASK-0013/pre_qa_readiness_exception_repair_1.json`.

Cycle 1 dispatch: QA cycle 1 failed at Tier 3 because the QA-only probe compared canonical runtime mode
`PARTICIPANT` to lowercase `participant`. Runtime observations before that assertion were compatible with the
expected legacy baseline. The same early-failure teardown produced the researcher-observed Carb assertion
`Destroying busy TaskGroup!` and exit `-2147483645`. Classification: `TEST_ERROR`. QA alone may correct the
QA-only enum assertion and ensure bounded clean teardown on probe failure, then must restart strict QA at
Tier 1. Production and implementation tests must remain unchanged; the frozen Pre-QA anchor/obligations remain
valid and read-only.

Cycle 1 downstream result: QA cycle 2 failed at Tier 3 on a second QA-only type assumption: the probe called
`.value` on the already serialized state string `MANUAL`. Pre-QA, Tier 1, and fresh real-Kit Tier 2 passed.
The repaired failure path stopped the timeline, closed the stage, exited naturally with code 1, left no Kit
process, and did not reproduce the busy-TaskGroup assertion. Classification remains `TEST_ERROR`.

Cycle 2 dispatch: QA alone may normalize the QA-only state assertion and rerun strict Tier 1 through Tier 4.
Production, implementation tests, the anchor, and frozen obligations remain unchanged and read-only.

Cycle 2 downstream result: QA cycle 3 failed at Tier 3 because the QA-only probe expected `MANUAL` while
the accepted runtime serialized trial state as `MANUAL_DRIVING`. Observed automation was false and HMI
reported no warning or modalities, so evidence supports the intended behavior. Pre-QA and Tiers 1-2 passed;
failure cleanup exited without the busy-TaskGroup assertion. Classification remains `TEST_ERROR`.

Cycle 3 dispatch (final automatic cycle): QA alone may correct this exact QA expectation and rerun strict
Tier 1 through Tier 4. If downstream QA fails, immediately set `HUMAN_REVIEW_REQUIRED`, trip the breaker,
and stop all automatic specialist work. Production and implementation tests remain unchanged.

## 12. Researcher handoff

### Additional researcher-authorized exception cycle 2

The researcher explicitly authorized one additional exception after exception cycle 1 failed. Original
automatic repair history remains 3 / 3 with breaker TRIPPED; exception cycle 1 FAIL and every prior
HUMAN_REVIEW_REQUIRED/FAIL record remain authoritative and preserved.

**Additional exception cycles dispatched:** 1 / 1  
**Additional exception status:** PASS; QA cycle 6 complete, researcher acceptance pending  

Orchestrator replay passed all 28 unchanged obligations. Evidence:
`docs/qa/evidence/TASK-0013/pre_qa_readiness_exception_repair_2.json`. Expected anchor SHA-256 remains
`a32149aa5371015284cc79d3f87dc663eb00e797bfdac2cae7eef2325218ca09` and obligation digest remains
`785a3ecfe9059d139e74ae232ffd57d997ceb80e99be0e7aece1a661763f8c85`.

Only correct the QA-only `optional_loss_continue_degraded` probe's `.value` access on the already serialized
trial-state string, including its evidence serialization. Preserve the failed probe as evidence by creating
a new cycle-specific copy. No production or implementation-test edits are authorized. Working DeviceHub
epoch/reset behavior, contracts, adapters, vendor/device interfaces, and every passing U1 behavior are frozen.
If production changes appear necessary, STOP and report the reason before editing.

Run affected regression/readiness checks first, independently validate unchanged source fingerprints and
checkpoint provenance before PASS reuse, then fresh independent QA from the failure point where valid.
Complete required remaining tiers and final real-Kit confidence gate. A further failure returns immediately
to HUMAN_REVIEW_REQUIRED with no automatic retry. No U2, scope expansion, or push.

**Ready for researcher:** YES; independent QA cycle 6 PASS

QA-approved artifact: `dist/llm_pda.simulator-0.8.0.zip`; SHA-256
`d82912fe538d12a8c200b436b5c55f78ed86142f04a8ca912ca2cf9418ce47ba`.

Manual acceptance steps:

1. Import the ZIP into the intended Kit 110.2/lab setup and open `scenes/highway_v4_physics.usda`.
2. Confirm legacy trial start, TOR/manual/no-warning behavior, reset, abort/finalization, and disable/re-enable.
3. Review cycle-6 simulated-device/time and adversarial evidence in
   `docs/qa/evidence/TASK-0013/qa_exception_cycle_2.json`, then explicitly accept or reject TASK-0013.

This exception changed only two QA-only string-state accesses; all 86 frozen production/source and
implementation-test hashes remained unchanged. All required checks passed with no required NOT_EXECUTED.
PASS reuse was declined due insufficient prior dependency provenance and checks were freshly executed.
All FAIL, HUMAN_REVIEW_REQUIRED, 3/3 TRIPPED, and exception histories remain preserved. No U2, hardware/vendor
support claim, scope expansion, tag, merge, or push. This is a simulated foundation, not real-device validation.

## 13. Researcher decision

`USER_ACCEPTED`

The researcher explicitly accepted TASK-0013 / U1 and authorized one clean scope-audited commit and push of
the current branch to origin. All prior QA FAIL, breaker 3 / 3 TRIPPED, exception, and HUMAN_REVIEW_REQUIRED
history remains preserved above. No U2 or unrelated changes are authorized. The accepted task is archived
under docs/tasks/completed; no validated release tag is requested.
