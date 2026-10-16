# Task 8 additional cycle4: manual acceptance handoff

Independent QA PASS is recorded in `../../qa_restart_repair4_20261014/final_verdict.json`.
This closes the one explicitly authorized additional cumulative repair4. Earlier
repair3 failure and initial capture/harness errors remain preserved; no counter reset.

The measured shutdown path was a Windows status-snapshot acquisition collision:
successful replacement can briefly make CreateFileW return error2 or32, which the
launcher previously treated as fatal invalid status. Controlled original-function
probes reproduced that path. The exact2-versus32 code in the retained repair3 native
incident was not captured and remains unknown.

Cycle4 changes only the runtime reader, the existing GUI diagnostic allowlist,
focused launcher tests and XR_DEMO_EXE.md. The reader permits only errors2/32 to
reacquire within25ms using perf_counter, at most8 attempts with waits up to2ms.
All ordinary status identity, schema and0..5s freshness checks remain strict.
Other errors and invalid content fail closed; there is no cached healthy fallback.
The existing optional receipt retains finite exact-read failure facts before cleanup.
Earlier repair3 generation/timer/start gating, compatible publication and diagnostic
changes are retained in this combined uncommitted Task8 source delta.

QA exercised the installed EXE with actual Start/Stop buttons in one GUI window:

| Session | Ready | Authenticated connected hold | Stop cleanup |
| --- | ---: | ---: | ---: |
| 1 | 33.639s | 60.110s | 1.693s |
| 2 | 32.223s | 240.016s | 1.677s |
| 3 | 31.926s | 120.219s | 1.577s |

Each stop was operator_stop, matching generation1/2/3. All owned processes,
listeners, run directories and lease were cleared normally. The launcher survived
each Stop and closed normally at the end. An unrelated sentinel survived all Stops.
Each session used fresh authentication and trusted HTTPS/WSS on the detected
hotspot192.168.137.1/24, not Ethernet. URL:
`https://192.168.137.1:19444/participant/enroll`.
No network/IP configuration was changed; the existing dynamic detection and
matching IP-SAN certificate behavior remain unchanged.

Validation:655 full tests,138 focused tests, all four required commands,116-obligation
Pre-QA gate and independent live QA PASS. Independent concurrency qualification
passed19,807 reads/799 original publications,465 reacquisitions, zero invalid reads
or writer failures.15,118 protected files and private profiles/CA/key/retained run
bytes were preserved. Private comparisons used in-memory hashes only; no key hashes
or credential values are exported. The repair3 historical private-comparison caveat
is not retroactively converted to PASS.

Installed executable: `D:/ov/XR Demo/LLM-PDA-XR-Demo.exe` (12,965,176bytes).
SHA256: `32406038a75a310a73383c3549871e63d38c7e3dfb28c55a63cee9d1d45cf7e4`.
The prior executable is preserved alongside it as
`LLM-PDA-XR-Demo.task35-before-restart-repair4.exe`.

For manual acceptance, keep the existing Windows Mobile Hotspot active and
double-click the installed EXE. Connect through the displayed participant URL,
use Stop, then Start in the same window, and confirm the normal demo remains open.
The existing external pinned Kit/scene/CloudXR, private profile, CA/certificate and
trust/firewall setup are still required; ordinary launch needs no entered commands.
No trial starts automatically.

Physical Quest Browser/EnterXR/stereo streaming was not repeated in this repair.
Task7 post-ABORT/reconnect Confirm/look-focus remains UNKNOWN and unfixed; second
pinch/START remains blocked or unexecuted. No scientific/USD/physics, CloudXR
architecture, TLS/authentication, USB/DNS or trial behavior changes were made.

Root may commit/push this exact Task8 scope after accepting QA. Manual researcher
acceptance remains pending; no merge, tag, further repair or new task is authorized.
