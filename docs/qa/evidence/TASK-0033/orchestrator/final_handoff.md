# XR Integration Task 8 — researcher handoff

Independent QA **PASS for the final owner-reduced scope**. Manual researcher
acceptance remains pending. Branch: `codex/xr-task-08-demo-exe`; no merge or tag.

Double-click **D:\ov\XR Demo\LLM-PDA-XR-Demo.exe**. Its adjacent external profile
is already prepared on this PC. Wait for **HTTPS ready** and the displayed URL:
`https://10.31.60.196:19444/participant/enroll`. The approved scene, existing gateway
and HTTPS server start automatically. No trial is selected, prepared or STARTed.
For manual Quest use, open that URL, use the local **Reveal enrollment proof**
button and enter the code in the unchanged enrollment page, then Connect / Enter XR.
Use launcher **Stop** or close the launcher after readiness.

The EXE is 12,921,979 bytes, SHA-256
`148f840cffd7929962c192c3d71c19253328e5ae25a25b21af9c2c659adb98cb`.
The identical build is `dist/xr-demo/LLM-PDA-XR-Demo.exe`. This is an
installation-bound demo, with Python/Tk and new launcher/controller bundled.
External dependencies remain the approved checkout/scene, pinned Kit110.3 and
CloudXR/media, exact renderer package, websockets12, participant assets, private
profile/templates/CA/cert/key and owned run directory. No manual Python, Node or
PowerShell command entry is needed for ordinary packaged use. Optional QR omitted.

One-time setup: retain this exact approved external installation and private setup;
permit appropriate private-network firewall access for the demo/Kit if Windows asks;
ensure the participant browser actually trusts the TLS issuer; preserve existing
CloudXR network/GPU setup. Keep the LAN IP stable, or coherently update certificate
SAN, authorities/origins and external profile. QA verified trusted same-host access
using the LAN address; remote Quest access, enrollment and headset behavior were
excluded by owner direction. No firewall rules or trust store were changed by QA.
See `docs/XR_DEMO_EXE.md` for exact dependency and setup details.

Added files: tools/xr_demo_launcher.py, tools/xr_demo_runtime.py,
tools/xr_demo_kit_bootstrap.py, tools/build_xr_demo_exe.py,
tests/test_xr_demo_launcher.py, tests/test_xr_demo_packaging.py,
docs/XR_DEMO_EXE.md; plus TASK-0033 manifest/evidence. All14,205 preexisting
protected files remain byte-identical. Main remains
`ed505ed37ea917c95188d1f9576020e803150406`. Branches through XR7 were committed
as unaccepted checkpoints; Task2 `1410ce8727308597c638ccae074477bc01ad496e`,
Task7 `d7d791fe50f9b467a613b9a10db7fc0705ad678c`, other prior XR commits retained.

Validation: full566 tests, focused49, project/USD validation and extension build
PASS. Frozen independently anchored gate68 PASS. Independent QA freshly verified
affected checks and reused eligible unchanged offline evidence with hashes.
Three actual packaged native generations served six trusted HTTP200 page/asset
responses each, paused EMPTY with no connection/START, then prompt-free owned
shutdown. Owned listeners/run/lease disappeared, unrelated sentinels survived and
scene bytes remained unchanged. Required missing-profile, occupied-port,
preflight-cancel and second-instance refusal checks passed. See
`docs/qa/evidence/TASK-0033/qa_cycle_4/report.md`.

Known Task8 limitation: immediate Stop/close while the scene is loading was
explicitly removed from QA acceptance by the owner. Its observed drain/cleanup
failure is preserved, not relabeled PASS; it can retain the owned Kit/run/lease.
Wait for HTTPS-ready before Stop/close. That excluded test was recovered by
ordinary exact owned-window closure with authorized Don't Save, and only its
proven owned run/lease were removed after both original PIDs exited. Final
handoff has no retained runtime/listener/busy lease. Direct Kit-window closure
keeps Omniverse's original save-dialog behavior; use launcher Stop/close.

Task7's post-ABORT/reconnect START Confirm/look-focus issue remains unresolved,
cause UNKNOWN. Second pinch/START remains blocked or unexecuted. No Task7 repair,
reinterpretation, blanket PASS, physical Quest test or release acceptance is claimed.

Manual acceptance: double-click the EXE, confirm Omniverse/highway and HTTPS-ready,
then optionally perform the existing manual Quest enrollment/demo. Report acceptance
before any merge; all previous failed QA cycles and three repair cycles are preserved.
