# Cycle17 SDK factory diagnostic handoff

READY_FOR_PRE_QA; independent QA and runtime acquisition remain Root-owned.

Implemented the approved diagnostic-only proposal: failed sdk_create_session emits one separate exact sdk_factory/error_code record, classifying only an own data message descriptor equal to the pinned SDK renderer literal. All other thrown values classify OTHER; message getters are never invoked. The unchanged legacy five-field record remains first, the primary thrown exception is preserved, and generation/cleanup behavior is unchanged. The existing developer-only console sink accepts only the exact additional two-field shape, fixed enum and existing prefix/512-byte limit.

Scope: app.js, media.js and their app/media/security tests; plus Root-approved literal hash expectation correction in tests/test_xr_interface_composition.py. All original protected names remain checked against repair14 except the five individually reviewed literal overrides. The native17-setting, empty GUI and wire assertions remain intact. Exact before/after diff is source.diff. Other48 of54 source hashes remain byte-exact; the intermediate five-file checkpoint remains preserved.

Validation: focused app/media/security36 PASS; all gateway+participant JS57 PASS (zero skips); focused composition24 PASS, exit0. The first sandbox composition run yielded no output and was interrupted via its exact owned exec session (exit1); cause unknown. Empty log and interruption receipt are retained. One unchanged elevated invocation completed in0.453s (tests0.315s), bounded90s. No runtime/native/browser/credential/Git action, full suite rerun or acceptance claim.

Four new named tests cover renderer classification/privacy, generic/accessor/inherited messages, mounted fresh second-owner failure with original exception and stale callbacks, and strict default-silent bounded sink validation. Existing security assertions retain cookie/storage/URL/generic-message exclusions, single console sink and all prior shapes/bounds.

Final54 checkpoint SHA256 b4a843fb18f1b9a5a177da7e214fb6ea7831f210eef08a3434bd0e6582fc1fb8. Baseline a51163da293fae7847bfefaacd70412c87d21327eaab9e970eecdc031e407c80. Checked unchanged after tests. No blocker remains for Root readiness review. This diagnostic can identify the SDK renderer wrapper; it does not reveal its hidden GL cause, repair re-entry, or establish browser reconnect success.
