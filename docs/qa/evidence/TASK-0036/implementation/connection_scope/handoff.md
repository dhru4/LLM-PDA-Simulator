# Connection-focused scope restoration

Researcher narrowed Task9 to the working simulation-only XR view and reliable
reconnect, explicitly authorizing one connection-focused QA6. Other Omniverse
issues, including the QA5 warning/shutdown defect, are outside this scope.
This restoration adds no shutdown repair and does not reinterpret QA5 FAIL.

## Exact candidate delta

Restored exactly these three files from `implementation/repair4/before/` after
authenticating `before.json` against the root-supplied path/size/SHA256 tuple:

| File | Bytes | Restored SHA256 |
| --- | ---: | --- |
| `app_exts/llmpda.xr.participant/llmpda_xr_participant/warning_view.py` | 6971 | `cb279edc46807da82f7acf84469ccda1730d53115668f95ed8fd592940635782` |
| `tests/test_xr_warning_view.py` | 11408 | `16f3eb2cd44edb11fb2b3b6815ecf3203e11e4ee461d57f9e179525ce6cbf7c8` |
| `tests/test_xr_interface_composition.py` | 60295 | `ff02fb7cd7a6c6b419d7bc0d03354386688537d73307233be094be46a001faf8` |

The composition file retains the original approved Task9 source-hash overrides.
The nine shutdown-experiment tests are excluded with their corresponding native
production experiment by this explicit scope rollback; no original assertion or
Task9 frontend test was removed or weakened. Original r1 frontend changes in
app.js, media.js, panel.js and copy.js remain byte-identical. The participant's
working simulation-only view and minimal status indicator are preserved.

`excluded_shutdown_before/` preserves final shutdown production/test bytes and
the current manifest and generated ZIP/EXE/receipt. Its `repair4_record/` contains
a hash-verified copy of the complete existing repair4 implementation evidence,
including original/final receipts, logs and prior build archives. Original repair4
and all QA failure history remain untouched. `preservation-before.json` records
the preserved candidate, frontend assets and accepted installed EXE;
`restoration.json` records exact restored hashes.

## Checks and artifacts

All commands use the approved escalated normal-host environment with TEMP/TMP
set to the established Task8 private test scratch. `restore_and_check.py` records
exact commands, return codes, timings and log digests in `checks.json`.

- Original Task9 Python wrapper: 3 passed, including focused simulation-only JS,
  existing participant JS regressions and PC lifecycle independence.
- Original interface composition: 24 passed.
- Original warning baseline: 8 passed.
- Project validation, saved-scene USD path validation, full unittest discovery
  (658 tests), extension build and pinned EXE build all passed.

Fresh candidate EXE: 12,964,593 bytes, SHA256
`47662b1a5e824546ef88c68b26de7ddb867e6c8efa35ed6c04d1ff2d6029981e`.
Extension ZIP remains SHA256
`55e6371516117716537cd725ceeb0ec6d6f45f17e5acee7ea354ab05a2bc72d0`.
New build receipt SHA256:
`05fdc9168a1802b920c5d8dcd98450f04f618cb2c2a1844719dfbf6f3edba3a5`.
`candidate-build.json` records source, artifact and all14 served-asset hashes in
the existing receipt format. The installed accepted Task8 EXE remains byte-identical
at 12,965,176 bytes, SHA256
`32406038a75a310a73383c3549871e63d38c7e3dfb28c55a63cee9d1d45cf7e4`.
No production/test changes followed these checks; scoped `git diff --check` passed.

READY_FOR_PRE_QA: YES. No restoration blocker or scope deviation.

No frontend production edits, additional code/test repair, native launch,
installation, commit/push or QA claim. No root helper, governance, anchor or
obligation edit. Root owns the independently authenticated r3 gate. Independent
QA6 must verify normal/repeated/pending Connect, explicit XR reentry after media
restoration, fresh status, rejection of stale callbacks and duplicate resources,
no automatic trial START, and independent PC trial authority. Existing shutdown
failure remains an explicit excluded known issue; this handoff makes no
whole-runtime shutdown claim. Manual acceptance follows scoped QA PASS.
