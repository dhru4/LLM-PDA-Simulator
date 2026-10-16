# Repair1 implementation handoff

READY_FOR_PRE_QA: YES. Same XR8-R1 approved scope; no anchor/obligation edits.

Changed this repair: tools/build_xr_demo_exe.py, tests/test_xr_demo_packaging.py,
docs/XR_DEMO_EXE.md. Other four new Task8 files unchanged. Existing Task7 production,
auth/TLS, source/dependencies/governance/evidence/checkpoints untouched.

Failed cycle1 artifact/source/build receipts were snapshotted before repair; none
of the prior failed QA evidence is rewritten. Read-only52-file import audit covers
existing launchers, server/gateway and pinned websockets12 stdlib imports. Explicit
stdlib-only hidden entrypoints now include urllib.request/error/http.client,
asyncio Windows peers and dependencies; accepted external source remains external.
Build rejects absent required actual PYZ modules and copied Task7/websockets modules.

Actual archive:210 pure modules, required18 present, forbidden modules empty,
required _asyncio.pyd/_overlapped.pyd/_ssl.pyd present. Practical packaging tests
inspect the rebuilt actual EXE and also detect the preserved failed EXE's omissions.

Final EXE12,923,097bytes, SHA256
5872a4b597bdbbe82e7f403b14746d2754de2d8230ec9412addafafdb2200cb4.
Exact complete source/build hashes and inventories: source-receipt.json and
build-receipt.json in this directory. Build log: exe-build.log. No source changes
occurred after this build and validation.

All exit0: focused30 tests1.941s; full547 tests53.508s; normal validate_project;
normal validate_usd_paths (USDA text fallback); normal build_extension; actual
PyInstaller onefile/windowed build and inventory admission. Raw logs retained here.
Host full/real-TLS tests use verified canonical external task-owned TEMP/TMP;
no baseline tests/credential restrictions were weakened.

No Implementation native Omniverse or Quest testing. Root must install/re-admit
the exact newhash before anchored Pre-QA and independent QA cycle2. Latest scope
ends with working Omniverse/gateway/HTTPS/participant URL; no Quest entry/headset
tests. Manual enrollment remains the unchanged approved flow, no added feature.

Task7 Confirm/look-focus issue remains unresolved, cause UNKNOWN; second
pinch/START blocked or unexecuted. No merge/tag/researcher readiness claim.
