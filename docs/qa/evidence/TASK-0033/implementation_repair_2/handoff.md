# Repair2 implementation handoff

READY_FOR_PRE_QA: YES. Same approved scope; immutable anchor/obligations untouched.

Changed this repair: tools/xr_demo_runtime.py, tests/test_xr_demo_launcher.py,
docs/XR_DEMO_EXE.md. Prior candidate source/build receipts and changed-file snapshots
were captured first. All old FAIL evidence remains unchanged. Existing Task7 source,
templates/setup/ACLs, authentication/TLS, dependencies, governance and checkpoints
were not changed. Only new test-only empty directories briefly receive a foreign
ACE to prove strict rejection; those exact owned directories are removed.

Exclusive Windows private run creation now inherits the already verified physical
private parent's DACL and validates the actual new ACL using unchanged admission.
POSIX creation still0700. No foreign principal or OWNER RIGHTS exception added.
Real Windows regression covers new run/config inheritance, exclusive non-overwrite,
foreign read ACE rejection and foreign-parent child creation rejection.

Actual full prepare under minimal System32 PATH passed all original pin/dependency,
renderer, config, trusted TLS, port and profile checks. Only Popen is intercepted.
Original load_config independently accepted generated copies; actual new directory
and file ACLs passed; templates remained unchanged; fresh grant/proof distinct;
exact run/lease cleanup passed. No native process, server owner or trial started.
See prepare_no_native.json and retained executable harness.

Final EXE12,921,694bytes, SHA256
2bc2e1f31dd2934a3697cad2f747ab47117fd1109cbdeef47238c26e64851a0d.
Actual PYZ210 modules; required18 present; forbidden external source modules empty.
Exact source/build hashes and collection: source-receipt.json, build-receipt.json.
All final commands exit0: focused32 tests1.681s; full549 tests53.481s; project,
USD-path text fallback, extension build and actual EXE build/inventory admission.
Raw logs archived here. Host tests use verified external private scratch.

Root installs the exact newhash and runs anchored Pre-QA before independent QA3.
This is not QA approval. Scope ends with Omniverse/gateway/HTTPS/working participant
URL, no Quest entry/headset test. Task7 Confirm/look-focus remains unresolved UNKNOWN;
second pinch/START blocked or unexecuted. No trial START, Task7 repair, merge or tag.
