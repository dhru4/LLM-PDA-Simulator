# TASK-0002 - Target Architecture for a Modular Human-Autonomy Research Simulation Platform

**Status:** DESIGN_REVIEW
**Created:** 2026-09-09
**Owner:** Orchestrator
**Baseline version:** v0.8.0

## 1. Researcher request

Analyze the existing LLM-PDA Omniverse simulator and propose a target modular architecture that can evolve
it into a reusable, marketable human-autonomy research simulation platform. The platform should support
autonomous driving, embodied AI, human-AI teaming, driver/passenger studies, trust/workload/attention/
takeover/decision-making research, multimodal AI communication, configurable traffic and scenarios,
external research hardware and sensors, reproducible experiments, and participant data collection.

The target should eventually let researchers build studies without modifying core simulator code. The
Research / Solution Agent must compare the current repository with authoritative NVIDIA Omniverse/Kit,
OpenUSD, and PhysX architecture where relevant and cover:

1. core simulation;
2. experiments/studies;
3. reusable data-driven scenarios and events;
4. a vendor-neutral external-device framework spanning Python SDK, USB/serial, UDP/TCP, WebSocket,
   ROS 2, Lab Streaming Layer, and future transports where appropriate;
5. data and time synchronization;
6. AI and embodied-AI integration;
7. researcher-facing configuration and UI;
8. plugin/extension architecture;
9. QA/testing built on TASK-0001;
10. packaging/deployment for other laboratories; and
11. scientific integrity, provenance, reproducibility, raw/derived data separation, and protection
    against hidden condition mutation.

Deliver: (A) current architecture assessment; (B) target architecture; (C) module boundaries and
responsibilities; (D) proposed repository structure; (E) module interfaces; (F) external-device
abstraction; (G) experiment-data architecture; (H) migration strategy; (I) risks and technical unknowns;
(J) phased implementation roadmap; and (K) a recommendation for TASK-0003.

This is a design/architecture task only. Stop after Orchestrator design review and present the proposal to
the researcher. Do not begin implementation until the researcher explicitly approves it.

## 2. Purpose / user value

Establish an evidence-based destination architecture and incremental migration plan that turns the current
single-study-capable simulator into a reusable research platform without sacrificing experimental validity,
runtime safety, or the validated v0.8.0 baseline. The design should make future study construction more
configuration-driven and make new devices, AI providers, scenarios, and analysis outputs extensible without
requiring changes to simulator-core code.

## 3. Scope

### In scope

- Repository and runtime architecture assessment of the current v0.8.0 implementation.
- Target logical and deployment architecture for all eleven requested capability areas.
- Explicit module ownership, dependency direction, lifecycle, and interface contracts.
- Proposed repository/package structure and stable extension/plugin seams.
- Study, condition, trial, session, participant, scenario, event, device, AI, logging, and time-model design.
- Raw/derived data, metadata, schema versioning, provenance, replay/reproducibility, and synchronization.
- Vendor-neutral device capability, transport, calibration, health, loss, buffering, and timestamp contracts.
- Researcher configuration/UI concepts that do not move scientific decisions into presentation code.
- QA architecture extending the tiered TASK-0001 runtime harness.
- Packaging, installation, dependency isolation, configuration portability, and laboratory deployment.
- Incremental migration phases, compatibility strategy, risks, technical spikes, decision gates, and a
  bounded recommendation for TASK-0003.
- Current authoritative NVIDIA Omniverse/Kit, OpenUSD, PhysX, and relevant protocol/project sources for
  material technical claims.

### Out of scope

- Implementing, prototyping, or scaffolding the target architecture.
- Modifying production simulator code, scenes, runtime behavior, experiment configuration, scientific
  logic, participant data handling, build artifacts, or deployment environments.
- Replacing working v0.8.0 components merely for naming, style, or architectural cleanliness.
- Selecting or changing study factors, dependent variables, thresholds, participant wording, prompts,
  personalization policy, HMI intensity, or safety-relevant vehicle behavior.
- Approving breaking changes to stable USD paths, Scenario/Condition semantics, the PhysX ego, deterministic
  kinematic traffic, read-only perception, WarningPlan/HMI separation, or logging truthfulness.
- Beginning TASK-0003 or invoking an Implementation Agent or QA Agent for redesign work.

## 4. Protected baseline behavior

- The ego remains the PhysX vehicle at `/World/WizardVehicle1/Vehicle` unless the researcher separately
  approves a strong, evidenced architectural reason to change it.
- Traffic remains deterministic and kinematic; perception remains read-only.
- Scenario describes the physical world/event sequence; Condition describes experimental manipulation.
- `WarningDecisionManager` owns creation of `WarningPlan`; HMI executes plans and does not select conditions.
- AI/LLM providers remain behind provider-neutral decision interfaces and do not mutate simulator core.
- The logger records actual delivered behavior as well as assigned configuration and never overwrites
  participant data.
- Existing scenario/condition JSON semantics and stable USD paths do not change silently.
- Startup, shutdown, disable/re-enable, and reset remain deterministic, leak-free, and rerun-safe.
- No legacy Script Editor controller runs concurrently with extension-owned controllers.
- Existing v0.8.0 behavior remains the compatibility baseline unless a separately approved migration gate
  documents why and how a change is required.
- TASK-0001's real-Omniverse, tiered runtime QA infrastructure remains authoritative and is extended rather
  than bypassed.

## 5. Researcher-controlled decisions

- Approval or rejection of the proposed target architecture and phased roadmap.
- Any intentional break from v0.8.0 architecture invariants or stable interfaces.
- Study semantics, participant/session policy, randomization policy, dependent variables, and safety rules.
- Supported deployment targets and the first external-device, AI-provider, or transport integrations.
- Public plugin/API compatibility commitments and product/distribution/licensing choices.
- The exact scope and authorization to begin TASK-0003 implementation.

## 6. Acceptance criteria

- [x] AC-1: Deliverable A maps current repository modules, data flow, runtime ownership, lifecycle, strengths,
  coupling, and gaps without speculative redesign of working components.
- [x] AC-2: Deliverables B-C define a target layered/component architecture, dependency direction, module
  responsibilities, and lifecycle ownership for every requested capability area.
- [x] AC-3: Deliverables D-E propose a repository structure and concrete, versionable interface contracts
  between simulation, study, scenario, devices, synchronization, AI, UI, plugins, logging, and QA.
- [x] AC-4: Deliverable F defines a vendor-neutral external-device abstraction covering capabilities,
  transports, discovery/configuration, connect/disconnect, calibration, health, timestamps, buffering,
  failure/loss behavior, commands, and deterministic logging.
- [x] AC-5: Deliverable G defines session/trial/event data, raw versus derived streams, clocks and timestamp
  domains, synchronization, provenance, schemas, metadata, storage/finalization, replay, and non-overwrite
  guarantees.
- [x] AC-6: The AI layer supports local/cloud providers, RAG/personalization, multimodal inputs, configurable
  roles, and visual/audio/haptic outputs while remaining separated from core simulation and researcher-owned
  study semantics.
- [x] AC-7: The study/scenario design is data-driven, schema-versioned, and extensible so future researchers
  can define studies without editing core code, while preserving Scenario/Condition independence.
- [x] AC-8: The plugin model states extension points, discovery/registration, capability declarations,
  version compatibility, dependency/isolation rules, failure containment, and trust/security boundaries.
- [x] AC-9: QA architecture builds explicitly on TASK-0001, defines offline/smoke/runtime/edge tiers, contract
  tests, simulated-device tests, reproducibility checks, and plugin/package compatibility gates.
- [x] AC-10: Packaging/deployment design addresses direct-import Kit extension packaging, dependencies,
  configuration, assets, version compatibility, lab-machine validation, upgrades, diagnostics, and rollback.
- [x] AC-11: Deliverable H provides incremental migration phases with compatibility adapters, objective exit
  criteria, rollback points, and no big-bang rewrite.
- [x] AC-12: Deliverable I distinguishes known risks from technical unknowns and identifies bounded spikes or
  decisions needed before implementation.
- [x] AC-13: Deliverables J-K provide a sequenced roadmap and one narrowly scoped TASK-0003 recommendation
  that creates architectural leverage while minimizing behavioral/scientific risk.
- [x] AC-14: Material Omniverse/Kit, OpenUSD, PhysX, ROS 2, LSL, or transport/API claims cite authoritative
  current sources and clearly state version assumptions or uncertainty.
- [x] AC-15: The Orchestrator reviews the proposal against the researcher request and repository invariants,
  records approval/revision findings, and stops for researcher review without implementation.

## 7. Research / Solution Design

**Research Agent status:** COMPLETE
**Design revision:** R1 (2026-09-09)

The recommendation is an incremental **modular monolith in Kit with isolated adapters**, not a rewrite and
not a distributed system by default. Preserve the validated v0.8.0 behavior behind versioned contracts,
introduce one composition/lifecycle root, make experiment assignments immutable before a trial is armed,
and move optional devices, transports, AI providers, storage backends, and HMI modalities behind explicit
registries. Blocking I/O and native/ABI-sensitive dependencies run outside the Kit update callback and may
run in supervised sidecars; all USD/PhysX mutation remains at one deterministic Kit-thread commit point.

### A. Current architecture assessment

#### A1. Repository, ownership, data flow, and lifecycle

- The repository contains one Python Kit extension, `llm_pda.simulator-0.8.0`, whose only explicit Kit
  dependency is `omni.kit.uiapp`. `LlmPdaSimulatorExtension` owns enable/disable, one window, example install,
  and one `ScenarioEditor`.
- `ScenarioEditor` combines experimenter UI, editable state, scenario/condition file I/O, config assembly,
  active-stage detection, manager creation, trial commands, and status rendering. It retains a Kit update
  subscription for monitor refresh.
- `ScenarioManager` is the runtime composition root and update loop. It owns stage/timeline, stable-prim
  checks, kinematic traffic, all runtime subsystems, the main update subscription, accumulated
  `simulation_time`, world mutation, perception, events, warning/HMI execution, and logging.
- The direct-import ZIP is deterministic. Canonical scenario/condition JSON becomes non-overwriting examples.
  Runtime user data live below `~/LLM_PDA_Simulator_Data`.
- TASK-0001 provides the real-Kit harness: unique evidence, exact app/repository-extension provenance, scene
  and prim checks, timeline play/stop/reopen, structured evidence, current-run error detection, bounded
  process containment, awaited stage close, lifecycle markers, and natural-exit gates.

| Current module | Responsibility and assessment |
|---|---|
| `extension.py` | Correct Kit lifetime root; startup failures are printed rather than surfaced as structured failed state. |
| `scenario_editor.py` | Useful experimenter-first UI, but persistence and scientific config assembly are coupled to widgets. |
| `scenario_manager.py` | One owner prevents duplicate writers, but this is the coupling point for nearly every subsystem. |
| `scenario_model.py` | Preserves legacy behavior and Scenario/Condition separation; validation is split and schemas are implicit Python. |
| `condition_model.py` / `condition_manager.py` | Strong fail-closed scientific boundary and provider registry; untyped mutable dictionaries are the contract. |
| `warning_decision.py` | Correct delivery/message authorization and provenance; provider calls are synchronous with no deadline/cancellation/isolation. |
| `event_scheduler.py` / `trial_state.py` | Small deterministic histories; actions call concrete manager methods and vocabulary is closed in manager validation. |
| `ego_controller.py` | Preserves the stable real PhysX ego and calibrated steering sign; concrete attributes couple it to the current scene. |
| traffic inside `ScenarioManager` | Scientifically appropriate deterministic kinematics; not a separate actor contract. |
| `perception.py` / `live_state.py` | Correct read-only world observation and useful snapshot; schema and sample phase are informal. |
| `hmi.py` | Correct `WarningPlan` executor with actual backend status; backends are constructed in place, audio is Windows-specific, tactile is a stub. |
| `experiment_logger.py` | Valuable non-overwrite suffixes, flush, atomic JSON replace and finalization; storage and derived DV detection are combined. |
| `paths.py` | Safe non-overwriting examples; fixed per-user policy has no lab/study namespace or deployment config. |

```text
ScenarioEditor -> ScenarioManager.prepare/run
                         |
Kit update dt -> ego + deterministic traffic -> USD/PhysX
                         |
                         +-> read-only Perception -> LiveState
                         |          |                   |
                         |          +-> EventScheduler--+
                         |                              v
                         +--------------------> ConditionManager
                                                       |
                                                 WarningPlan
                                                       |
                                                  HMI execution
                                                       |
                                      CSV + event/session JSON logger
```

Lifecycle is generally safe: both update subscriptions are retained and nulled; manager shutdown finalizes
an active log as aborted, releases ego automation, stops timeline, and shuts down HMI/perception/ego. Reset
clears ego, traffic, perception history, scheduler, state, live state, HMI and decision history.

#### A2. Strengths to preserve

1. Scenario owns world/event sequence; Condition owns manipulation.
2. The PhysX ego and deterministic kinematic traffic retain distinct behavior.
3. Perception observes but does not mutate the world.
4. Provider scope is delivery/message-specific; a requested missing provider blocks instead of falling back.
5. HMI executes `WarningPlan` and reports backend outcomes.
6. Trial/scheduler histories make transitions observable.
7. Trial filenames and example install avoid silent overwrites.
8. Reset, abort, completion, shutdown and disable/re-enable are explicit.
9. Pure-Python logic is offline-testable and TASK-0001 supplies real runtime evidence.

#### A3. Gaps and concrete findings

- There is no reusable **Study** object for roles, session/trial sequence, assignment/randomization,
  required devices/providers, privacy or data policy. Researchers cannot yet define a complete study without
  editing UI/core behavior.
- There is no immutable resolved-trial artifact or digest proving the validated Scenario/Condition/assets are
  what ran. Mutable dictionaries cross boundaries.
- `ScenarioManager` mixes composition, lifecycle, clock, traffic, scheduling, decisions, HMI and logging;
  optional integrations added there would amplify reset/shutdown/timing risk.
- UI performs scientific JSON I/O and owns manager creation, preventing reuse by a headless runner.
- Events, modalities, devices and storage lack registry-backed capability, compatibility, permission and
  containment contracts.
- Provider execution is synchronous and unbounded; no request ID, deadline, cancellation, availability,
  retry, cache/replay, or disclosure record exists.
- Devices lack descriptor/binding, calibration, health, timestamps, buffers, loss policy, command ack and
  reconnect semantics.
- `simulation_time` is summed Kit update `dt`, without physics-step index/phase, host monotonic time,
  clock mapping or uncertainty. Per-row UTC is audit metadata, not synchronization.
- Rows combine observations with derived lane/TTC. The logger also computes first input/takeover response,
  so raw evidence and derived DVs are not separate.
- **Concrete data-integrity defect for a later task:** `ExperimentLogger.start_trial` overwrites its
  `condition` parameter with the context's condition-ID string before assembling `_trial_metadata`; therefore
  `condition_snapshot` is the ID, not the full normalized Condition promised by documentation. Exact
  `WarningPlan` and HMI records are still captured. This task does not repair it.
- Permissive normalization overwrites schema/software-version fields but does not preserve a migration report
  showing missing/changed source fields.
- Session metadata replacement has no cross-process lock, checksums, recovery journal or immutable run ID.
  Concurrent instances targeting one participant/session can race despite filename checks.
- `Path.home()` storage, dependency locks/SBOM, native SDK isolation, upgrade/rollback, plugin trust and
  multi-lab compatibility are not represented.

### B. Target architecture

#### B1. Style and dependency rule

Use a **hexagonal modular monolith** for the authoritative Kit runtime, surrounded by optional sidecars. Pure
domain contracts import no `omni`, `pxr`, vendor SDK, network client or UI. Kit, storage, device, transport,
AI and HMI modules implement inward-defined ports. Optional modules never reach around ports to mutate the
stage or assignment.

```text
                    Researcher UI / Headless Runner
                               |
                         Application Service
             validate -> resolve -> arm -> run -> finalize
                               |
  +----------------------------+-----------------------------+
  | Study/assignment | Scenario/events | Condition/decision  |  pure domain
  | trial state      | time contracts  | provenance/contracts|
  +----------------------------+-----------------------------+
                               |
                    PlatformRuntime (one owner)
             one frame/physics-phase transaction boundary
       +-----------+-----------+-----------+-----------+
       |           |           |           |           |
   Kit/PhysX   Perception   Device Hub  AI broker   HMI router
    adapter     (read)       + Sync      (async)    + modalities
       |                       |                        |
  USD stage          in-process adapters or supervised sidecars
       |                       |
       +------------------ Event/Stream Recorder --------------+
                               |
                   immutable raw trial run + derived products
```

Dependency direction is `UI/plugins/adapters -> application -> domain contracts`. A transport depends on a
device port, never the reverse. A provider returns a proposal, never a world command or mutated Condition.

#### B2. Ownership and deterministic commit point

- `PlatformRuntime` alone owns active trial, Kit update/physics subscription, stage and mutation transaction.
- Workers may do I/O/computation but never touch USD, PhysX, UI widgets or mutable trial state. They emit
  immutable envelopes to bounded queues.
- At one documented phase per authoritative simulation/physics step, runtime snapshots queue cutoffs, sorts
  accepted envelopes by `(mapped_trial_time, source_id, source_sequence)`, applies authorized commands,
  updates world, observes, evaluates events/decisions, executes HMI, and records facts. Exact pre/post-physics
  phase is a Kit 110.2 spike; v0.8 update order stays unchanged until it passes regression.
- Plugins do not create independent global update callbacks to mutate trials. They register phase callbacks;
  runtime owns and releases the underlying subscription.

#### B3. Study/scenario/condition/AI/UI model

- `StudyDefinition_v1` references versioned Scenario/Condition documents and declares roles, assignment
  policy identifier/config, capability requirements, privacy/export policy, and compatibility. It does not
  contain world dynamics or warning content.
- `ScenarioDefinition_v2` remains physical world/event sequence. Registered event/actor capabilities use
  versioned config. Logical USD asset IDs resolve at arm time; resolved paths and digests are recorded.
- `ConditionDefinition_v1` remains manipulation. Namespaced extensions are strict; existing v0.8 semantics
  remain. `TrialAssignment` selects IDs but cannot edit definitions.
- `ResolvedTrialPlan_v1` is an immutable canonical snapshot of Study, Scenario, Condition, assets, seeds,
  plugins/devices/providers and explicit loss policies with SHA-256 digests. Arm validates it and freezes
  registries; later UI edits apply only to a future plan.
- Runtime facts (`TrialState`, events, plans, HMI executions, device health/samples and command acks) remain
  separate from assignment facts.
- `DecisionProvider` supports fixed/local/cloud/RAG/replay via an async, deadline-bounded request/proposal
  contract. Availability is preflighted. `ContextAssembler` exposes only versioned allowlisted multimodal
  features; raw participant data are not disclosed merely because present.
- Researcher-owned configuration selects roles, prompt/template and knowledge-base IDs, personalization
  scope, deadline and fallback. RAG provenance records model/runtime, prompt/template and corpus/retrieval
  digests, parameters/seed where available, request/response IDs, latency and errors.
- Providers return `DecisionProposal`; only `WarningDecisionManager` validates scopes and constructs
  `WarningPlan`, rejecting attempts to change Scenario, Condition, safety, threshold or trial state.
  HMI/embodied adapters execute visual/audio/haptic/speech/avatar capabilities and log actual start/stop/ack.
- `StudyService` exposes load, strict validate, migrate-with-report, resolve, preflight, arm, run, reset,
  abort, finalize and export. Kit UI and a future headless runner use the same service. Widgets own no file
  paths/defaults/scientific decisions. Assignment/randomization algorithms and records are researcher-approved.

#### B4. Plugin/extension model

Kit extensions remain deployment/lifecycle units with explicit `extension.toml` dependencies. LLM-PDA
plugins register narrow capabilities: event trigger/action, scenario actor, perception feature, device,
transport, clock mapper, decision provider, HMI modality, storage, assignment policy or exporter.

Each manifest declares plugin ID/version, supported platform-contract/core/Kit/Python/platform ranges,
capabilities/schema IDs, Kit/native dependencies, permissions (filesystem/network/device/participant
data/model), execution mode (`in_process`/`sidecar`), settings namespace, health and self-test. Discovery is
allowlisted; no arbitrary import from participant directories. Duplicate IDs/incompatibility fail preflight.
Registries freeze at arm; active-trial hot loading is prohibited. Registration returns a disposable handle
owned by runtime. Exceptions become health/events; sidecars have authenticated local IPC, limits, heartbeat,
controlled restart and bounded queues. Restarts never replay expired output commands. Public API/signing/
marketplace policy remains researcher/product-controlled.

### C. Module boundaries and lifecycle

| Target module | Owns | Must not own |
|---|---|---|
| `contracts` | Immutable versioned IDs/envelopes/protocols and compatibility | Kit, UI, I/O or study semantics |
| `study` | Strict load/validation, explicit migrations, assignment interface, plan hashes | Scenario dynamics, HMI, vendor code |
| `runtime` | Composition, lifecycle, phase order, active plan, registry freeze, command authorization | Widget state, transport/provider logic |
| `kit_adapter` | UsdContext/timeline/stage events, stable paths, main-thread commit, handles | Study selection or blocking calls |
| `simulation` | Existing PhysX ego and deterministic kinematic traffic adapters | Perception mutation or Condition logic |
| `scenario` | Scenario/event/actor contracts and deterministic scheduler | Condition/HMI semantics |
| `perception` | Read-only observations and declared derived live features | World mutation/device actuation |
| `condition` / `decision` | Immutable Condition, proposal authorization, `WarningPlan` authority | HMI/world mutation |
| `devices` | Bindings, capabilities, adapters, health, buffers, commands/acks and loss execution | Vendor code in core or USD access |
| `time_sync` | Clock registry, anchors, mapping revisions and uncertainty | Rewriting raw timestamps |
| `ai` | Async provider broker, context allowlist, local/cloud/RAG/replay adapters | Final plan, HMI/world or hidden study policy |
| `hmi` | Output routing and actual execution records | Condition/personalization choice |
| `recording` | Append-only streams/events, manifests, hashes, finalization/recovery | DV definitions/analysis |
| `analysis` | Versioned derived transforms with provenance | Raw modification |
| `ui` | Views/view-models calling services | Persistence/runtime/scientific defaults |
| `plugin_host` | Trusted discovery, declarations, compatibility, permissions/health/handles | Implicit imports or port bypass |
| `diagnostics` | Developer health/performance/redacted support bundles | Participant scientific controls |

Platform lifecycle is distinct from scientific trial state:
`CREATED -> CONFIGURED -> PREFLIGHTED -> ARMED -> RUNNING -> FINALIZING -> STOPPED`, plus `FAULTED`.
Components implement applicable `configure`, `preflight`, `start`, `reset`, `stop(deadline)`,
`shutdown(deadline)` and `health` operations.

Startup order is registries -> storage reservation -> clock -> required devices/providers -> simulation ->
UI commands. Recorder starts before any world/external output. Shutdown reverses ownership, rejects new work,
issues safe-stop, drains through a cutoff, records loss/drop/failure, finalizes or marks recoverable, releases
every handle/process, then stage/window. Reset cancels providers, invalidates commands, epochs queues, clears
outputs, resets current ego/traffic/perception/event/HMI/decision state and simulation time, and rejects old-
epoch arrivals from affecting the next trial while logging them as late.

### D. Proposed repository structure

This destination is reached gradually. Early phases keep packages within the existing extension so the
direct-import ZIP and extension ID do not change.

```text
apps/
  llmpda.sim.kit                    # final lab app; locked extension dependency solution
extensions/
  llm_pda.platform/                 # compatibility facade/composition root
  llm_pda.runtime.kit/              # UsdContext, timeline, stage/update integration
  llm_pda.ui/                       # researcher UI/view-models
  llm_pda.hmi.standard/             # bundled visual/audio modalities
  llm_pda.qa.runtime/               # QA-only hooks, not production-autoloaded
packages/
  llm_pda_contracts/                # pure Python contracts/compatibility
  llm_pda_study/                    # schemas, migrations, bundle resolution
  llm_pda_runtime/                  # lifecycle/application service
  llm_pda_scenario/                 # actors, events, scheduler
  llm_pda_condition/                # Condition/WarningPlan authority
  llm_pda_devices/                  # hub, adapter/transport ports, simulators
  llm_pda_time/                     # clock domains/mappings
  llm_pda_recording/                # recorder/finalizer/recovery/export ports
  llm_pda_analysis/                 # derived outputs only
plugins/
  devices/<plugin_id>/  providers/<plugin_id>/  hmi/<plugin_id>/  scenarios/<plugin_id>/
schemas/
  study/v1/  scenario/v2/  condition/v1/  warning-plan/v1/
  device/v1/  event/v1/  stream/v1/  manifest/v1/  plugin/v1/
studies/<study_id>/
  study.json  scenarios/  conditions/  assets/  prompts/  knowledge/
scenes/ scenarios/ conditions/        # retained v0.8 compatibility content
tests/
  unit/ contract/ property/ integration/ fixtures/ simulated_devices/
tools/qa/                             # TASK-0001 launcher plus task suites
tools/build/                          # deterministic extension/app/plugin/lab builds
docs/ api/ migrations/ deployment/ qa/
```

Study bundles use relative logical references. OpenUSD sublayers/references/payloads may compose reusable
visual/physical assets, while scientific behavior stays in Scenario/Condition documents. Resolved OpenUSD
identifiers/context are logged. Stable v0.8 prim paths remain compatibility contracts.

### E. Versioned module interfaces

Cross-module messages carry `schema_id`/version, `run_id`, `trial_epoch`, `source_id`, source sequence and
trace/correlation ID as applicable. Canonical JSON is used for hashing/interchange; in-process Python uses
frozen dataclasses/Protocols rather than shared dicts. Major incompatibility fails; optional minor fields are
explicit; migration preserves source plus a report.

```text
StudyDefinition_v1
  study_id, roles, scenario_refs, condition_refs, assignment_policy_ref,
  required_capabilities, data_policy, compatibility, namespaced_extensions

ResolvedTrialPlan_v1
  run_id, participant/session/trial IDs, assignment_record,
  complete study/scenario/condition snapshots + digests, seeds,
  assets, plugin/device/provider bindings, loss/privacy policies

StepContext_v1
  run_id, trial_epoch, step_index, phase, dt_ns, simulation_time_ns,
  host_monotonic_ns, wall_utc_ns, registry_revision

DomainEvent_v1
  event_id/type/source/sequence, raw + mapped timestamps, payload,
  causation_id, correlation_id, outcome

LiveStateSnapshot_v3
  step context, read-only simulation/perception, authorized device features

WarningPlan_v1
  current semantics + request/proposal IDs, authorization decision,
  validity/deadline, provider and condition digests

HMIExecutionRecord_v1
  plan/modality, requested/start/end times, ack/status/error,
  adapter/device identity and actual parameters
```

Principal ports:

```text
StudyRepository.load(ref) -> SourceDocument
StudyResolver.resolve(documents, assignment, registry) -> ResolvedTrialPlan
AssignmentProvider.assign(session, study_snapshot) -> AssignmentRecord

ScenarioRuntime.prepare(resolved_scenario, world_port)
ScenarioRuntime.reset(epoch)
ScenarioRuntime.update(step, perception) -> tuple[DomainEvent, ...]

WorldPort.verify(interface_contract) -> VerificationReport
WorldPort.reset(plan)
WorldPort.commit(step, tuple[AuthorizedWorldCommand, ...])
PerceptionPort.observe(step) -> PerceptionSnapshot

DecisionProvider.preflight(binding) -> HealthSnapshot
DecisionProvider.decide(DecisionRequest, cancellation, deadline) -> DecisionProposal
WarningDecisionPort.authorize(condition, request, proposal) -> WarningPlan

HMIModality.execute(WarningPlan, StepContext) -> HMIExecutionRecord
HMIModality.clear(epoch, deadline) -> Outcome

Recorder.reserve(ResolvedTrialPlan) -> RunHandle        # exclusive/non-overwriting
Recorder.append(EventOrSampleEnvelope)
Recorder.flush(cutoff)
Recorder.finalize(FinalizationRecord) -> ImmutableRunManifest
Recorder.recover(run_path) -> RecoveryReport
```

Events are facts, not unrestricted commands. World mutation requires an `AuthorizedWorldCommand` created by
scenario/safety authority and checked against the plan. Perception, devices, AI, UI and logger gain no world
authority by publishing an event.

### F. Vendor-neutral external-device framework

#### F1. Capability, adapter, and transport contracts

A device plugin composes a **device adapter** (vendor semantics) with a **transport adapter** (bytes/messages).
Core consumes capabilities, never socket/serial/ROS/LSL/vendor types.

```text
DeviceDescriptor_v1:
  adapter/plugin/version, stable device_id, model/serial/firmware,
  capabilities, channels/units/rates, clock domains, calibration requirements,
  commands and transport requirements

DeviceBinding_v1:
  descriptor selectors, explicit endpoint, adapter/transport config refs,
  required/optional role, buffer/drop policy, health limits, loss/reconnect policy

DeviceSample_v1:
  device_id, stream_id, channel schema/units, payload or blob ref,
  device timestamp/domain, host receive monotonic timestamp,
  mapped trial timestamp/mapping revision/uncertainty, sequence, quality flags

DeviceCommand_v1 / CommandAck_v1:
  command_id, capability, parameters, issued/deadline/expiry times, epoch,
  idempotency key, accepted/applied/rejected/expired status, actual application time
```

Capabilities include `sample_source`, `feature_source`, `input_control`, `marker_sink`, `actuator`,
`calibratable`, and `health_reporter`, with namespaced gaze/physiology/steering/haptic/audio/digital-trigger
sub-capabilities. Units and channel schemas are mandatory.

Lifecycle is `discover -> configure -> connect -> calibrate -> start_stream/poll/send -> stop_stream ->
disconnect -> shutdown`, each with deadlines and health. Discovery is read-only and never silently binds the
first match; preflight shows candidates and the plan freezes a stable identity. Calibration artifacts are
immutable, timestamped, hashed and tied to device/firmware/operator/procedure.

#### F2. Transport coverage

| Transport | Adapter rule |
|---|---|
| Python/vendor SDK | In-process worker only for verified nonblocking Kit-compatible pure Python. Native DLL/runtime conflicts, blocking/crash-prone code or proprietary runtimes use a pinned sidecar. |
| USB/HID | Enumerate vendor/product/serial/interface; transport moves reports, device adapter owns semantics. Hotplug is a health transition; native libraries normally use a sidecar. |
| Serial | Explicit port identity and baud/framing/flow control; finite read/write timeouts, framing parser, corruption counters and reconnect backoff. |
| UDP | Add application schema/version, source/session, sequence/timestamp, length/integrity, duplicate/reorder/loss detection and sender allowlist because UDP is minimal/best-effort. |
| TCP | Add application framing, limits, heartbeat, deadline, peer identity and reconnect despite reliable ordered bytes. Expire stale queued commands. |
| WebSocket | Versioned subprotocol/schema, limits, ping/pong/close, authentication and TLS off-loopback; do not infer application semantics from arbitrary transport frames. |
| ROS 2 | Prefer a bridge sidecar. Pin one distro/RMW per lab; declare topic/type/QoS, namespace/domain/security and clock type; never spin an executor on Kit thread. Log history/reliability/durability/deadline/lifespan/liveliness. |
| Lab Streaming Layer | Prefer official liblsl/pylsl sidecar unless ABI tests pass. Preserve stream metadata/source ID, raw outlet stamps, offset history/uncertainty, gaps/recovery; optionally store/link LabRecorder XDF. Do not overwrite raw stamps. |
| Future CAN/BLE/shared memory/replay | Add transport plugins under the same contracts. Safety-relevant control requires a separate approved task. |

Every receive path has a bounded queue with explicit capacity and `drop_oldest`, `drop_newest`,
`block_producer`, or `abort_trial` policy; core never silently chooses. Log every drop, parse/stale/duplicate
error, clock discontinuity, reconnect and late arrival. Backpressure never blocks Kit.

Required-device loss behavior and actuator safe state are researcher-controlled fields. Optional absence may
continue only when Study permits and logs it. Unacknowledged output is not delivered. Reconnect creates a
connection epoch and revalidates identity/calibration; expired commands never replay. Bind network listeners
to loopback by default; remote use requires allowlists and authenticated encryption. Secrets are referenced
from a lab secret binding and never embedded in study bundles, participant logs or support bundles.

### G. Experiment-data and time architecture

#### G1. Immutable run and storage layout

Participant identity policy remains researcher-controlled. Every attempt receives an opaque globally unique
`run_id` in addition to human labels. Reservation uses exclusive creation; one writer owns one run directory.

```text
data/<study_id>/<participant_key>/<session_id>/<run_id>/
  run.manifest.json                # WRITING -> FINALIZED/ABORTED/RECOVERABLE
  resolved_trial_plan.json         # complete immutable assignment/digests
  preflight.json
  events/events-000001.ndjson      # append-only lifecycle/decision/HMI/health facts
  streams/<stream_id>/chunk-*.parquet
  blobs/<content-hash>.<ext>       # optional audio/video/vendor raw files
  clocks/<clock_id>/anchors.ndjson
  raw_external/<adapter-native files or XDF links>
  derived/<pipeline_id>/<version>/ # never mixed with/over raw
  inventory.sha256
```

Current frame CSV and event JSON remain v0.8 compatibility artifacts during migration. Immutable Parquet
chunks are a target adapter for high-rate typed streams, not mandatory for the first phase. Final manifest
inventories schemas, files/sizes/hashes, sample/time bounds, drops, versions and reason. Temporary files have
a distinct suffix; recovery never presents them as finalized.

#### G2. Raw, derived, and scientific provenance

- **Assignment/source:** source bytes, validation/migration report, canonical resolved snapshots/digests,
  assets and seeds.
- **Raw observations:** exact vendor payload or lossless typed decode, source/receive timestamps, sequence and
  quality; raw simulator observations/controls; provider requests/responses; commands/acks; actual HMI.
- **Derived live features:** TTC/lane, gaze/attention/workload, transcript, etc., each with algorithm/version/
  config/input references and quality. Derived features may support runtime decisions but stay labeled.
- **Analysis/DVs:** takeover-response and all aggregations/exclusions/model outputs are versioned pipelines
  below `derived/`; they never modify raw. This design does not change any current threshold or DV.

Provenance records software commit/release, app/full Kit build, Python/OS/hardware, enabled extension IDs and
resolved paths, plugin manifests/permissions, dependency lock/SBOM, root USD layer and resolved asset IDs/
digests, source/canonical Study/Scenario/Condition digests, seeds, devices/firmware/calibration, clocks and
recorder schemas. AI adds authorized context manifest, prompt/template/knowledge/retrieval digests, model/
runtime/parameters, request/response/error and replay status under approved privacy rules.

Recorder starts before world/output, writes append-only or immutable chunks, flushes boundedly, and finalizes
complete/reset/abort/shutdown/loss/failure. Session indexes derive from run manifests or update under a lock;
they are not sole truth. Checksums detect mutation; signing/encryption/key custody is a deployment decision.
PII/biometric paths, retention/export and backups need a lab data plan. Support bundles redact participant
data/secrets by default.

#### G3. Clock domains and synchronization

Never treat one timestamp as universal. Register:

- `simulation`: pausable/resettable authoritative trial time plus step index/phase;
- `host_monotonic`: non-adjustable integer nanoseconds for local duration/order;
- `wall_utc`: human/audit time that may jump and is not duration/order authority;
- `device:<id>`: declared hardware/SDK epoch, rate and wrap behavior;
- `lsl:<source_id>`: LSL steady-clock domain and correction history;
- `ros:<domain>`: explicitly ROS/system/steady time; and
- optional PTP/NTP-disciplined domains with measured health/uncertainty.

Preserve source timestamp and capture host-monotonic receive time. `ClockAnchor_v1` stores paired observations,
delay/round trip when known, offset/drift model, uncertainty, method and mapping revision. A versioned
piecewise-affine map adds host/trial time; it never replaces raw time. Offline correction writes a derived
mapping using all anchors. LSL requires stamps plus offset history; ROS time may pause/jump backward. NTP/PTP
names are not accuracy evidence: record observed offset/jitter/uncertainty or `unknown`.

Order within a step uses explicit phase and per-source sequence. Equal timestamps do not imply cause;
`causation_id`/`correlation_id` links event -> request -> proposal -> plan -> output/ack. Acceptable clock
uncertainty and hardware triggers remain study decisions.

#### G4. Replay

Data replay republishes recorded envelopes/mappings without world mutation. Deterministic scenario replay
reruns a resolved plan with recorded seeds/external inputs and compares state/event/plan/HMI hashes within
documented tolerances. Exact AI comparison uses recorded-response replay where live providers are
nondeterministic. Omni Physics warns that mid-contact state cannot be assumed exactly recoverable, so replay
starts from the initial trial state unless a separately validated mechanism exists.

### H. Incremental migration strategy

No big-bang split. Each phase retains the `llm_pda.simulator` facade, stable paths, JSON semantics, current
CSV/event artifacts and TASK-0001 gates until a separately accepted task supersedes them.

| Phase | Change | Objective exit criteria | Rollback |
|---|---|---|---|
| H0 characterize | Treat v0.8/TASK-0001 as oracle; add missing golden schema/log/lifecycle characterization. | Four offline commands and real-Kit regression pass; inventory approved. | No production change. |
| H1 contracts shadow | Pure contracts/JSON Schemas, migration reports, Study and resolved-plan hashing; offline adaptation only. | Deterministic digests, source preservation, legacy fixtures, no runtime diff. | Remove unused shadow code. |
| H2 application/lifecycle seams | Add `PlatformRuntime`/`StudyService` behind current UI; wrap existing algorithms/order. | Equivalent state/event/HMI/log behavior; all handles released. | Facade calls original manager. |
| H3 plan/recorder | Arm immutable plan; fix Condition snapshot; run IDs, manifest/journal, raw/derived labels, legacy export. | Post-arm mutation rejected; complete/reset/abort/recovery/non-overwrite pass. | Select legacy logger; never delete new raw data. |
| H4 device/time foundation | Simulated adapters, transport SPI, clocks, queues, sidecar supervisor; no study hardware. | Fault/timing contracts pass; zero-device frame/reset/shutdown unchanged. | Disable optional device extensions. |
| H5 first approved integration | One researcher-selected device/transport with explicit calibration/loss/time policy and replay double. | Lab hardware/alignment meets researcher tolerance. | Disable plugin/device-free baseline. |
| H6 AI/HMI plugins | Migrate fixed provider/modalities to registries; add one separately approved provider/modality. | Scope, timeout, replay, provenance, ack/privacy and A/B pass. | Built-in fixed/standard implementations. |
| H7 deployment | Split optional Kit extensions, lock app dependencies, offline bundle assets/deps, upgrade/rollback diagnostics. | Clean-machine matrix, deterministic SBOM, migration/rollback and provenance gates pass. | Accepted single-extension ZIP. |

Each phase is its own task/review/implementation/independent-QA/researcher-acceptance cycle. Migration writes a
new file plus report and never edits the only source. Old readers are not claimed compatible with new major
schemas.

### I. Risks, assumptions, and technical unknowns

#### I1. Known risks

- More modules increase leak risk unless one root owns every handle/thread/process and QA asserts none remain
  after reset/disable.
- External I/O, high-rate serialization, model inference or flush can shift frame/event timing if it enters
  Kit; bounded queues and measurements are mandatory.
- Python plugins are executable code, not sandboxed by schemas. Run approved plugins only; isolate unsafe/
  native code with least privilege.
- Queue/drop/retry/reconnect policy can change exposure. It must be explicit, validated, hashed and logged,
  never an invisible adapter default.
- Clock correction can create false precision. Preserve raw stamps, mapping revision/method, delay/jitter and
  uncertainty; researcher sets tolerance.
- Cloud AI can disclose data, vary or fail slowly. Require context allowlist, approved privacy/consent,
  deadlines, provenance and replay.
- Native SDK/ROS/LSL may conflict with Kit 110.2 CPython 3.12/DLLs. No runtime online install during sessions;
  prefer pinned offline sidecars/bundles.
- Shared storage or multiple writers defeat scan-then-create checks; reserve runs exclusively.
- Storage growth, biometric/PII encryption/retention/backup require a lab data-management plan.
- Splitting Kit extensions too early destabilizes dependency/order/package behavior; prove logical seams first.

#### I2. Bounded spikes and decision gates

1. **Kit/PhysX phase:** on validated Kit `110.2.0+feature.342835.698af100.gl`, measure ordering/`dt` for app
   update, timeline, Physics step, USD output and stage events; select one authoritative hook without altering
   v0.8. Include load, pause/stop/reopen, low/high FPS and callback release.
2. **Dependency isolation:** test authenticated sidecar and candidate in-process imports for exact ROS 2
   Lyrical/Jazzy, liblsl/pylsl, serial/HID/vendor stack; record Python/native ABI, packaging and shutdown.
3. **Recorder throughput/recovery:** replay representative stream rates; measure CPU/frame impact, queue loss,
   flush, crash recovery and hashes before selecting Parquet/native/XDF details.
4. **Clock validation:** loopback/two-host host-monotonic, LSL, ROS and optional NTP/PTP; quantify offset/drift/
   jitter/uncertainty and jumps/wrap/reconnect. Researcher sets tolerances.
5. **USD portability:** relocate a study bundle; verify composition, units/up axis, stable prims and resolved-
   asset provenance.
6. **Plugin/deployment policy:** researcher/product owner chooses trusted-only vs third-party API, signing,
   distribution, supported Kit/OS/GPU matrix, licenses and compatibility period before public promises.
7. **Scientific policy:** randomization/counterbalancing, device loss/safe state, time tolerance/trigger, AI
   context/prompt/RAG/privacy/fallback, pseudonym/session policy and safety commands need explicit study approval.

These unknowns do not block the logical architecture; they block premature API/tolerance/device/support
commitments.

### J. Phased implementation roadmap

1. **Foundation:** TASK-0003 below: contracts/schemas and deterministic bundle resolution, no runtime wire-up.
2. **Runtime boundary:** composition/application service and UI repositories around current behavior, with
   unchanged algorithms/order/outputs/paths/package identity.
3. **Scientific record:** immutable arm plan, corrected snapshots, run manifest/journal, raw/derived separation
   and recovery while preserving legacy exports.
4. **Device/time:** simulated adapters first, transport SPI, clock registry, queues and sidecar supervisor;
   finish spikes before hardware.
5. **First device vertical:** one researcher-selected input/output with calibration/loss/time policy, simulator
   and replay provider, and lab acceptance.
6. **AI/embodiment:** async proposal broker, context allowlist, provenance/replay; migrate fixed behavior first,
   then one approved provider/modality.
7. **Study builder:** schema-driven assembly, preflight, approved assignment policy and headless runner after
   services stabilize.
8. **Productization:** extension/app lock, offline dependencies, lab diagnostics, clean-machine matrix,
   upgrades/rollback, SBOM/licenses and public API policy.

Every step retains Research -> Orchestrator approval -> Implementation -> TASK-0001-based independent QA ->
researcher acceptance. No roadmap item is implicitly authorized by approval of this document.

### K. Recommended TASK-0003

**Title:** Versioned study-bundle contracts and deterministic resolved-trial-plan validator.

**Narrow scope:** add a pure-Python Omniverse-independent contracts/schema package containing
`StudyDefinition_v1`, source-preserving wrappers for `llm_pda_scenario_v2` and `llm_pda_condition_v1`,
plugin/capability requirements, `ResolvedTrialPlan_v1`, canonical JSON/SHA-256 rules, explicit validation/
migration reports, a minimal example Study referencing current M8 content, exhaustive legacy/contract
fixtures, and a CLI validator that writes a resolved plan only to a caller-selected new path.

**Non-goals:** no `ScenarioManager`/UI wiring; no changes to normalization, runtime, logger, scene, paths, HMI,
devices, AI, package semantics, participant data, assignment/randomization or scientific behavior. Do not fix
the logger defect in this contract-only task; route it to the recorder phase.

**Exit criteria:** identical deterministic digest over repeated runs and relocated bundles; all current
scenario/condition fixtures validate with v0.8 semantics; malformed/unknown-major/cyclic/missing references
fail clearly without partial output; source bytes remain unchanged; compatibility tests and all four release-
blocking commands pass; TASK-0001 real-Kit smoke/regression proves no runtime/package change.

This is the smallest high-leverage seam for all later modules with near-zero behavioral/scientific risk.

### Alternatives considered

- **Big-bang rewrite or default microservices:** rejected; it replaces validated behavior and multiplies
  clocks, failure modes, deployment burden and equivalence risk.
- **One growing `ScenarioManager` plus callbacks:** acceptable only as compatibility implementation; it cannot
  give ownership, isolation or contract-tested optional integrations.
- **Immediate many-extension split:** rejected initially; stabilize logical contracts before Kit dependency/
  enable/package risk.
- **Study behavior in USD/OmniGraph:** rejected. USD suits composed scene assets, not versioned scientific
  assignment/Condition semantics and participant data policy.
- **ROS 2 as universal internal bus:** rejected. It is a valuable adapter, but non-ROS labs should not inherit
  distro/RMW/QoS deployment, and ROS callbacks cannot become world authorities.
- **LSL as universal device/storage layer:** rejected. It excels at measurement streams/synchronization but is
  not a transactional command/ack, lifecycle, study or world-control API.
- **All adapters inside Kit Python:** rejected; verified pure Python may run in-process, but native/blocking/
  crash-prone code needs isolation.
- **Global untyped event bus:** rejected; facts benefit from events, but commands/scientific authority need
  narrow typed ports and causal records.
- **Immediate database/file-format replacement:** rejected; retain accepted exports, add a storage port, and
  choose high-rate formats from measured recovery/throughput while preserving useful vendor/XDF raw files.

### Affected modules/files

This task changes only this manifest. If approved, later tasks may wrap or affect all current modules, add
the packages/extensions/schemas/studies/tests/tools above, extend TASK-0001's probe/launcher rather than
bypass them, and evolve deterministic build tooling. Each later manifest must name exact files; this design
authorizes none.

### Technical sources / API and version assumptions

Repository inspection is v0.8.0. Validated environment: Windows 11, Kit
`110.2.0+feature.342835.698af100.gl`, Kit Python 3.12.13, app `llmpda.sim` 0.1.0. The repo does not record
exact OpenUSD, Omni Physics/PhysX SDK, ROS 2, liblsl/pylsl or third-party builds; future provenance must query
them. `latest` docs were reviewed 2026-09-09 and installed Kit 110.2 APIs must be verified before use.

- NVIDIA [Kit configuration](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/guide/configuring.html):
  settings, extension folders and app-specific configuration/data behavior.
- NVIDIA [Building a Kit app](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/guide/creating_kit_apps.html):
  `.kit` apps are dependency leaves; reproducible apps lock resolved dependency versions.
- NVIDIA [Kit ExtensionManager](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/omni.ext/omni.ext.ExtensionManager.html):
  discovery, enable/disable, version solving, extension paths/hooks and retained hook holders.
- NVIDIA [Kit tokens](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/guide/tokens.html):
  portable app/Kit/Python/platform/version/extension-root paths.
- NVIDIA [pip packages in kit-app-template](https://docs.omniverse.nvidia.com/kit/docs/kit-app-template/latest/docs/using_python_pip_packages.html)
  and [omni.kit.pipapi](https://docs.omniverse.nvidia.com/kit/docs/omni.kit.pipapi/110.1.3/Overview.html):
  dependency packages become app-wide, Python compatibility matters, and online runtime install is not
  recommended for production. Target: prebundle/pin or isolate; never opportunistic install in a session.
- NVIDIA [Carbonite IEventStream](https://docs.omniverse.nvidia.com/kit/docs/carbonite/latest/api/classcarb_1_1events_1_1IEventStream.html)
  and [Kit kernel events](https://docs.omniverse.nvidia.com/kit/docs/carbonite/latest/docs/Kernel/Events.html):
  retained subscriptions and ordering are available; recursive event operations are discouraged.
- NVIDIA [UsdContext](https://docs.omniverse.nvidia.com/kit/docs/omni.usd/latest/omni.usd/omni.usd.UsdContext.html),
  [overview](https://docs.omniverse.nvidia.com/kit/docs/omni.usd/latest/Overview.html), and
  [stage events](https://docs.omniverse.nvidia.com/kit/docs/omni.usd/latest/Events.html): async open/reopen/
  close and named lifecycle events exist; verify installed signatures and await completion.
- OpenUSD 26.08 [threading](https://openusd.org/release/api/_usd__page__multi_threading.html): concurrent reads
  are broadly supported but stage/layer mutation requires exclusive access. Workers do not mutate stage.
- OpenUSD 26.08 [composition introduction](https://openusd.org/release/intro.html),
  [layer references](https://openusd.org/release/tut_referencing_layers.html), and
  [asset resolution](https://openusd.org/release/api/ar_page_front.html): compose reusable scene assets and
  record logical/resolved identifiers and resolver context.
- NVIDIA [Omni Physics simulation control](https://docs.omniverse.nvidia.com/kit/docs/omni_physics/latest/dev_guide/simulation_control/simulation_control.html):
  physics-scene ownership, stage units/up axis, default USD output and manual-step behavior. Do not switch the
  validated timeline/USD-output path without a spike.
- NVIDIA [Omni Physics limitations](https://docs.omniverse.nvidia.com/kit/docs/omni_physics/latest/dev_guide/guides/current_limitations.html):
  mid-contact resume from serialized USD may be nondeterministic; replay should restart at initial state.
- NVIDIA [PhysxVehicleControllerAPI](https://docs.omniverse.nvidia.com/kit/docs/omni_usd_schema_physics/latest/physxschema/class_physx_schema_physx_vehicle_controller_a_p_i.html):
  current ego attributes are an adapter boundary; no replacement is proposed.
- ROS 2 [Lyrical Luth](https://docs.ros.org/en/kilted/Releases/Release-Lyrical-Luth.html) and
  [release schedule](https://docs.ros.org/en/kilted/The-ROS2-Project/Release-Schedule.html): Lyrical (May 2026)
  is current LTS to May 2031 as of design. Pin one distro/RMW per lab; do not assume cross-distro support.
- ROS 2 [QoS concepts](https://docs.ros.org/en/humble/Concepts/Intermediate/About-Quality-of-Service-Settings.html),
  [executors](https://docs.ros.org/en/rolling/Concepts/Intermediate/About-Executors.html), and
  [clock/time design](https://design.ros2.org/articles/clock_and_time.html): history/reliability/durability,
  deadlines/lifespan/liveliness, executor threads and ROS/system/steady clocks are material. QoS is from
  supported Humble and executor from Rolling; verify exact Lyrical APIs in the spike.
- Lab Streaming Layer 1.13 [time synchronization](https://labstreaminglayer.readthedocs.io/info/time_synchronization.html)
  and [project](https://github.com/sccn/labstreaminglayer): preserve stamps and offset history; post-hoc
  correction can use the whole run and XDF/LabRecorder is the reference route. No blanket sub-ms guarantee.
- IETF [TCP RFC 9293](https://www.rfc-editor.org/info/rfc9293), [UDP RFC 768](https://www.rfc-editor.org/info/rfc768),
  and [WebSocket RFC 6455](https://www.rfc-editor.org/info/rfc6455): reliable ordered bytes, minimal datagrams,
  and framed bidirectional messages respectively; application schema/bounds/identity/deadlines/security remain.
- pySerial 3.4 [API](https://pyserial.readthedocs.io/en/stable/pyserial_api.html) and
  [introduction](https://pyserial.readthedocs.io/en/stable/shortintro.html): finite read/write timeouts prevent
  unbounded read/shutdown. Actual version is deployment-controlled.
- IETF [NTPv4 RFC 5905](https://www.rfc-editor.org/info/rfc5905) and IEEE
  [1588-2019 PTP](https://standards.ieee.org/ieee/1588/6825/): record offset/delay/jitter/error evidence; a
  protocol name is not an accuracy result.
- Python 3.12 [asyncio queues](https://docs.python.org/3.12/library/asyncio-queue.html) and
  [time clocks](https://docs.python.org/3/library/time.html): bounded queues and monotonic integer nanoseconds
  support nonblocking consumers and duration without wall jumps/float loss; equivalent implementations may
  be used across threads/processes.
- [JSON Schema 2020-12](https://json-schema.org/draft/2020-12) for config contracts;
  [Apache Parquet](https://parquet.apache.org/docs/file-format/) as a candidate immutable typed stream chunk;
  W3C [PROV-O](https://www.w3.org/TR/prov-o/) as conceptual provenance guidance. TASK-0003 requires neither
  Parquet nor RDF.

### Required automated tests

- Preserve the four release-blocking commands and all current pure-Python tests.
- Contract: valid/invalid/unknown-major docs, namespace isolation, canonical digest stability, explicit
  migrations, source preservation/path relocation, cyclic/missing refs, and old v0.8 fixtures.
- Authority: reject Perception/device/UI/provider/plugin world/Condition/Scenario mutations and provider
  scope escape; HMI cannot choose Condition; logger records actual results.
- Lifecycle: idempotent start/reset/stop/shutdown, handle/thread/process disposal, epoch rejection, deadlines,
  cancellation and safe outputs.
- Determinism/property: same plan/seed/input trace produces identical scheduler/state/traffic/plan events;
  assess different frame partitions where invariance is claimed.
- Recorder: exclusive/concurrent reservation, no overwrite, partial write/disk full/recovery, checksums, full
  Condition snapshot, complete/reset/abort/shutdown, raw/derived split and legacy export.
- Simulated devices: fragmentation/corruption/duplicate/reorder/drop, overflow, stale time, wrap/jump/drift,
  loss/reconnect/wrong identity, calibration expiry, command ack/expiry/idempotency and bounded shutdown.
- AI: fixed/replay equivalence; unavailable/timeout/late/malformed/oversize response; scope escape, context
  allowlist/privacy, provenance, reset cancellation and no silent fallback.
- Plugin: duplicate/incompatible IDs, permissions, registry freeze, self-test/load failure, exception/sidecar
  crash/heartbeat/restart containment and no stale command replay.
- Packaging: deterministic artifact, manifest/SBOM/hash/licenses, Kit/Python/platform targets, no online
  install, config migration, plugin compatibility and rollback preservation.

### Required Omniverse/runtime and deployment tests

Extend TASK-0001, never replace it. Tiers remain offline -> minimal real-Kit smoke -> full runtime/task ->
edge/adversarial, with exact repository/plugin provenance, logs, structured evidence, natural exit and stage
close.

- Baseline A/B: same Scenario with fixed-warning and no-warning Condition; identical world/TOR, expected HMI.
- Stable prims, PhysX ego, kinematic traffic, read-only perception, event/TOR timing, actual HMI, complete/
  reset/abort logs, deterministic reset and repeated enable/disable.
- Measure update/physics phase, frame time, queue budget and event timestamps under low/high load, zero and
  simulated high-rate devices, delayed provider and slow storage.
- Device: required/optional absence per explicit plan, calibrate/start, loss/overflow/reconnect/new epoch,
  wrong identity, command ack/failure and reset/shutdown safe state. Each supported real device needs lab QA.
- Clock: pause/resume/reset, wall adjustment, ROS time jump where relevant, remote LSL offset/drift, wrap,
  uncertainty threshold and hardware marker when required.
- Provider/HMI: unavailable/timeout/late/reset-during-request/output/backend failure, authorization/provenance,
  no Kit stall and actual outcome.
- Data: forced abort, shutdown, safe test-store process interruption/disk full, recovery/finalization,
  concurrent collision, inventory/hash and replay comparison.
- Deployment: clean lab users/machines/paths, offline install, version solution, assets/config/secrets, upgrade,
  migration, rollback and redacted support bundle.

### Edge cases

- Stage absent/wrong/reopened/changed while armed; missing stable prim; units/up axis or asset mismatch.
- Repeated start; reset before/during run, TOR, HMI, provider or command; abort during finalization; shutdown
  with blocked workers; old-epoch arrivals.
- Zero/negative/huge/NaN/infinite/malformed time/rate/intensity/config; duplicate IDs; unknown major versions.
- Same-time sources, out-of-order sequences, backward jump/wrap/drift, stale mapping, excess uncertainty,
  lost anchors and wall-clock change.
- Queue empty/full, corrupt/partial/oversize frames, UDP duplicate/reorder/loss, TCP half-open, WebSocket
  fragmentation/control, serial unplug, USB hotplug, ROS QoS/liveliness mismatch, LSL restart/duplicate ID.
- Provider late after reset, malformed/unauthorized output, missing modality, identity mismatch, retry duplicate,
  sidecar crash, duplicate plugin or incompatible dependency.
- HMI backend reject/fail/no ack, tactile disconnect mid-pattern, outputs cleared on reset/abort/shutdown.
- Unsafe/empty IDs, relocated/long/read-only paths, two writers, run-ID collision, disk full, partial manifest,
  corrupt hash, repeated recovery, sensitive diagnostic content.
- Legacy M7 `hmi`, scenario without events, current custom Condition modality/extensions, fixed provider, and
  no optional plugins/devices retain accepted semantics.

### Unresolved researcher-controlled decisions

Architecture review/roadmap approval; any baseline break; study/assignment/DV/safety semantics; deployment
matrix; first device/transport/provider; loss/calibration/time-accuracy policy; AI prompts/RAG/context/privacy/
fallback; participant/session/retention policy; public API/plugin support/signing/licensing; and exact TASK-0003
authorization all remain with the researcher. None is required to review this logical design.


### Research handoff

`RECOMMEND_DESIGN_REVIEW`

## 8. Orchestrator design decision

**Decision:** APPROVED FOR RESEARCHER REVIEW
**Approved design revision:** R1 with Orchestrator clarifications below
**Acceptance criteria frozen:** YES

Notes:

The proposal satisfies AC-1 through AC-15 and is approved for researcher review. It covers all requested
A-K deliverables, preserves the validated v0.8.0 authorities, extends rather than bypasses TASK-0001 QA,
and uses an incremental compatibility-facade migration instead of a behavior-changing rewrite.

The following interpretations are mandatory if the researcher approves the direction:

1. Separate relocation-stable content identity from run identity. A canonical bundle/definition digest
   covers logical bundle-relative references and content; a per-run plan/manifest records assignment,
   `run_id`, lab-local resolved paths, environment, and their own digests. Absolute paths and a digest's own
   value must not make the claimed relocation/repeatability digest unstable or self-referential.
2. Determinism claims must name their domain. Pure resolution/scheduling contracts may require exact output;
   PhysX, device, network, AI, and cross-machine results require measured equivalence criteria, tolerances,
   platform provenance, and explicit uncertainty rather than an unsupported bitwise guarantee.
3. The plugin default is trusted, explicitly allowlisted code. Public third-party execution, signing,
   marketplace compatibility, safety-relevant device commands, and remote listeners remain separate
   researcher/product decisions.
4. The current Condition-snapshot logger defect is recorded as an existing v0.8.0 provenance gap. It is not
   repaired by this design task or by the recommended contract-only TASK-0003.
5. Roadmap approval does not authorize a phase. Every implementation phase requires its own task manifest,
   design approval, independent tiered QA, and researcher acceptance.

No production code, tests, runtime configuration, scene, scientific behavior, participant-data handling, or
deployment environment changed. Implementation remains prohibited until the researcher explicitly approves
the target architecture and separately authorizes a bounded implementation task.

## 9. Implementation record

**Implementation Agent status:** NOT_INVOKED

### Files changed

- None. Architecture/design task only.

### Implementation summary

Not started and not authorized.

### Tests added/updated

- None.

### Commands executed

- None.

### Deviations / blockers

None.

### Implementation handoff

`READY_FOR_QA: NO`

## 10. QA record

**QA Agent status:** NOT_INVOKED
**QA cycle:** 0
**Overall verdict:** NOT_APPLICABLE_PENDING_IMPLEMENTATION

### Automated/offline validation

- Not applicable to the design-only stage.

### Omniverse/runtime environment

- application/build: not launched
- scene: `scenes/highway_v4_physics.usda` not launched
- runtime test status: `NOT_EXECUTED`

### Regression tests

- Not applicable.

### Feature tests

- Not applicable.

### Edge/adversarial tests

- Not applicable.

### Evidence/logs

- No runtime QA evidence will be generated during this architecture-only stage.

### Failure details

None.

### Failure classification recommendation

`NONE`

## 11. Orchestrator routing decision

**Route:** AWAITING RESEARCHER ARCHITECTURE DECISION

**QA-triggered repair/retry cycles used:** 0 / 3

**Retry circuit breaker:** OPEN

Reason/evidence:

Research and Orchestrator design review are complete. This is not a QA-triggered repair cycle. Stop before
Implementation and await the researcher's architecture decision.

## 12. Researcher handoff

**Ready for researcher:** YES

Release-candidate artifact:

Not applicable; architecture proposal only.

Manual acceptance steps:

1. Review the Orchestrator-approved target architecture and phased roadmap.
2. Approve, reject, or request revisions.
3. Separately authorize TASK-0003 implementation scope if desired.

## 13. Researcher decision

`PENDING`

Notes:

No implementation may begin from this task until the researcher explicitly approves the architecture.
