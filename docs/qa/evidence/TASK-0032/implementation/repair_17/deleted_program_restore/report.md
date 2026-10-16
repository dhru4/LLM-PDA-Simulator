# Same cycle17: deleted-program restoration

READY_FOR_PRE_QA. Source is frozen; independent runtime QA remains Root-owned.

The only production edit is the approved withGlState restoration guard: restore a saved non-null program only after isProgram succeeds and DELETE_STATUS is exactly false; otherwise bind null. The delete-status query is short-circuited for null/destroyed programs. All other GL restoration, action return/exception behavior and lifecycle code remain unchanged. No error draining or new SDK/canvas/session operation was added.

Six exact named tests in existing media.test.mjs exercise production withGlState and an explicit public deferred-deletion model, including actual XRView frame/leave/new owner on the same modeled context. Original code produced5 failures/1 pass; the second owner reached SDK creation with the modeled pending INVALID_OPERATION and failed. Raw pre-fix output remains reproduction-before.log. Corrected media22 PASS; allJS63 PASS/no skips. These are model-based deterministic results, not proof of the historical live GL predicate or actual browser re-entry.

After Root independently reviewed the two-file checkpoint954ac6fdc8dc9f6cd9f0273b91a14672608bdf4871579ee8efd367e0615d0b1e and exact literal hashes, only the composition test's media-test override changed and panel.js override was added. Other four existing literal overrides, original repair14 protected set and native17/emptyGUI/wire assertions remain. Focused composition24 PASS/exit0 in0.199s; one90-second bounded elevated invocation was authorized because the prior diagnostic work established sandbox runner stalling. No new runner failure occurred.

Exact changed paths: clients/xr_participant/panel.js; clients/xr_participant/tests/media.test.mjs; tests/test_xr_interface_composition.py. Baseline54 b4a843fb18f1b9a5a177da7e214fb6ea7831f210eef08a3434bd0e6582fc1fb8; final54 a0417150e0983d2f30ee21818a2bedec20ea23b06d2025a456045bf99f15b10e. Other51 files remain byte-exact. Separate intermediate two-file checkpoint/diff retained; final exact diff is source.diff.

No native/browser launch, credentials, Git actions, full-suite replay or full acceptance claim. The supported invalid-restore path is prevented in deterministic tests; actual second-generation SDK/decoded-view success still requires independent QA. Samecycle17; original authority and all prior evidence preserved.
