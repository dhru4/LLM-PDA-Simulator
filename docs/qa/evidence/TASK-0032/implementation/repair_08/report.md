# TASK-0032 cycle8 finite loss diagnostics

READY_FOR_PRE_QA. Same cumulative8 / latest1of1; no new repair count.
No implementation blocker. Actual loss cause remains UNKNOWN; this repairs the
diagnostic gap only and does not establish streaming, browser or native acceptance.

## Exact scope and implementation

Only media.js, app.js and their existing media/app/security test modules changed.
Other46 candidate sources remain exact against repair07 checkpoint
8426de8d5988adcf31762fede8557a77e95e1757fbd752c44e6ab67379a563f6,
including the working CSP correction, host tests, vendor bytes and participant copy.

XRView emits at most three new frozen scalar records per current entry attempt:
first stream-start, first loss synchronously before cleanup, and actual cleanup
settlement. SDK stop, WebGL context loss and frame exception have distinct fixed
triggers. First loss snapshots supported SDK state, stream/session facts, allowlisted
error names and public integer code/reasonCode in -2147483648..4294967295.
These numeric bounds are diagnostic validation, not a semantic vendor code map.
Guarded source-field reads retain no raw error/event/options/message/stack/pose.
The loss latch precedes source getters and callbacks, preventing recursive loss;
generation/session checks reject stale delegates, and superseded cleanup does not
publish into a newer attempt. Manual cleanup and ordinary session end emit no loss.
No diagnostic timer, retry, new SDK delegate, route, transport or lifecycle was added.

The sole app console site is still enabled only by development_enabled exactly true.
It accepts only the unchanged legacy five-field shape or the exact new scalar event
shape, rejecting accessors, extra/symbol keys, nested values, invalid enums/numbers
and oversized serialized output. It emits one inspectable string consisting of
the fixed XRView failure prefix and JSON, bounded to512 UTF-8 bytes. Console/sink
failure is contained. Existing entry/frame record shape, primary errors, participant
feedback, cleanup ordering and Connected/current-stream render gating remain.

## Verification

First focused implementation run:23 PASS, exit0; retained focused-01.log.
Final frozen-source checks:

- Focused media/app/security JavaScript: 23 PASS, zero skipped, exit0.
- All existing gateway and Task7 JavaScript: 44 PASS, zero skipped, exit0.
- Project validator: PASS, exit0.
- USD path validator for scenes/highway_v4_physics.usda: PASS, exit0.
- Full Python unittest discovery: 485 PASS, exit0.
- Extension build: PASS, exit0.

Five new named cases exercise distinct triggers with deferred cleanup, truthful
complete/failed settlement, numeric boundaries, absent/primitives/throwing getters,
redaction and frozen output, throwing sinks, reentrant and stale callbacks, re-entry,
manual/session-end cleanup, once-per-attempt starts, preserved render gate, and strict
inspectable development-only serialization. Existing mount/security tests preserve
their primary-error identity, exact legacy content, all silent defaults, credential/
storage/message exclusions and sole-console assertion. The existing frame privacy
test checks its one unchanged legacy record alongside the two additive event records.

Results.json records actual commands/exits/durations and raw log hashes. Tests used
existing primary Node24/Python3.12 and installed pinned websockets12 via
XR_GATEWAY_WEBSOCKETS_PATH, with authorized narrow package/TLS test elevation.
No browser/native attempt, runtime/settings/trust/vendor/scientific change, Git
operation or readiness gate execution was performed by Implementation.

## Sealed checkpoint and preservation

51-file before/after validation checkpoint SHA256:
`98047595f3dba994e713fd576547c74d9717c2982fff49791d59025821b1d48d`. All source bytes were stable during final checks.

- `clients/xr_participant/app.js`: `89e40d70fbb330ed1d4727d0e961d8f4ac444bb6450fd467ccbdf06cf0c7fff8` (14141 bytes).
- `clients/xr_participant/media.js`: `7f9b6bf130a46f32e8d3065c47766f670acb193dbcc7f5b58b62c19189102e0c` (10122 bytes).
- `clients/xr_participant/tests/app.test.mjs`: `aa19fd66d79775c5fa16171b5df4072a9c60ceba430b17bad1227f14a8a51482` (13375 bytes).
- `clients/xr_participant/tests/media.test.mjs`: `b726adc8e9eba96ab91d68cd896d66381731498b46cb09e41535e4e8716ba7a3` (20363 bytes).
- `clients/xr_participant/tests/security.test.mjs`: `9437b8ba1fee81bc61d650c42a6182d5e97ec7e40611bde2bfbbd1c905878313` (5384 bytes).

All86 QA7 seal entries and seal SHA7698673a303ad8e40dd1cac5720128af48b3cfb6ee1cdc4aa25917711b3276db
were verified before and after; no prior evidence overwritten. Original file bodies,
original checkpoint, scoped.diff, before-verification.json and comparison.json retain
the exact scope proof. Frozen105 obligations and external anchor remain untouched.
Root must run the unchanged frozen gate, then independently route QA within cycle8.
This diagnostic change does not authorize an automatic ninth cycle.
