# V4 helper preparation — READY_FOR_ROOT_PROBE_REVIEW

Same cycle11, no v4 native execution. Scope is the approved metadata-monitoring
correction. V4 probe is byte-equivalent to v3 except its unique output directory;
same22 cases,10s work/30s render/240s process,4096byte serializer/32768byte receipt.

Supervisor records bounded schema reason/query role and sanitized PID, creation-
present/valid and executable-present flags.16 records maximum; gap count saturates
65535. Observations retain valid identities beside UNKNOWN rows; incomplete
inventory latches. Unknown rows never become owned. Query/schema/hash gaps do not
terminate directly owned Popen before its original deadline or natural exit.
Final known-live count and inventory completeness are separate; unknown final
inventory is null. Child cleanup still requires exact PID/creation/executable,
matching SHA and a held Process handle. Direct root exit/natural_exit and partial
cleanup errors remain durably recorded. Metadata logs contain no raw payload,
exception message, returned command line or executable value.

Fresh19 offline methods PASS, exit0,0.195s. Includes mixed known/unknown rows,
singleton/list/empty normalization, exact creation identity, reason/privacy bounds,
saturation, query/hash gaps while root exits naturally, unknown final inventory,
PID reuse, original timeout and strict owned cleanup, cleanup failure preserving
root exit; seven probe contract tests remain. This proves no native behavior.

Both prior execution seals and the log-correction addendum are unchanged, as are
all51 candidate sources/77 QA10 artifacts. V3's exact ValueError field remains
unknown; the helper correction addresses the proven monitoring design deficiency
without claiming the transient-metadata candidate was its established cause.

Unique paths: implementation/repair_11/probe_v4/native and
logs/xr-task7-repair11-settings-probe-v4/portable; both absent. Recipe uses the same
accepted Kit/app/extensions, child-only activation environment removal and hidden
owned process. No production/testsuite/vendor/security/Git changes. Await Root
review of exact hashes before any further launch.

- `settings-contract-probe-v4.py`: `62a5b504c27987e3b1572939ed906f897c07e5f31d84fd97ef1dfb7e2da44fee`
- `test_probe_v4.py`: `943ef237bead80507fd646cd105e09aeaa957510ae9e45cda652e6fba4804b87`
- `supervisor_v4.py`: `153b9d8a411adfb05f2f457cb75fd36c431cbd18e085ebd3b4d3beecd6ad1a31`
- `test_supervisor_v4.py`: `ce44d82c0e9d29f20d4e807e41cc96f4f3ceba40895934dac50ffd5c32703949`
- `probe-v4-launch-recipe.json`: `2319c47bc688f57c66f24eff4dcd4b134deae8bd777596c63b15ff4aaa3076cd`
- `probe-v4-offline-01.log`: `6c47e11d0a0cd5ea329716446da4dbf29999f7b880c24300731fc95360f218a8`
- `settings-contract-probe-v4.diff`: `50ff079435eeedc8650b3221302cb7f1b9bf30bc9c0a5b07e551fbda83254588`
- `supervisor-v4.diff`: `ac3d20c47055c3d13b50569a9ea2fd375cc24f30514548706a3ba04dc6a106a4`
