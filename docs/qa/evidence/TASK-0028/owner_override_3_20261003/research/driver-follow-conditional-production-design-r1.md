# Conditional minimal driver-follow production design

Prepared only to reduce turnaround after the controlled result. **NOT approved for Implementation.** Activate this proposal only if the guarded direct-member diagnostic proves actual moving-driver composition and genuine rendered cockpit-follow, with source/head-offset/one-initial-teleport/settings/cleanup protections intact. Event delivery alone is insufficient. Same owner additional3; no new cycle, requirements or prior-QA rerun.

## Scope and source

Four existing files only:

- `app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py`
- `tests/test_meta_xr_simulator.py`
- `docs/XR_META_SIMULATOR.md`
- `tests/test_kit1103_migration.py` exact approved current-adapter pin reconciliation only, retaining historical B3/owner snapshots and immutable authority.

No launcher/app/dependency/runtime/renderer/Task2/helper/source/scientific/settings-set expansion. Existing `VR_VALUES`, nineteen-setting plan and owner baseline remain unchanged. Root freezes exact file list, supported event binding and live adapter hash before Implementation.

Use the current public direct `XRCoreEventType.pre_sync_update`, order=-1 subscription exactly supported by installed109.1 `test_utils/xr_test.py:182-195`. Its source hashes and declarations are recorded in controlled-design-r3. Do not import the full viewport/UI stack, convert enum members, use the failed web-literal hash, dispatch events or add fallback phases.

## Smallest lifecycle change

Keep the existing stage/app/timeline subscriptions (three at idle) and existing `_on_update` runtime/stage/driver validation as the sole expensive validation path. Add one dedicated navigation subscription only after this path has established initial view, valid physical head/current connection and native output. Four owned subscriptions while navigation is active; three after ordinary viewing stop; zero after complete extension shutdown. Store its reference separately for targeted release and include it in existing ownership accounting; no duplicate subscription on repeated updates/start calls.

Existing `_on_update` updates a lightweight navigation-eligibility receipt only after successful runtime/stage/contract/driver validation, owned profile/anchor, calibrated connection, valid head and actual output. Clear eligibility before each validation attempt, on loss/error, stage/timeline stop, shutdown and before teardown. Reuse current path/connection/stage values and public current-driver anchor identity; do not rerun `_validate_runtime`, manifest reads or `_validate_stage` inside pre-sync.

The pre-sync callback checks the cached validation eligibility plus cheap live native guards before scheduling: viewing/not stopping/not shutdown; owned profile/anchor; current stage identity and anchor equal the validated driver; XR/viewport/display enabled; session handle and physical head device match the initialized connection. Validate current public head flags and finite rigid pose with the existing pure helper. Missing/invalid pose prevents any call. Lost session/head/device/profile/output/source identity follows the existing explicit-stop/no-autorestart path; ordinary flag-invalid gating must not silently add a new reconnect/teleport policy. No expensive runtime/schema/manifest validation, IO, GC, USD authoring or await in this callback. Guard reentrancy.

For an eligible received event call only `schedule_apply_viewport_navigation(0.0,0.0,0.0,0.0,0.0)` once. No camera/world setter, anchor reset, repeated teleport, head-to-ego transform overwrite or navigation input. Native call exception records the existing runtime failure and ordinary stop; do not retry/recenter. Minimal detached developer ownership/call receipts may be added to existing `get_status()` if required for independent observation; these are evidence of calls, not rendered-follow acceptance.

Exactly one initial teleport per connection is unchanged: `_anchor` and Calibration behavior remain the approved initial-view implementation. Navigation must neither invoke `_anchor` nor clear/reobserve Calibration to recenter. Physical head rotation/translation remains composed by native XR. If dynamic navigation needs any different alignment/settings/source operation, this conditional design does not authorize it.

`stop_viewing` first disables navigation eligibility, then releases the dedicated navigation subscription **before** `request_disable_profile`. Successful unsubscribe removes its reference from ownership accounting. Failed release records cleanup failure and retains the reference for existing release/retry handling, with all calls disabled; it must not be silently counted as zero or permit a new connection. Existing native-inactive wait, detach-after-inactive, compare-before-restore nineteen settings and shutdown ownership guards remain intact. Startup/partial-subscription failure, repeated stop and rerun must be idempotent; navigation-subscription acquisition failure uses ordinary stop without partially active unowned callbacks.

## Focused deterministic tests

Extend the existing Harness with a public message-bus test double/direct pre-sync member and captured subscription order, plus zero-navigation call receipts. Doubles verify lifecycle/control safety, not native carry.

Fixed proposed names:

1. `test_idle_navigation_uses_direct_presync_zero_deltas_once`: after existing output-confirmed initialization, exactly one direct-member/order-1 subscription; each eligible event has exactly one all-zero call; repeated ordinary updates do not duplicate it; no second teleport; expensive runtime/stage validation is not called from pre-sync.
2. `test_idle_navigation_gates_losses_and_preserves_initial_view`: no calls before initial view/output or for invalid head; session/device/profile/viewport/output/stage/anchor loss prevents calls and follows existing restart semantics; changing valid head pose is not overwritten or passed as navigation input. Verify the one-initial-teleport receipt and unchanged nineteen-setting tuple.
3. `test_idle_navigation_releases_before_disable_and_reconnects_once`: event order records navigation release before native disable, detach only after inactive, nineteen exact settings restoration, idle3/shutdown0; explicit reconnect acquires exactly one fresh subscription and one new initial teleport, with no stale callback call.
4. `test_idle_navigation_partial_failure_retains_ownership`: subscription acquisition/native-call/release failures stop safely, retain unresolved ownership and cleanup evidence, do not retry navigation or allow duplicate instance/start; successful retry cleanup cannot be relabeled before actually completed.

Retain all existing tests and historical pins. Reconcile only the exact approved live adapter pin in migration preservation test; no dual-hash whitelist or general exception. Root determines supplemental frozen obligation identities and provides trusted canonical digest; existing authority/history remains immutable.

## Affected independent validation and reuse

If approved and implemented, required deterministic readiness reruns first. Independent QA begins at failed AC5 XR-on carry using the already reviewed same-source ordinary reference and exact controls. The accepted candidate must perform the navigation refresh itself; no QA navigation setter/subscription may supply the correction. Verify actual moving driver/core/PhysX, public eye composition, genuine BEFORE/AFTER cockpit placement, preserved physical head offset/scale and one initial teleport, source/ISO/local-camera/disk/edit-target protections, exact nineteen settings restoration, navigation release-before-disable/callback cleanup and owned process deadline.

Reuse earlier valid manual head/metric scale/static/runtime evidence only to the extent not invalidated by this new recurring callback. Head-offset safety is affected and must be established from the new native composition/output observations; earlier manual inputs do not alone validate the callback. Do not request manual input without owner approval. Follow only the existing remaining reconnect/driver/head-loss/cleanup/scientific acceptance scope; no broad regression replay, new trial semantics or new cycle. Root/QA record explicit applicability of reused evidence and remaining NOT_EXECUTED checks. Whole-task PASS remains independent QA's decision.
