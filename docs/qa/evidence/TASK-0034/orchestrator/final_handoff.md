# XR Integration Task 8 - Dynamic LAN/Wi-Fi manual acceptance candidate

Independent QA: **PASS**. The researcher's latest instruction is **do not commit yet**.
No new Task8 commit or push was performed. Task8 changes were staged before that
instruction; final handoff documentation remains an uncommitted update. Main remains
`ed505ed37ea917c95188d1f9576020e803150406`. No merge or tag.

## Launch

Double-click `D:/ov/XR Demo/LLM-PDA-XR-Demo.exe`. Wait for readiness, then use the
URL displayed by the launcher on a Quest connected to the same local network.
Reveal the local enrollment proof and enter it through the existing enrollment
page, then use Connect / Enter XR. Trials remain explicit user actions.

Installed candidate SHA-256:
`b57a2cf4dfb8f202c2f72be85ef245cd9c427dc5bbf52451b3d430b021dadf63`.
Size: 12,938,332 bytes. The previous EXE and external profiles are preserved.

## Dynamic address and TLS

Startup detects an eligible physical Ethernet or Wi-Fi RFC1918 IPv4, excluding
loopback/APIPA and identified virtual/VPN interfaces. Multiple eligible adapters
are ranked by gateway, interface metric and documented deterministic ties.
The actual Wi-Fi check selected `10.251.41.98`, replacing the former wired address.
The validated URL was `https://10.251.41.98:19444/participant/enroll`.
Always use the current launcher URL; that address is not hardcoded.

Each fresh startup issues a private run-owned leaf certificate with the selected
IP SAN using the existing trusted local CA and pinned external mkcert. HTTPS and
WSS bind to that specific IP with coherent origin settings. CA/key/templates stay
unchanged outside the repository and EXE. No manual IP/certificate edits are needed
for the installed v2 profile. Mid-session network changes are not followed.

## Setup and dependencies

The installed/default external profiles are already migrated to explicit v2 on
this PC. Keep the existing pinned Kit/profile/renderer, repository, approved scene,
websockets/client assets, mkcert and private CA/configuration at their admitted paths.
Python/Tk/stdlib and the launcher modules are bundled; Kit, the existing simulator,
gateway, participant client and private setup remain external. Ordinary launch
requires no manual Python, PowerShell or Node commands.

Quest/browser trust of the existing CA and suitable same-network/firewall access
remain one-time operator setup. No trust or firewall settings were changed by this
task. Full instructions and dependency details: `docs/XR_DEMO_EXE.md`.

## Validation and limitations

- Independent 590-test suite, all four normal project checks, 73 focused tests and
  the frozen 69-obligation Pre-QA gate passed.
- Fresh installed EXE on physical Wi-Fi reached native/HTTPS/WSS readiness in
  26.079 seconds, with the correct IP SAN, URL and six successful HTTPS resources.
- Normal public enrollment/bootstrap and authenticated v4 hello/status/catalog
  passed. Native and GUI connection status agreed; simulation stayed EMPTY/paused.
- Normal owned cleanup took 4.144 seconds, without Save/Don't Save interaction.
  Owned processes/listeners/leaf/key/config/run/lease were absent afterward.
- All 14,535 protected files, original GUI/bootstrap, source scene and candidate
  hashes remained unchanged. Fresh credential scans found no values in evidence.
- Two QA harness errors are preserved with their corrected contract audit. They
  consumed no production repairs: **0 / 3** used in this authorized continuation.
- Reopening/restart investigation and behavior tests were expressly excluded.
  No restart fix or validation is claimed. Browser Connect UI, physical Quest,
  Enter XR and stereo were not exercised; authenticated public routes were tested.
- Task7 post-ABORT/reconnect START Confirm/look-focus remains unresolved, cause
  UNKNOWN; second pinch/START blocked or unexecuted. Nothing here fixes or accepts it.

Formal evidence: `docs/qa/evidence/TASK-0034/qa_cycle_1/resume_2/report.md` and
`final_verdict.json`. Original Task33 failures/history/repair count are preserved.

## Changed files

This continuation changed only `tools/xr_demo_lan.py`, `tools/xr_demo_runtime.py`,
`tools/build_xr_demo_exe.py`, `tests/test_xr_demo_lan.py`,
`tests/test_xr_demo_launcher.py`, `tests/test_xr_demo_packaging.py`, and
`docs/XR_DEMO_EXE.md`, plus TASK0034 manifest/evidence. The original Task8 GUI and
bootstrap remain unchanged and are also still part of the uncommitted Task8 work.

Before any future commit, finish exact-byte Git staging preservation: existing
line-ending rules normalize some source/evidence bytes in the index. No proposed
attribute changes were applied after the researcher put committing on hold.
Working files and their recorded hashes remain intact. Commit/push requires new
direction; manual acceptance remains pending, with no merge/tag authorized.
