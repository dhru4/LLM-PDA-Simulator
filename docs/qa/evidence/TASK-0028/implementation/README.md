# TASK-0028 implementation r1 handoff

READY_FOR_PRE_QA. Implementation-only offline evidence; independent QA has not
started. No Kit/Meta/browser launch, runtime query, frontend input, registry or
installed-runtime mutation occurred. The existing owner Meta frontend was not
queried, closed or replaced. No install, staging, commit, push or merge occurred.

Approved Research SHA256:
`fbe55387592554d6843778cc621ffbabf6c3914a256e4596a10738e7a4c30b1a`.
The external anchor remains read-only; expected canonical SHA256 supplied by
Orchestrator is
`31c304d94d52246ef13abed05c86aa142b6760e3ce6b8ed70b8515ee383b0cc7`.
Implementation did not run, regenerate or approve the frozen gate.

Exactly six additive source files are listed with raw SHA256 and size in
`source_checkpoint.json`. This record also verifies all 896 preserved Task2
entries against the root-owned snapshot raw SHA256
`8bb3302b851fdd2362ba0b4b4afa755eb740d868663179236d2a2e024dfd5a02`.
The only existing tracked diff remains the entry `.gitignore` change, itself
covered by the immutable snapshot. Task2 source/evidence/history, baseline
apps/launcher, core/science/USD/governance/vendor and QA rules were not edited.

The adapter privately file-spec loads the verified pure driver helper from its
unchanged sibling path without importing Task2's package or writing bytecode
there. The new IExt owns three callbacks, 19 transient settings and one native
driver anchor per valid native epoch. Public system/OpenXR and exact false
stage-override readbacks precede enable. Actual display/session/head pose gates
calibration; enabled profile alone is insufficient. Subsequent driver/head
changes never produce per-frame teleport or world writes.

Native disable has a 300-update/30-second bound and precedes anchor detach and
compare-before-restore. Readbacks and previous arrays are detached snapshots;
empty-array normalization to None is preserved. Concurrent stop/shutdown use
one pending task. Failed teardown releases callbacks but retains the explicit
singleton/ownership guard while profile/anchor/settings remain; only explicit
retry after proved cleanup clears it. Cancellation before task entry is also
reported and releases callbacks. Shutdown scheduling is never reported as
completed native cleanup.

Read-only QA interface:
`llmpda_xr_meta_simulator.extension.get_active_instance()` returns the owned
`MetaSimulatorExtension`. `get_status()` returns detached viewing/stopping/
shutdown/status/cleanup_error, calibration_count, driver_path, subscription_count,
owned_anchor/profile/settings. `start_viewing()` is explicit local viewing;
`stop_viewing()` returns the shared pending asyncio task. Await explicit stop
before ordinary extension/application exit; active-shutdown acceptance remains
independent QA work.

All commands used
`C:/Users/Dhru/AppData/Local/Programs/Python/Python312/python.exe` (3.12.4) from
repository root. All final commands exited 0:

| Check | Raw evidence | Result |
|---|---|---|
| `tools/validate_project.py` | `validate_project.log` | v0.8.0, 42 modules, 8 scenarios, 5 conditions |
| `tools/validate_usd_paths.py scenes/highway_v4_physics.usda` | `validate_usd_paths.log` | USDA text fallback; no native USD/runtime claim |
| `-m unittest discover -s tests -v` | `unit_discovery.log` | 366 tests passed |
| `tools/build_extension.py` | `build_extension.log` | Protected baseline ZIP built; Task3 remains source-checkout adapter |
| `-m unittest discover -s tests -p test_meta_xr_simulator.py -v` | `task3_targeted.log` | Nine named methods passed, including 896-file preservation |
| New launcher `--dry-run`, default off | `task3_dry_run.log` | Static actual installed manifest/DLL/helper inputs; no process |
| New launcher `--start-viewing --dry-run` | `task3_opt_in_dry_run.log` | Explicit opt-in argv; no process |
| Foundation launcher `--mode desktop --dry-run` | `foundation_desktop_dry_run.log` | Protected launch inputs; no process |
| Foundation launcher `--mode xr --dry-run` | `foundation_xr_dry_run.log` | Protected argv prefix; no process |
| Four new Python sources compile, TOML assertions and protection checkpoint | `syntax_protection.log`, `source_checkpoint.json` | PASS |

Dry runs use existing
`D:/ov/kit-app-template/_build/windows-x86_64/release`. The child overrides are
only XR_RUNTIME_JSON to the validated Meta manifest and
OMNICLIENT_HUB_MODE=disabled; inherited environment is never printed wholesale.
Baseline ZIP SHA256:
`584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4`.

During the first targeted offline run, the replacement-stage fake incorrectly
used SimpleNamespace value equality, so an otherwise identical replacement did
not compare distinct. The fake was corrected to model native stage identity;
production stage validation was not weakened. Final targeted and full discovery
passed afterward. This was implementation test development, not independent QA
or a counted repair cycle.

No DESIGN_BLOCKER or approved-scope deviation. Mock logic and static runtime
input validation do not establish native API negotiation, actual two-eye pixels,
head/PhysX follow, loaded USD isolation, natural cleanup or desktop-after. These
remain NOT_EXECUTED and QA-owned under the approved 50-second initial native
bound and unique 10-second compositor capture method.
