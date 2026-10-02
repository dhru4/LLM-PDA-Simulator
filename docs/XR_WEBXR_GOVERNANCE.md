# XR / WebXR Governance

## Authority and scope

This file is owner-controlled project policy for all XR, WebXR, Meta XR, Omniverse
Spatial, CloudXR, headset-view, and headset-gaze work. Every future agent must read
it before an XR-related task. It supplements [AGENTS.md](../AGENTS.md) and
[PROJECT_RULES.md](../PROJECT_RULES.md); existing scientific, runtime, task-control,
QA, and release gates remain in force.

Future implementation tasks must not edit, weaken, delete, or bypass this file
unless the researcher explicitly instructs them to update governance. Approval of
an implementation task does not approve a policy change. If a planned change
conflicts with governance, stop the affected work and report the conflict instead
of silently relaxing a rule. Follow the repository's authority hierarchy for
resolution and record explicit governance updates separately from implementation.

This policy establishes architectural boundaries before XR implementation. It
does not authorize study-design changes, participant wording, new scientific
semantics, or claims of hardware/API support or validation.

## Project goal

Add a WebXR / Meta XR layer to the existing Omniverse driving simulator. The
existing Omniverse simulation remains the authoritative simulator. The intended
workstream streams that existing simulation stereoscopically to Meta XR through
the NVIDIA Omniverse Spatial / CloudXR path, offers a small participant-facing
gaze + hand-pinch interface for selecting and starting approved trials, and sends
headset gaze information back into Omniverse through the existing device and
logging architecture.

The XR layer is an additional frontend and sensor source. It is not a replacement
simulator. The streaming path is a project goal, not evidence that a particular
headset, browser, API, or deployment supports it. Future tasks must verify their
specific compatibility and capabilities before claiming them.

## Authoritative simulator and view isolation

- Do not recreate the driving simulation in Unity, Three.js, JavaScript, Unreal,
  or another engine. Do not create a duplicate WebXR version of the USD environment
  for normal operation.
- Do not modify road geometry, vehicle physics, traffic physics, PhysX
  configuration, scenario behavior, takeover-request (TOR) behavior, automation
  behavior, or existing HMI scientific behavior merely to support XR.
- The ego remains the real PhysX vehicle at `/World/WizardVehicle1/Vehicle`.
  Surrounding traffic remains deterministic and kinematic. Perception remains
  read-only. Preserve Scenario / Condition separation and the
  `WarningDecisionManager` -> `WarningPlan` -> HMI boundary.
- Headset movement affects the user's view only, never vehicle physics or
  driving control authority. View transforms must remain separate from ego
  state, automation, and scenario control.
- Do not permanently write headset pose, XR camera offsets, or XR UI state into
  the source USD. Any task-approved runtime view state must be transient, owned,
  and cleaned up without saving it into the source scene.
- Keep XR-specific dependencies in the XR application layer where practical.
  The normal desktop simulator must remain fully usable without WebXR, CloudXR,
  or a headset; desktop startup must not depend on an XR service being present.
- Prefer existing project abstractions over parallel XR-specific managers or
  services. A narrow frontend or device adapter is not authority to duplicate
  simulation, lifecycle, logging, or scientific decision ownership.

## Trial lifecycle and remote-command boundary

- Reuse the existing `StudyService` / `PlatformRuntime` lifecycle for scenario
  selection, START, RESET, and ABORT, including existing preparation, readiness,
  mode, authority, and state-transition checks. Do not create a separate XR trial
  lifecycle or state machine. Frontend connection/view state must not become an
  independent authority for trial state.
- Scenario selection must use stable allowlisted IDs resolved by the host to
  researcher-approved definitions. Browser-provided file paths must never select
  or load scenarios. Browser messages must not supply arbitrary USD paths.
- Remote WebXR messages must not execute arbitrary Python, simulator methods,
  filesystem paths, or USD paths. Use a narrowly defined, validated, allowlisted
  command contract; never evaluate remote code or dynamically dispatch a
  browser-supplied method name. Authorized commands still pass through existing
  lifecycle and permission checks.
- Browser intent is not proof that a trial started or a command succeeded.
  Display and log the authoritative host outcome. Reject invalid, stale,
  duplicate, or unauthorized commands without world mutation or bypassing
  preflight and preparation requirements.
- XR/browser failure must not corrupt the simulator lifecycle. Handle loss and
  recovery through existing lifecycle and explicit device-loss policies. Do not
  silently restart trials, change conditions, or claim a lost device is available.
- RESET must remain deterministic and clear owned transient XR input/UI state.
  ABORT, shutdown, and re-enable must release XR workers, connections, callbacks,
  subscriptions, and runtime view objects without duplicates or stale messages.

## Gaze provenance, validity, and device integration

- Gaze must enter through the existing `DeviceAdapter` / `DeviceHub` architecture,
  including capability, binding, health, calibration where applicable, loss,
  reset, and connection provenance. Do not bypass it with direct browser writes
  to perception, scientific state, or trial logs.
- Explicitly distinguish real eye gaze, head-gaze fallback, simulated/test gaze,
  invalid gaze, and unavailable gaze in contracts, displayed status, and logging.
  Source kind and tracking validity must remain distinguishable. Never silently
  log head gaze as eye gaze; a fallback must be explicit and identifiable.
- Do not call WebXR combined gaze "raw gaze" unless the underlying API actually
  provides raw sensor data. Document what the tested API exposes and any
  filtering, combination, transformation, or estimation it performs or leaves
  unspecified. Do not infer per-eye data from a combined ray.
- Never invent a valid gaze ray when tracking is lost. Invalid tracking and
  unavailable/unsupported gaze remain explicit; last-known, synthetic, or
  head-derived values must not masquerade as a current valid eye-gaze sample.
- Reject invalid numeric values, including NaN and infinity, before sensor data
  crosses into accepted samples or scientific logs. Validate numeric types,
  units, coordinate frames, and ray geometry without fabricating missing data.
- Reuse `ExperimentLogger` for actual accepted samples and device/time outcomes
  where applicable. Preserve existing schema semantics and provenance; an
  additive gaze contract/schema extension requires its own scoped approval and
  tests. Never overwrite existing participant data or introduce an independent
  XR research logger that bypasses the established recording architecture.

## Time domains and measurement claims

Keep these concepts separate, with explicit units and clock domains:

| Time concept | Meaning |
|---|---|
| Browser/source time | Timestamp supplied by the source API in its own clock domain; document its actual semantics. |
| Host receive time | Host-clock observation of receipt; it includes transport/scheduling effects and is not source capture time. |
| Mapped host time | Source time converted through an explicit valid mapping, with mapping revision, epochs, validity, and uncertainty. |
| Simulator time | Authoritative trial/simulation timeline position, subject to lifecycle/reset behavior. |

- Reuse existing `ClockMapping` and `time_mapping` infrastructure where applicable.
  A timestamp conversion does not itself establish synchronization. Preserve
  mapping validity, uncertainty, connection epoch, and reset epoch; unavailable
  mappings must remain explicit rather than receiving invented offsets.
- Do not invent clock synchronization, latency, sampling precision, or timing
  accuracy. Software units or numeric resolution do not prove measurement
  precision. Record only mappings and measurements actually established by the
  approved implementation and tested environment.
- Do not describe software timestamps as physical eye-movement onset. Source
  sampling, browser delivery, host receipt, mapping, and simulator observation
  are separate events unless a measured relationship establishes otherwise.

## Threading, buffering, and failure containment

- XR networking and gaze processing must not block the simulation update thread.
  Keep transport and expensive processing outside that thread, with bounded
  validated handoff into the existing runtime/device update boundary.
- Use bounded queues/buffers, payload sizes, and per-update work; never accumulate
  gaze indefinitely. Respect existing binding capacity/overflow semantics and
  report actual loss/drop outcomes. Queue capacity is not a latency guarantee.
- Transport workers must not mutate Kit/USD/physics/UI objects or bypass lifecycle
  ownership. Reject stale data after reset/reconnect and shut down resources
  safely using existing ownership and epoch mechanisms.
- Optional XR failure must leave desktop operation usable. Required research
  device loss must follow its explicitly configured existing policy; do not
  silently degrade an eye-tracking requirement into head gaze or simulated data.

## Participant interface and research integrity

- Keep the participant XR interface separate from the researcher control
  interface. Limit participant interaction to approved trial selection/start and
  other explicitly approved actions. Researcher configuration, diagnostics,
  paths, condition authoring, and scientific controls stay researcher-facing;
  diagnostics belong in a developer-only/collapsed area.
- Gaze + hand-pinch selection is interface input, not permission to redefine
  takeover-response measurements, thresholds, HMI intensity, warning behavior,
  personalization, or experimental conditions. Participant-facing wording
  remains researcher-controlled.
- Keep competition/demo runs clearly distinguishable from actual research
  trials in UI and recording provenance using existing runtime-mode/recording
  mechanisms where applicable. Do not invent a new trial state machine or
  silently relabel demo/test/simulated-gaze recordings as research evidence.
- Do not claim hardware capabilities, eye tracking, stereoscopic streaming,
  hand tracking, timing accuracy, or validation that were not actually tested.
  State the tested headset/browser/runtime/API combination and limitations.

## Required workflow for every XR-related task

Before implementing, and throughout each XR-related task, every agent must:

1. Read this governance file and the applicable repository/role instructions.
2. Inspect the current repository state, branch, local changes, current task
   record, and existing implementation; do not rely only on conversational memory.
3. Identify existing abstractions relevant to the task, especially lifecycle,
   device, time, logging, view ownership, and runtime-mode boundaries.
4. Check the planned change against these governance rules and document its
   affected/protected domains, scoped acceptance criteria, and verification plan.
5. Keep changes limited to the current task. Follow existing manifest,
   classification, approval, Pre-QA, independent-QA, and release requirements for
   non-trivial work; this file grants no blanket approval for future XR tasks.
6. Add appropriate tests for the task's behavior and failure boundaries, including
   deterministic reset/shutdown, invalid data, lost tracking, bounded buffering,
   clock validity, and command isolation where affected.
7. Run relevant regression tests. Preserve existing tests and validation; never
   weaken, remove, or bypass them to make XR pass. Required automated checks and
   Omniverse/runtime acceptance remain governed by the existing test matrix.
8. Report changed files, tests actually run and their results, manual verification
   needs, and limitations/unverified capabilities. Never represent unexecuted
   hardware/runtime checks as PASS or offline checks as Omniverse QA approval.
9. Stop the affected work and report any conflict instead of silently violating
   governance. Resolve policy changes through explicit researcher instruction.

## Existing repository references

Inspect current definitions at task time; these are integration points, not frozen
XR API specifications:

- Policy and workflow: [PROJECT_RULES.md](../PROJECT_RULES.md),
  [DEVELOPMENT_WORKFLOW.md](DEVELOPMENT_WORKFLOW.md), and
  [task template](tasks/TEMPLATE.md).
- Architecture and scientific contracts: [PRODUCT_VISION.md](PRODUCT_VISION.md),
  [ARCHITECTURE.md](ARCHITECTURE.md), [USD_PATHS.md](USD_PATHS.md),
  [EXPERIMENT_SCHEMA.md](EXPERIMENT_SCHEMA.md), and [U2_WORKFLOW.md](U2_WORKFLOW.md).
- Lifecycle: `extension/llm_pda.simulator/llm_pda_simulator/study_service.py`
  and `platform_runtime.py` in the same directory.
- Devices and time: `device_contracts.py`, `device_hub.py`, and `time_mapping.py`
  in that directory. Existing U1 contracts are vendor-neutral and impose explicit
  binding, loss, queue, and timestamp rules; do not assume an XR gaze schema or
  browser synchronization already exists.
- Recording: `experiment_logger.py` in that directory, including existing
  device/time events and runtime-mode provenance.
- Validation and release: [TEST_MATRIX.md](TEST_MATRIX.md),
  [QA_PROTOCOL.md](qa/QA_PROTOCOL.md), and [RELEASE_PROCESS.md](RELEASE_PROCESS.md).

Preserve the required repository commands for applicable implementation/release
validation:

```bash
python tools/validate_project.py
python tools/validate_usd_paths.py scenes/highway_v4_physics.usda
python -m unittest discover -s tests -v
python tools/build_extension.py
```

Passing automated checks does not establish hardware support or Omniverse QA
approval. No XR feature is ready for researcher testing until the required
independent Omniverse QA Agent issues PASS, and no validated release is tagged
until the researcher manually accepts it in Omniverse.
