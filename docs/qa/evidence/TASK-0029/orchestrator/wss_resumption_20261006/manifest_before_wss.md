# TASK-0029 - XR Integration Task 4: protocol and Omniverse gateway

**Status:** HUMAN_REVIEW_REQUIRED  
**Created:** 2026-10-06  
**Owner:** Orchestrator  
**Baseline version:** v0.8.0; accepted XR integration `d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb`

## 1. Researcher request

This is XR Integration Task 4, not main-project Task 4. Preserve all XR Task 3 evidence, QA reports, acceptance results, runtime notes, and branch history without modification or reinterpretation. Create `codex/xr-task-04-protocol-gateway` from the latest accepted `xr-integration`, never main. Do not merge before manual acceptance.

Build a secure, versioned XR/WebXR-to-Omniverse communication boundary using the existing XR application and simulator architecture. Separate protocol/transport from business logic. Bound the envelope with protocol version, message type, client/session ID, request ID where needed, increasing sequence, bounded payload, and optional timestamp. Support hello/connect, simulator status, scenario/demo catalog, scenario selection, START, RESET, ABORT, and command result/error. No research gaze transport. Explicitly allowlist versions/types/commands, reject malformed/oversized input, and forbid arbitrary Python, method names, filesystem paths, or USD paths. Use the supported existing XR/WebRTC/Kit application-data mechanism. Validate before a narrow internal API; raw network input must never manipulate USD or invoke ScenarioManager. Prevent duplicate subscriptions across reconnect. Add focused validation/bounds/invalid-input/sequencing/reconnect tests. Run implementation, initial independent QA, up to three automatic repair cycles, ending PASS or HUMAN_REVIEW_REQUIRED; initial QA counts zero. On PASS report changed files/tests, commit/push Task 4 branch, stop for manual acceptance. On terminal FAIL stop/report. Never merge without acceptance.

## 2. Purpose / user value

Provide a bounded frontend command boundary while Omniverse retains authoritative lifecycle, scientific behavior, and actual command outcomes.

## 3. Classification and scope

**task_class:** `CLASS_C`  
**classification_rationale:** New network command and versioned schema boundary reaches existing simulator lifecycle; requires deeper security/lifecycle review and native QA.  
**allow_list_pattern_id:** `N/A`  
**allow_list_pattern_version:** `N/A`  
**affected_domains:** Additive XR protocol, transport adapter, narrow host lifecycle facade, focused tests, documentation, Task 4 evidence.  
**protected_domains:** XR Task 3 and Task 2 source/evidence/history; governance; USD/physics/traffic/perception/Scenario/Condition/TOR/HMI/LLM/logger semantics and participant data; desktop usability.  
**expected_file_scope:** PENDING Research; new XR gateway extension/protocol tests/docs and minimal XR-only application wiring. Existing streaming code is discovery input only until accepted baseline is resolved.  
**known_pattern_reused:** None

### In scope

- Strict versioned protocol, bounded transport handoff, validated allowlisted host commands and authoritative responses.
- Connection/session/sequence ownership, replay rejection, reset/reconnect invalidation, bounded work, cleanup.
- Native application-data validation with applicable regression and adversarial tests.

### Out of scope

- Research gaze, participant UI wording, independent trial lifecycle, arbitrary remote code/paths/methods, scientific changes.
- Reopening/reinterpreting Task 2 or Task 3, changing governance/vendor code/global runtime settings, merging/tagging before acceptance.

## 4. Protected baseline behavior

- Reuse StudyService / PlatformRuntime lifecycle and its existing preparation/readiness/authority gates.
- Preserve source USD, real PhysX ego, deterministic kinematic traffic, read-only perception, existing Condition/HMI/decision/logging semantics.
- Preserve all pre-existing dirty/untracked work. Never stage unrelated files.
- Preserve XR Task 3 evidence and branch refs. New evidence lives only under `docs/qa/evidence/TASK-0029/`.

## 5. Researcher-controlled decisions

Baseline decision required: fetched `origin/xr-integration` and local `xr-integration` both resolve to `663bc46017d6ddff83acb283a8615e2e9c90b546` (accepted Task 1). Current `codex/xr-task-03-meta-xr-simulator` is `1afcf11559b4b8cf8c8ec78ba8fbfc93e5a23e83`, with Task 3 QA_PASSED but pending manual acceptance. Task 4 must not implicitly accept/merge Task 3 or branch from it. Orchestrator asked the researcher whether to wait for accepted integration or explicitly use current accepted Task 1 baseline. Read-only research may proceed; branch creation/implementation remain pending.

## 6. Acceptance criteria

- [ ] AC-1 Correct Task 4 branch descends from researcher-confirmed accepted xr-integration, no main baseline or unauthorized merge.
- [ ] AC-2 All earlier XR evidence/source/history and unrelated changes preserved exactly.
- [ ] AC-3 Strict allowlisted envelope supports required messages with bounded bytes/payload/types/IDs/sequence and optional timestamp.
- [ ] AC-4 Unknown versions/types/commands, malformed/oversized/replayed/stale/unauthorized inputs reject before any host mutation.
- [ ] AC-5 Supported XR/WebRTC/Kit application-data adapter verified against actual installed/runtime API, separated from simulator logic.
- [ ] AC-6 Narrow validated host API reuses StudyService/PlatformRuntime; no raw network USD/ScenarioManager, dynamic method/code/path dispatch.
- [ ] AC-7 Connect/disconnect/reconnect/reset/shutdown release or invalidate owned state without duplicate subscriptions or stale commands; work/queues bounded.
- [ ] AC-8 Required focused unit tests and four normal repository validation/build commands pass.
- [ ] AC-9 Independent native/runtime QA executes applicable lifecycle/transport/adversarial/regression requirements and issues PASS.
- [ ] AC-10 On PASS commit/push only scoped Task 4 artifacts; stop for manual acceptance, no merge/tag. Initial QA counts zero; maximum three repair cycles, preserve all failures.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`  
**pre_qa_obligations_frozen:** NO  
**pre_qa_freeze_authority:** Orchestrator; pending baseline and Research design review  
**pre_qa_task_revision:** PENDING  
**pre_qa_source_commit:** PENDING accepted baseline resolution  
**pre_qa_researcher_approval_reference:** 2026-10-06 XR Integration Task 4 request  
**pre_qa_obligation_digest:** PENDING

Approved read-only anchor path and independently supplied canonical SHA-256: PENDING before Implementation.

```json
{"schema":"llm_pda_pre_qa_v1","task_id":"TASK-0029","obligations":[]}
```

## 7. Research / Solution Design

**Research Agent status:** COMPLETE; preimplementation transport/API blocker

Design and sources: [Research design r1](../../qa/evidence/TASK-0029/research/design-r1.md). Installed read-only API/hash evidence: [observations r1](../../qa/evidence/TASK-0029/research/installed-api-observations-r1.json), SHA-256 `74135d320203f9843b8166837d0e6a936b1f3e8bbcccd835a5f5ace2a4881e55`.

The supported installed route has CloudXR opaque RX and the NVIDIA-documented `omni.kit.cloudxr.send_message` TX relay. Client 6.1 uses `availableMessageChannels`, `sendServerMessage(Uint8Array)`, and `receiveMessage()`. The accepted Kit110.3 graph pins OpenXR/XRCore109.1.0 and CloudXR extension6.0.8; exact round-trip execution remains unverified. Preserve those apps/provenance/launchers and all Task2/3 source/evidence unchanged. Task2 client declarations were read-only discovery and are not an approved Task4 dependency.

**Decisive blocker:** Native CloudXR converts client-selected outer `type` directly to a global Kit bus event before gateway validation. A namespaced listener, HMAC or paired client cannot enforce the requested whole-message allowlist or prevent bypass through another event name. No supported installed public Python raw receive/custom UUID ownership API or pre-dispatch type filter was found in the inspected declarations/settings/wrappers/public tokens. The raw SDK opaque API is documented, but its safe Kit integration/exclusion of the default relay is not established. `livestream.messaging` is absent from the pinned graphs and its outbound registration does not solve inbound global dispatch.

The primary opaque-channel documentation specifies1000 bytes/message; candidate protocol uses900 total UTF-8 bytes, no fragmentation, payload256 bytes, depth3, bounded/paginated catalog, queues32/32, at most one mutation plus four reads/update, rate16/s burst8 and2-second dispatch TTL. These proposed limits remain design-review inputs. Installed native byte enforcement/backlog remains unverified; own queue bounds do not bound preceding native parsing/dispatch work.

Conditional design: pure strict version1 envelope plus separate admitted transport/session/dispatcher/host facade; hello/status/catalog/selection/START/RESET/ABORT/result/error, safe bounded IDs, request correlation, strictly increasing sequences, explicit permissions and actual host results. Fresh host sessions/generations and authoritative host revisions invalidate old work after reset/abort/reprepare/stage change/reconnect. Bind only the existing local StudyService and approved host-owned catalog/context; never create another manager/logger, dispatch remote method names, accept paths/code/gaze, or invent trial authority. Existing shared service is privately editor-owned, so supported explicit local composition also needs verification.

Conditional file list, exact focused test names, installed scope, lifecycle behavior, alternatives and native QA cases are in design r1. New gateway/client/docs/tests only after transport isolation and Orchestrator approval; no disabled placeholder or unsafe bus feature recommended. Required native tests include forbidden outer-event pre-dispatch rejection, raw byte/flood bounds, actual SDK-host-SDK round trip, unauthorized second client, deterministic lifecycle, external/local reset staleness, three reconnect/re-enable cycles and applicable baseline regression. Kit-bus injection cannot replace the actual network route.

Smallest unblock: obtain a vendor-supported isolated custom channel or pre-dispatch filter that excludes unauthorized global relay and verifies native payload/backlog limits. A dedicated authenticated encrypted bounded application-data endpoint with the same narrow existing-service facade is a concrete alternative scope for explicit researcher approval. Research did not contact NVIDIA, change production/tests, launch runtime or issue a QA verdict. Initial QA and repair cycles remain unexecuted.

**Research handoff:** BLOCKED_TECHNICAL_UNCERTAINTY

### Research continuation r2: owner requires CloudXR isolation

**Research continuation status:** COMPLETE; BLOCKED_TECHNICAL_UNCERTAINTY for the complete pinned isolation contract. [Report r2](../../qa/evidence/TASK-0029/research/isolation-r2/report.md), [installed observations r2](../../qa/evidence/TASK-0029/research/isolation-r2/installed-api-observations.json), and [NVIDIA support question draft](../../qa/evidence/TASK-0029/research/isolation-r2/nvidia-support-question.md). R1 files and findings are preserved as historical evidence.

**Correction/narrowing of r1:** Installed public `openxr_wrapper.py` explicitly exports borrowed instance/session/space handles, `get_instance_proc_addr_function()` and extension registration callbacks, and documents public OpenXR/ctypes interoperation. `IOpenXRExtension.h`, `IOpenXRComponentBase.h`, and `IOpenXRComponent.h` provide public C++ registry/instance/proc/system/lifecycle seams. R1's assertion that no public Kit Python API was found to obtain the handles was incorrect; absent direct raw-channel convenience wrappers does not imply absent public interop. Documented public handles and public extension calls are viable candidates, not guessed/private mechanisms.

Official NVIDIA raw-channel implementation at immutable commit `1860d7407539c9c549e21fe4ed472dea730a51c6` resolves the six NV functions and public `xrGetSystem`, creates a custom UUID and receives raw bytes. In-memory source SHA-256 `46c8d889cfc4ce89d0ee7f7b7cd84975ebddb86448d45309593cc6aff975078c`; no vendor source/binary copied. Current repository redirects from IsaacTeleop to IsaacCapture. Report distinguishes this example proof from support in the installed Kit110.3/OpenXR109.1/CloudXR6.0.8 stack and JS6.1 route.

**Remaining blocker:** No complete supported installed contract was established for excluding the default/legacy JSON-to-global-Kit-event relay while operating an app-owned dedicated UUID. `/xr/openxr/preferNVOpaqueDataChannel=false` is a preference, not a demonstrated relay disable. Public C++ `getAvailableComponents()` enumeration can reveal registered component IDs through an ordinary SDK extension, but was not executed, and names alone cannot prove relay ownership or safe exclusion. No relay ID is guessed or vendor object unregistered. Bounded receive/dequeue/oversize/native backlog/thread/handle-loss/shutdown/peer contracts also need exact-version qualification. This is not a claim that no CloudXR mechanism exists globally.

Retain mandatory WebXR -> dedicated CloudXR/OpenXR channel -> bounded raw bytes -> authentication/strict validation -> narrow gateway -> same existing StudyService/PlatformRuntime. Proposed r1 envelopes/messages/session/reset/reconnect limits remain candidate design only;900 total bytes includes authentication framing and no fragmentation. New additive SDK component or documented typed Python adapter requires Root review of actual public header/build/lifecycle and relay-control contracts. Accepted Task3 apps/provenance/source remain immutable; Task2 remains unaccepted and is not a dependency. R1's separate endpoint/security-relaxation alternatives are superseded and prohibited by the resumed CloudXR-only instruction.

Support draft supplies the exact matrix, canonical setting paths, missing contract checklist, immutable sources, non-executed sentinel reproduction and required native acceptance plan. Research prepared content only and did not send/upload, launch native runtime, load DLLs, compile plugins, modify production/tests, or execute QA. Initial QA and repairs remain NOT_EXECUTED, counter0/3. Root decides implementation gate and final workflow routing.

## 8. Orchestrator design decision

**Decision:** Transport design cannot be approved under current supported API/security facts.  
**Approved design revision:** N/A; conditional Research r1 only  
**Acceptance criteria frozen:** NO

Accepted baseline was resolved in section14. Research r1 is a conditional protocol/design plan, not an approved secure transport. No implementation is dispatched.

## 9. Implementation record

**Implementation Agent status:** PENDING  
**Files changed:** None in production. Task 4 manifest/evidence only.  
**Tests added/updated:** None yet.  
**Commands executed:** Read-only repository/doc/ref inspection; `git fetch origin xr-integration` succeeded after filesystem elevation. Remote remains 663bc46.  
**Deviations / blockers:** Baseline resolved. Installed native bridge dispatches client-selected global Kit event types before gateway validation; no verified supported pre-dispatch isolation/raw receive ownership was found. See section15.  
**Implementation handoff:** READY_FOR_QA: NO

## 10. QA record

**QA Agent status:** PENDING  
**QA cycle:** 0  
**Overall verdict:** PENDING

Offline/native/feature/adversarial validation: NOT_EXECUTED; no QA verdict is implied by preflight. No Omniverse launch performed.

Evidence: `docs/qa/evidence/TASK-0029/` (new Task 4 records only).

## 11. Orchestrator routing decision

**Route:** Stop before Implementation for supported transport/security prerequisite; HUMAN_REVIEW_REQUIRED. No QA-triggered repair dispatched.  
**QA-triggered repair/retry cycles used:** 0 / 3  
**Retry circuit breaker:** OPEN

Initial QA does not count. Freeze Pre-QA before implementation, run before every relevant QA delegation. At third repair QA FAIL set HUMAN_REVIEW_REQUIRED and stop automatically.

## 12. Researcher handoff

**Ready for researcher:** NO

No release candidate. Manual acceptance steps pending actual implementation and independent PASS.

## 13. Researcher decision

Task3 expressly USER_ACCEPTED and integrated per section14. Task2 acceptance withdrawn before modification. Task4 decision pending; no Task4 acceptance or merge authorized.

## 14. Orchestrator: accepted baseline resolved

Researcher manually accepted Task3 and authorized saving/integrating it first. Existing Task3 QA/source commit1afcf11 plus acceptance-only commitd46d3e4 is fast-forwarded into xr-integration and pushed. Working branch codex/xr-task-04-protocol-gateway descends fromd46d3e4. Task1 acceptance was already recorded. Researcher briefly offered Task2 acceptance, then explicitly withdrew it ("no dont accept 2 than") before any Task2 edit/staging/integration. Task2 remains BLOCKED/unaccepted with prior CloudXR failures; no Task2 repair is authorized. Task2 preflight snapshot is preservation only.

New accepted_baseline_preservation.json verifies3371 prior Task3 evidence files unchanged and876 Task2 evidence/manifest files unchanged. Task3 manifest prior bytes differ only by current status and appended explicit acceptance, with exact original saved. Main and prior Task2 branch unchanged. No Task4 implementation or native QA occurred during this administrative integration. Earlier pending baseline paragraphs are historical and superseded by this resolution.

## 15. Orchestrator: preimplementation API/security blocker; stop

Research r1 (`docs/qa/evidence/TASK-0029/research/design-r1.md`) returns BLOCKED_TECHNICAL_UNCERTAINTY. Root independently checked NVIDIA's versioned Spatial Event System documentation: client outer type is translated by the native OpenXR plugin into a Kit event before custom handlers run; the handler lacks originating-client distinction. Installed declarations/settings examined by Research provide no verified pre-dispatch allowlist or isolated raw receive ownership that excludes the default global relay. A fixed gateway event subscription validates its own messages but does not reject client-selected events routed around it. Native custom data support and an outgoing send event alone do not establish this security boundary. No exploit or actual native round trip was executed in this research stage.

The conditional report defines proposed exact envelopes/messages/limits, authorization/session/replay/reset ownership, narrow existing-service facade, file scope, focused unit tests and required native QA. None is implemented or approved as a complete solution. A disabled placeholder, client-only filtering, global event suppression, private native handles or vendor patch is not an authorized substitute. Existing pinned Task3 application/provenance and shared StudyService ownership remain protected.

State RESEARCHING -> DESIGN_REVIEW -> HUMAN_REVIEW_REQUIRED for this preimplementation technical/security conflict. This is not an independent QA FAIL and not an exhausted repair breaker. Implementation, frozen Pre-QA, initial QA, runtime QA and automatic repairs are NOT_EXECUTED; counter0/3 and prior unrelated task histories remain unchanged. No task4 commit/push/merge or tag. Stop under the researcher instruction to report failure rather than silently weakening the secure boundary.

Smallest unblock: a supported isolated/filtered native application-data receive route with enforced payload/backlog limits and exclusion of arbitrary global dispatch; alternatively, explicit researcher authorization for a separate authenticated bounded transport/integration scope. No support message/upload, vendor change, runtime replacement or Task2 repair is authorized or performed.

Task3 acceptance-only commitd46d3e4 and original source/QA commit1afcf11 are saved on origin/xr-integration. Task4 branch codex/xr-task-04-protocol-gateway exists at accepted baselined46d3e4. Task2 remains unaccepted/stopped. Task4 changes consist only of its manifest, research report/evidence and preservation records; no production/test edits.

## 16. Orchestrator: owner resumes supported CloudXR isolation research

On 2026-10-06 the researcher explicitly directs retaining CloudXR and obtaining a supported isolated receive path before any client-selected global Kit event dispatch. Prioritize XR_NV_opaque_data_channel, public dedicated UUID ownership, bounded raw receive callbacks, pre-dispatch filtering/allowlisting and supported exclusion of the default global relay. The mandatory path is WebXR -> dedicated CloudXR/OpenXR channel -> bounded raw bytes -> validation/authentication -> narrow gateway -> existing StudyService/PlatformRuntime. No unvalidated client-selected event name may reach the global bus.

Separate transport, weakened security, patched NVIDIA DLLs, guessed/private handles or ABI/vtable hacks, governance/USD/physics/scientific or accepted-task changes remain prohibited. A documented public API is evaluated on its actual support/ownership contract rather than excluded merely because it uses C/C++ or exposes a handle. No production design is approved yet.

State HUMAN_REVIEW_REQUIRED -> RESEARCHING under this explicit instruction. Research checks additional installed public headers/components/settings and primary NVIDIA documentation. If a supported complete isolation mechanism is found, Root reviews the smallest integration, freezes Pre-QA, then dispatches Implementation and independent QA. Native QA must prove forbidden outer events never reach a sentinel Kit listener before validation. If unsupported/unestablished in the installed stack, stop at HUMAN_REVIEW_REQUIRED and prepare the exact NVIDIA support question/package. Preparing the package does not authorize transmitting it. No separate transport is a fallback.

Prior r1 research/stop records remain immutable. Snapshot under orchestrator/isolation_resumption_20261006 records prior Task4 files/manifest/refs/status. This is preimplementation technical research, not a QA-triggered repair: initialQA NOT_EXECUTED, repair counter0/3 unchanged. Task2 remains unaccepted; accepted Task3/integration/main are unchanged.

## 17. Orchestrator: supported-API investigation result and NVIDIA package

Research r2 establishes public Kit interoperability candidates that the initial search missed: documented borrowed instance/session/space handles, the public procedure resolver and extension callbacks, and C++ component initialization with instance/system/procedure/lifecycle interfaces. NVIDIA's pinned public sample demonstrates dedicated UUID raw receive through the NV extension. The earlier broad assertion that public handle access was absent is corrected by this additive record and section7 continuation; prior r1 evidence is preserved verbatim.

The complete required security mechanism remains unestablished in the inspected installed stack. A dedicated UUID does not exclude the default or legacy JSON-to-global-Kit-event relay. Neither the preference setting nor public component enumeration provides a documented exact relay identity, exclusion guarantee, or safe pre-dispatch filter. No speculative setting, component removal, private handle, ABI hack or DLL patch was attempted. This is a bounded research finding, not a claim that no supported NVIDIA mechanism can exist. Exact installed receive/backlog/thread/shutdown and peer-binding contracts also require clarification.

State RESEARCHING -> DESIGN_REVIEW -> HUMAN_REVIEW_REQUIRED. No production design is approved and no implementation is delegated. Frozen Pre-QA, initial QA, native sentinel validation and repairs are NOT_EXECUTED; repair counter remains0/3. No QA PASS/FAIL is inferred from this research stop. Normal implementation and independent QA remain required if the supported contract is obtained. No Task4 commit/push/merge/tag is performed without the requested PASS gate.

Prepared package: `docs/qa/evidence/TASK-0029/support/nvidia-cloudxr-receive-isolation-20261006/` and adjacent ZIP. It contains the exact NVIDIA support question, sanitized pinned-version/API metadata, primary-source references, and a NOT_EXECUTED native sentinel plan covering dedicated/default/legacy channels, unauthorized peers, malformed/oversized messages, replay, bounded work and reconnect/shutdown. Receipt/rejection evidence and positive controls prevent silent packet loss or a disabled listener from being counted as successful isolation. SHA256SUMS.json and the separate packaging receipt record integrity. Package preparation does not transmit anything; no external message/upload occurred.

The owner-authorized next step is obtaining NVIDIA's exact supported receive/isolation contract, followed by the smallest approved CloudXR integration and frozen Pre-QA/independent QA. Separate transports remain prohibited. Existing accepted Task1/Task3 baseline and evidence, unaccepted Task2 history, governance, USD/physics/scientific behavior and main are protected. Current preservation verification is recorded separately under `orchestrator/isolation_resumption_20261006/` without editing prior checks.
