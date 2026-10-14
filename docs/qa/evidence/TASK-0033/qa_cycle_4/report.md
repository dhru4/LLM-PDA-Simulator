# TASK-0033 independent QA cycle4

Overall verdict: **PASS** for the owner's final reduced scope. Manifest state:
QA_PASSED. This is the final QA after implementation repair3/3; QA did not repair
production, modify dependencies/setup/ACLs, start a trial or accept a release.

The installed `D:/ov/XR Demo/LLM-PDA-XR-Demo.exe` is 12,921,979 bytes, SHA256
`148f840cffd7929962c192c3d71c19253328e5ae25a25b21af9c2c659adb98cb`.
The exact installed artifact, dist artifact, seven source receipts and embedded
210-module inventory match; all18 required stdlib modules are present and existing
Task7/external dependency sources are not embedded.

## Required results

| Criterion | Independent evidence and result |
|---|---|
| AC-1 packaged startup | PASS. Actual installed windowed EXE, folder with spaces, unrelated external cwd, PATH only C:/Windows/System32. External approved pins/profile/private ACL/TLS admission passed without application-required shell/Python/Node commands. QA harness commands are test instrumentation. |
| AC-2 approved native scene/service/gateway/media | PASS. Three fresh owned generations load approved highway and exact pinned Kit/renderer; finite live scalar status has stage/service/gateway/media ready, failed=false, service EMPTY, timeline_playing=false and connected=false. Original WSS/media listeners belong to exact Kit PID and HTTPS to exact launcher family. |
| AC-3 status and trusted URL | PASS. Packaged GUI finite events supply clear status and exact URL `https://10.31.60.196:19444/participant/enroll`. Source handling enables the URL only after readiness. On each generation original enrollment page, participant page and four existing assets return HTTP200 with nonempty bodies through the existing trusted CA and IP SAN; WSS19443 TLS also validates. No insecure flags, trust-store/firewall changes, participant hello or enrollment. Credentials are distinct43-character values, absent from URL and copied native logs; actual values are never copied into QA evidence. |
| AC-4 required owned cleanup/repeat/errors | PASS within owner-reduced scope. Three ready-generation automatic stops clear exact Kit, owned listeners/run/lease; unrelated process sentinels survive. Missing profile, occupied HTTPS port and preflight cancellation report expected finite errors without spawning Kit; the occupied socket survives its test. Retained lease refuses a second launcher with busy, no child/adoption and original lease/PID untouched. Immediate scene-loading stop is explicitly excluded below. |
| AC-5 offline/QA | PASS. Independently supplied anchor expected SHA verified, frozen gate all68 PRE_QA_READY and affected49 focused tests independently rerun. Valid unchanged project/USD/full545 baseline/extension-build QA results are explicitly PASS_REUSED with log hashes, candidate/source fingerprints and invalidation analysis. Current full566 normal run is implementation repair3 provenance, not represented as a fresh QA full-suite run. Actual affected source/package/runtime integration is freshly verified. |
| AC-6 preservation/documentation | PASS. All14,205 protected files unchanged, main remains ed505ed37ea917c95188d1f9576020e803150406. Approved scene SHA remains22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266 before/after all tests and recovery. Installed artifact unchanged. Setup/external dependencies/Task7 limitations documented. No merge/tag/manual acceptance. |

## Three ready-generation confidence runs

| Receipt | Native Kit PID | Ready seconds | Actual automatic cleanup seconds | Stop path |
|---|---:|---:|---:|---|
| generation1a_result.json | 8320 | 25.786 | 6.219 | launcher window close |
| generation2_result.json | 32864 | 26.284 | 1.851 | supported stop timer, shared launcher cleanup |
| generation3_result.json | 38592 | 27.596 | 6.218 | launcher window close |

All three have six trusted HTTP200 responses, original sole owner/listener checks,
EMPTY/paused live values, no START log, no shutdown cancellation, no native window
interaction or human Save/Don'tSave action, absent owned resources and unchanged
scene. Cleanup timings come from original GUI stopping/stopped timestamps; the
generation2 overall wait includes the remaining90-second timer and is not its
cleanup duration. Raw native logs, finite GUI events, status snapshots, shutdown
window observations and images are retained by generation label. Some ready GUI
framebuffer captures were occluded by Kit; the URL claim also uses actual GUI event
and source path plus trusted GET results, not an assertion that those pixels show
the URL field.

No direct logger object getter was added. Existing UI captures show Logging OFF;
paused EMPTY state, no START marker, five new command-audit files each containing
only its metadata header (zero command rows), and no participant log file modified
since12:30 corroborate inactive trial logging. This does not claim a pre-test byte
snapshot of every external participant-data file.

## Preserved excluded observation and recovery

During the relevant edge tier the harness requested owned stop immediately after
kit_started and before readiness by writing the exact fixed `{run_id,pid}` marker
that DemoController.cleanup writes. The initial harness label `early_exit` and
expected child_exit code were imprecise: the actual scenario was **early owned
startup stop while the scene loads**, not forced process exit. Bootstrap reported
failed=true/phase=drain; after60.044s launcher reported cleanup and retained exact
Kit30764, run9ee3d375b5fd55bb553839d275cff8c8 and lease. The specific failed drain
predicate is not exposed; no unsupported original Task7 cause is inferred.

QA stopped further tests at this observation. The researcher then explicitly
instructed the Orchestrator: "remove stopping immediately when scene is loading
from qa. that is too extreme edge test". Root recorded the scope change in the
manifest and authorized completion. Status is **NOT_REQUIRED_OWNER_SCOPE**; the
observed failure remains in negative_early_exit_result.json, finite diagnostics,
status and raw native logs. It is not changed to PASS, repaired, or treated as a
QA-only error. Three prior ready-generation PASS results remain independently
valid. No additional extreme native test followed the exemption.

The retained lease was used to verify second-instance busy refusal. Then QA
verified exact Kit30764 executable/creation identity and ordinarily closed only
its titled native window. A visible "Would you like to save this stage?" prompt
appeared (retained_prompt_visible.png). Root/owner explicitly authorized Don't
Save. QA clicked that exact button; Kit exited normally in1.003s, listeners were
absent and the approved scene hash unchanged. Only after both exact Kit and
original launcher PIDs were absent did QA remove the verified owned five run
files and exact lease. No glob deletion, forced kill, foreign-stage operation,
save, old audit/data deletion or trial command occurred. This recovery required
an explicit Don'tSave interaction and is **not automatic-cleanup PASS**. It is
separate from the three required prompt-free ready-generation stops. Final
retained_recovery_final.json proves no busy lease/run remains.

## Provenance and limits

Machine-readable final_verdict.json links scalar results, metadata-only audit
hashes, required negatives, owner exemption, final resource state and preservation.
resume_integrity_and_reuse.json records exact reuse decisions. pre_qa_independent.json
records all68 obligations against the independently expected canonical anchor SHA
ebc49a3cc74424446941acc7d8cc945da83fa484a1d4ecc99a79e5636552bcde.
Earlier cycles1–3 FAIL findings are retained unchanged.

QA-only TEST_ERROR corrections did not consume repair cycles: generation1's
redundant WM_CLOSE after the GUI had already disappeared (replaced by fresh valid
generation1a); recovery harness first assuming only one owned window when a blank
auxiliary window exists (corrected to exact titled window before native action);
final receipt initially reading a missing cleanup_seconds key (derived instead
from existing original stopping/stopped timestamps). No production change arose.

A Windows firewall consent overlay was observed and left untouched. Trusted URL
results prove same-host access through the LAN address; remote network/Quest
reachability remains one-time operator setup and was not tested. No enrollment,
Quest entry, headset/physical-device test, Task7 Confirm/look-focus behavior,
second pinch or START was executed. Task7 unresolved post-ABORT/reconnect issue
remains cause UNKNOWN; no blanket Task7 PASS is claimed. Unrelated ordinary
process sentinels were verified; no extra unrelated native Kit was launched.

Handoff to Orchestrator: **PASS**, no retained owned runtime/lease/listener,
candidate and protected baseline unchanged, ready for the Orchestrator's
researcher handoff under the final scope. No release tag or merge is authorized
by this QA verdict.
