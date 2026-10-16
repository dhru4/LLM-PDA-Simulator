# Cycle16: package admission and profile provenance

**RECOMMEND_DESIGN_REVIEW — helper/environment evidence correction only.** No demonstrated renderer/source defect. No production, helper, settings, runtime or browser change by Research. Keep source54 checkpoint `db88bfcd967d2302438a14ccfe97e87563c7824ca39063a15fd05fff09d27c60`, QA15-warning seal `3288a1a1bd9f633a28642139a69e376e2015f25d32e932c5ff605ca90dc358ac`, original105 and supplemental13 authority intact. Current cycle16 is the one owner-authorized continuation; no automatic17.

## What the preserved failure establishes

`qa_cycle_15_warning/browser_run/bootstrap.py:15` compares the live renderer package ID/path;17 compares42 original file hashes;21 compares each of seven peer package IDs/paths/config hashes. Catching `AssertionError` without its line/operands loses which comparison failed. Earlier `validate_live_runtime(...,verify_configs=True)` raises RuntimeError for its explicit checks, so this observed exception narrows to the bare assertion branches but does not identify one. Startup names version1.0.4; that does not establish its full package ID or resolved path.

Exact isolated archive `c9e8e498e50e230a7de00ecdc724f30085ebdbaefaf18a67e59cbe956d5d8445` and metadata `6a7c843bb5a3a3d6d29c94b320cd6fa1609569d10e72ce49dff8942aced5f05f` match the Windows-release/cp312/00c488ae package. `config/extension.gen.toml` confirms release/windows-x86_64/cp312 and Kit110.3 build metadata. Post-exit42-file integrity is exact. This excludes changed original extracted bytes, **not** a different live resolver target, live-time hash, or peer mismatch. No alternative ID/path, suffix relaxation, package rebuild or upgrade is justified.

Public mechanism remains `get_enabled_extension_id`, `get_extension_dict`, `get_extension_path` on the existing ExtensionManager. NVIDIA's [Extension runtime information/examples](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/110.0.0/guide/extensions_advanced.html#runtime-information) document these and copying public dictionary data for lifetime safety. The accepted `tools/launch_kit1103.py:validate_live_runtime` already uses `package/packageId` and the same path/config checks; retain that convention. No registry sync, private API or extension mutation is needed for admission.

## Smallest helper correction

Create a new versioned helper under `implementation/repair_16/package_admission_helper/`, with `preflight.py`, `bootstrap.py`, `test_preflight.py`, and versioned `launch.py`/`prepare.py` adaptations. Preserve sealed predecessors. New single `--exec` entrypoint still performs strict admission **before** the unchanged native observer; no multiple-exec ordering assumption.

Persist a bounded named check **before comparison/raising**, including current phase, ordinal, passed flag, expected and actual approved operands. Check renderer enabled-ID/type; exact package-ID; exact resolved path; each42-file hash; and seven peers' enabled-ID, exact package-ID/path/config hash. Copy only these public fields; never dump the entire extension/settings dictionary. Record each scalar separately so compound failure cannot erase operands. Missing/malformed public values fail closed. File-read error retains only finite operation/exception class, not exception text/stack. Persist successful predecessor checks and first failed row atomically; do not substitute expected values for actual.

Bound at96 check rows/128KiB receipt, package IDs192 characters, trusted local package paths1024 characters, relative filenames256 characters, SHA-25664 hex characters. Reject oversize values with finite `invalid_operand` rather than truncating them into equality. Only fixed renderer/peer allowlist and frozen relative file list; no auth, arbitrary environment, runtime URLs, participant identity or payloads. Original exact equality/type/path/file pin requirements remain unchanged. Set `dont_write_bytecode` before helper imports; do not alter vendor bytes. False admission prevents observer, enrollment and all trial commands.

Supervisor polls the same failure receipt at the existing bounded cadence. On failed admission, retain it and allow ordinary public `app.post_quit(1)` up to30s; then identity-verify/terminate only the owned process if necessary using the existing supervisor mechanism. Always classify forced termination as failed cleanup, never natural shutdown or callback-release proof. This avoids waiting840s for a failure already known. Do not invoke private extension state, invent a new teardown lifecycle, suppress errors or claim package admission alone proves pixels.

## Profile drift: not reconstructable, not waived

Raw profile hash changed `4c9baa0c96e8581959ee401fee7894838165cfdb65c7041f895db410dc36ad65` → `6dde0398da1d5a7ddd0447520bddfdc765b978e400fe897eb525b67c068e0cc1`. QA explicitly confirmed only hashes were saved, not before/after JSON copies or a per-setting snapshot; Root knows no external before copy. Therefore the exact historical setting delta/writer cannot be established. A current file or earlier shader-count precedent is not proof of this change. Preserve UNKNOWN; do not claim harmlessness, restore/reset it, exclude it, or grant profile-dependent native reuse.

At next admission, freeze the actual current raw profile hash plus safe allowlisted parsed profile settings relevant to existing launcher/XR/media/render requirements; record which required values are absent and their source defaults. At runtime retain the corresponding public effective readbacks and exact required-value checks. Keep every raw profile hash in dependencies; no exclusions. Retain the current snapshot and after hash for the next comparison, with any safely recorded per-setting diff; never overwrite prior receipts. Do not emit unrestricted raw configuration or credential values.

Root can admit a **new declared current environment baseline** only after its current launcher requirements/pins are verified. Independently rerun affected native admission/view/warning/cleanup there; old native receipts cannot be reused across unexplained drift. Pure offline passes may be reused only where QA's exact dependency map independently permits. Fresh validation does not retroactively explain the historical delta, calibrate audio, or waive future drift. Another unsupported requirement mismatch is reported before acceptance.

## Required focused helper cases and continuation

- `test_exact_renderer_and_seven_peers_pass_before_observer`
- `test_identity_path_and_file_failures_record_actual_operand_before_stop`
- `test_missing_or_oversize_operand_fails_closed_without_full_dict_dump`
- `test_receipt_bounds_and_first_failure_preserve_predecessors`
- `test_failed_admission_never_enters_observer_or_enrollment`
- `test_supervisor_failed_admission_deadline_identity_and_forced_failure`
- `test_profile_raw_hash_retained_and_native_reuse_invalidated`

Freeze new helper/recipe hashes before execution and independently verify source54/package/peers/current profile. Continue only the affected warning qualification, bright text in both decoded views, unchanged source warning clear and owned cleanup. Native installed-Meta auditory listening remains separate after CloudXR cleanup; no CloudXR audio requirement, audio edit or tactile work. Owner now authorizes completing remaining Task7 gates if these pass; this focused recipe alone is not full Task7 PASS. New unrelated error follows report/plan/stop.
