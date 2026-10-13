# Cycle11 v3 preparation — Root review required before launch

No v3 native execution. Same cycle11. Original/v2 probes, failed receipts and all
41 sealed v2 artifacts remain exact, including the corrected owned hub termination
and unknown Kit exit status. All51 candidate sources and77 QA10 artifacts unchanged.

V3 retains a finite partial row before each operation. Fixed subphases distinguish
write/get/get_item/item_type/enum/array_length/child_count/array_access/serialize/
parse_shape. Exceptions record only allowlisted names or Other. Missing borrowed
Items produce MISSING with null inspector facts and skip inspectors/serialization;
unexpected exceptions still fail. Borrowed Items are released in per-row finally.
Same22 cases, fixed non-XR prefix, checked absence/owned cleanup,10s work,30s public
render,4096byte serializer and32768byte receipt bounds. No values/errors/stacks.

Supervisor uses exact decimal UTC creation ticks and typed identities without
PowerShell date round trips. Singleton/array/empty JSON is explicitly normalized.
PID/argv/executable hash is saved immediately after Popen, then exact creation/
executable identity. Direct Popen ownership and exit status survive monitor errors;
retained child cleanup verifies exact identity and executable hash while holding
its process handle. Timeout and errors cannot cause another launch.

Fresh offline validation:13 methods PASS, exit0,0.160s. Coverage includes22 successful
rows, explicit MISSING observations, each inspector failure, partial write, unknown
exception redaction, serializer size/parse failures, borrowed-Item release ordering,
preexisting prefix/prior receipt preservation, singleton/list identities, creation
tick mismatch/PID reuse, natural root exit with live child, timeout and query error.
Initial command selected *_v3.py and imported the preparation utility; its existing
no-overwrite guard rejected regeneration safely. All13 actual tests passed then;
corrected test_*_v3.py discovery passes cleanly. Both logs preserved.

Unique output: implementation/repair_11/probe_v3/native; unique portable root:
logs/xr-task7-repair11-settings-probe-v3/portable. Both absent. Exact recipe uses
the same accepted app/executable/extension folders, only versioned exec/log/output/
portable locations. Child-only activation environment removal unchanged. Root must
review frozen script/tests/supervisor/recipe before one bounded native observation.

No production/testsuite/vendor/security/governance/Git changes or full app reruns.

## SHA-256

- `settings-contract-probe-v3.py`: `a5f26c674c873befecfc11b0a0f22e4583de69e63b59366ecb45b4714214c79c`
- `test_probe_v3.py`: `84785ba0de88fea8a3e570b9602dc83ccf11534803e2f1eb27cfac20341961dc`
- `supervisor_v3.py`: `8111bc11dbf1d0db632152d8d2b2291f4bd49bfdecf5c85cda5cb8170aca5b5e`
- `test_supervisor_v3.py`: `949f11c7b1af7408abc163136c29392da954ad0ba4a8dd587bd80d24b7477949`
- `probe-v3-launch-recipe.json`: `ebb99a3dd255180f9446b86ef673d44f13435097335f3d4fc8ef95b067b8a66a`
- `probe-v3.diff`: `0307f18e3201b037b256f0eb14d8c66e8ec949c1cff02498cd55ee0909db2030`
- `probe-v3-offline-01.log`: `5e7e0f4f2798bb395aa3b2ed2dc26588ffde0e72b89acef59a7e033ba660e941`
- `probe-v3-offline-02.log`: `618c2bb491dda25211efdd741eea3b0c376bc3e134332746846faff6c93205fb`
