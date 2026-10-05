# Moving ego anchor proposal — not applied

PROPOSAL_READY_NOT_APPLIED. Preparation only under the approved design SHA `46f9c42a0b65b2e7a7d746a2522265c925eb662d6f6b5d46b2d0ad962407b2f8`. All nine live source hashes match `source_before.json` before and after preparation. No live production/test/document changes, tests, build or native launch occurred.

The four mirrored files under `files/` are ready for Root's exact authority freeze:

| Proposed file | SHA-256 |
| --- | --- |
| `app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py` | `9f5f274dbf3a871bf681a6c48e2bdf6015ae0341d990aa1da74471b3fe68594c` |
| `tests/test_meta_xr_simulator.py` | `42ffe414eb601f2f455271f5a5cc50af33482a37474e09207fc2178f50185316` |
| `tests/test_kit1103_migration.py` | `434aecbd0ff4419fb8314e9bc2d00991be18f6ebe3186fe11b8f4784f1003621` |
| `docs/XR_META_SIMULATOR.md` | `d9af212dc62c9f3de3d25f489b70593d9b7e5fd3579165e82e4207313eeabb7c` |

The adapter proposal resolves a unique declared active/defined ego Xform, direct DriverCamera parent and rigid ego world transform inside the existing source-validation path. It stores a separate `anchor_path`, preserves the Camera-role path and unchanged DriverCamera world matrix, and uses the ego path in the sole existing teleport call. Ownership remains recorded before that call. Anchor selection clears only with successful owned cleanup. No navigation operation, callback/setting addition, source authoring, helper change or repeated recenter was proposed.

The only late-callback change is `getattr(self, '_stop_task', None)` in the task-identity comparison. Untracked callbacks avoid accessing removed fields; tracked cancelled/unfinished tasks keep the existing failure/ownership path.

All fourteen prior Meta test methods remain. Static reconciliation proof limits the two changed old methods to three exact native-target expectations, retaining initial matrices and other assertions. Three fixed new methods cover separate ego anchor/Camera initial view, invalid role/hierarchy/live-source rejection, and stale versus still-owned stop callbacks. Mocks distinguish Xform/Camera and expose ego world/parent queries. AST parsing passed; these tests have not executed and do not establish native carry.

Migration proposal preserves all prior historical pins and adds the frozen extra3-before-source scale candidate pin plus the exact proposed live adapter pin. Root must independently approve/freeze it before live application. `proposal_receipt.json`, per-file `.diff` files and `exact_four_file_delta.diff` contain precise paths/hashes/deltas. No native recovery, QA PASS or READY_FOR_PRE_QA is claimed. All prior failures and cycle records remain unchanged.
