# TASK-0035 - XR Task 8 Quest HTTPS reachability

**Status:** BLOCKED  
**Created:** 2026-10-13  
**Owner:** Orchestrator  
**Baseline version:** Task34 installed candidate; previous XR evidence retained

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

**pre_qa_schema:** `llm_pda_pre_qa_v1`  
**pre_qa_obligations_frozen:** NO  
**pre_qa_freeze_authority:** Orchestrator; pending concrete repair design  
**pre_qa_task_revision:** research-r2  
**pre_qa_source_commit:** d7d791fe50f9b467a613b9a10db7fc0705ad678c  
**pre_qa_researcher_approval_reference:** Additional cycle authorized for Quest unreachable; later paused for campus IT.  
**pre_qa_obligation_digest:** PENDING

No implementation or QA delegation is permitted until the applicable obligations are frozen
and the Orchestrator's independently supplied anchor/digest yields PRE_QA_READY.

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

## 10. QA record

**QA Agent status:** NOT_DISPATCHED  
**QA cycle:** 0  
**Overall verdict:** PENDING

Read-only network probes are investigation, not independent QA. No native application was
launched/stopped in this cycle. Physical Quest trusted page success is NOT_EXECUTED.
No new automated suite/rebuild is warranted absent production changes. Historical Task34
checks are preserved and are not substituted for this task's new remote-ingress acceptance.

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
