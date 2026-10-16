# XR Integration Task 5 review candidate

Independent Omniverse QA **PASS**, repair cycle 2 of 3. Initial QA counted zero. This is TASK-0030 / XR Integration Task 5, awaiting researcher acceptance; it is not a validated release or an authorization to merge.

Branch: `codex/xr-task-05-status-scenario-selection`, based on accepted `xr-integration` commit `3d071404066b6849c418d2b956b7f9f753851a9f`. Task4 acceptance and previous history/evidence remain preserved. Task2 remains unaccepted. Source commit/push identity is recorded in Git; no Task5 merge or release tag is permitted before manual acceptance.

## Architecture and changed files

CloudXR remains the XR media transport. Application control uses authenticated TLS/WSS, a lifetime-pinned version2 participant protocol, bounded validation, and the existing transport-agnostic gateway. One owned Kit post-update subscription captures participant observations and routes allowlisted IDs through the editor-owned StudyService/PlatformRuntime and existing preparation/loading. No simulator lifecycle, service owner, research policy, USD or physics behavior is added.

The immutable participant view contains only connected/scenarioLoaded/ready/running/completed/aborted/startAllowed/resetAllowed, a stable selected_id and safe reason. Catalog entries contain approved stable IDs/labels and optional bounded descriptions. Exact v2 success/error shapes exclude researcher configuration, raw service state, paths, identities, secrets and exception text. Legacy v1 remains available with unchanged defaults/shapes. Repeat selection deliberately prepares once again and invalidates prior warning; partial load failure clears binding without rollback. LIVE_EXTERNAL v2 START remains conservatively denied.

Exact 19 changed source files and hashes: [Implementation checkpoint](../implementation/checkpoint-after-02.json) and [file table](../implementation/report.md). They comprise seven gateway modules, three client modules, the participant JS suite, credential helper/participant launcher, participant guide and five focused Python suites. One additional Git metadata change appends narrowly scoped .gitattributes rules to preserve these exact source/checkpoint/evidence bytes; previous rules remain unchanged. Remaining changes are this task's manifest and evidence only. The preexisting .gitignore and unrelated Task2 files are excluded from the Task5 commit.

## Validation

[Independent QA report](../qa_cycle_2/report.md) and [verdict](../qa_cycle_2/verdict.json): fresh anchored Pre-QA72/72, all four repository commands,433 Python tests,11 JS tests, all four native QA tiers and confidence check PASS. Focused implementation cases include20 participant and23 unchanged legacy gateway tests.

Pinned native Kit110.3 with original scene/real PhysX ego and production Node ParticipantClient verified TLS round-trips:63 exact safe participant responses,33 security cases, two live sentinel positive controls and zero forbidden network dispatches, three reconnect/disable-enable cycles, stage recovery and deterministic reset. Actual visual/no-warning TOR and completion, terminal projection, remote ABORT and immutable logging passed. Three native processes exited naturally0, with no assertion or surviving owned process/listener; ephemeral credentials removed. All19 source hashes and original USD stayed unchanged. Preservation audit protects4555 accepted/unaccepted artifacts and accepted branch references.

Native round-trips used the production client modules in Node with a diagnostic WebSocket adapter and certificate verification. Actual browser, headset and CloudXR media validation are **NOT_EXECUTED**. Post-admission START exception redaction is an independent offline production Host/Dispatcher probe, not a native I/O fault injection. This WSS evidence does not disable or qualify NVIDIA's separate stock CloudXR event relay.

Full raw native/unit logs, screenshots and synthetic trial CSV/events remain on disk under TASK-0030. Git preserves source, task records, helpers, hashes and eligible evidence; repository rules exclude logs and participant-data formats. Previous failed QA and Research diagnostic evidence is retained, not rewritten.

## Manual acceptance

1. Review this branch and the exact QA/source records. Configure an external private v2 TLS/grant configuration with locally approved catalog text/IDs and permissions using the participant guide; do not put credentials or scenario paths in participant input.
2. Use the accepted Kit110.3 profile via `tools/launch_xr_participant.py`, then create the normal editor-owned simulator service. Connect the production ParticipantClient over verified WSS and confirm only approved catalog text and minimal safe status are returned.
3. Select an approved ID, prepare through the existing local simulator workflow, and check unprepared/ready/running/completed/aborted status. Exercise START, RESET and ABORT; verify exact deterministic reset and desktop-service usability. Unknown IDs and arbitrary paths must reject; fresh repeat invalidates prior warning and requires preparation again.
4. Disconnect/reconnect and disable/re-enable the gateway; verify stale sessions cannot mutate and no duplicate resources appear. Review actual browser/headset/media behavior separately in the intended lab setup before accepting the combined Task4/5 integration.
5. Report manual acceptance or rejection to the Orchestrator. Until explicit acceptance, retain Task5 on its feature branch and leave xr-integration unchanged.
