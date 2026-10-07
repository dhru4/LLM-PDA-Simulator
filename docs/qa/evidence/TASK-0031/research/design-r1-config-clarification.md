# TASK-0031 R1 clarification: explicit v3 configuration composition

**RECOMMEND_DESIGN_REVIEW.** This is a narrow compatibility clarification within the approved21-path/20-test scope and99 frozen obligations. Original design-r1.md, external authority, existing tests, scientific rules and release gates are unchanged. No QA cycle/repair count is consumed; the blocker arose before initial QA. Research made no production edit or native launch.

## Exact finding

Protected accepted Task5 test test_xr_participant_lifecycle.py::test_participant_helper_chooses_v2_and_legacy_defaults_stay_v1 explicitly requires direct `extension.load_config(path)` to reject protocol_version3. Accepted v2 launcher rejection alone does not preserve this shared-loader default contract. Candidate load_config presently invokes general profile(), whose approved codec capability now includes3, thereby widening that default loader accidentally.

Keep general profile(3), GatewayOwner explicit3 and the new v3 protocol intact. Restore the loader default independently; never alter the protected test or remove v3 from the codec.

## Smallest explicit opt-in

1. Add strict keyword-only `expected_version=None` to existing load_config, preserving now=time.time and old call signatures. None admits only existing1/2; omitted config version still defaults1. The only new explicit pin admitted here is exact integer3; bool/other parameter values reject. `expected_version=3` requires config protocol_version exactly integer3, rejecting missing/1/2/True. Keep every existing private-path, size, exact-key, expiry and TLS-input check unchanged. No second permissive JSON loader or profile inference from filename.
2. GatewayExtension.on_startup reads a new local non-secret composition marker `LLMPDA_XR_CONTROL_VERSION`. Absent means default load_config(private_path); exact string `3` means load_config(private_path,expected_version=3); any other present value rejects startup. This marker is a profile selector, not authorization: the full private grant/TLS/origin/permission and wire subprotocol/envelope/session pin remain mandatory. Do not auto-opt-in merely because a parsed private file declares3.
3. Only the already-in-scope new tools/launch_xr_lifecycle.py supplies marker3 around its existing gateway.main(args) call. Preserve its current strict private config3 precheck. Save prior environment entry and restore exactly in finally, including absence, success/failure/exception/dry-run paths; no parent-process marker leak. Existing launch_meta_xr_simulator.build_child_environment copies parent environment, so the actual child receives the marker without changing accepted gateway/base/participant launchers. Manual local composition may deliberately set the same exact marker plus private3 config; missing/mismatched pin never downgrades to1/2.

Direct trusted GatewayOwner(config3,...) construction in new injectable tests stays explicit and valid; it does not change shared file-loader defaults or grant remote configuration authority.

## Exact implementation/test boundaries

Changes only approved gateway extension.py, new lifecycle launcher and existing new Task31 receipt/session-cleanup test files. No new source path, config JSON key, CLI passthrough flag, dependency, protected test edit or frozen-obligation weakening. Do not edit original R1 to hide the clarification.

Extend existing frozen test methods test_v1_v2_exact_contracts_and_v3_pin and test_static_public_logging_factory_needs_no_second_service_or_desktop_writer with assertions for:

- default loader missing/1/2 accepted and3 rejected; bad bool still rejected;
- explicit expected_version3 accepts exactly config3, rejects missing/1/2/bool/mismatched parameter;
- startup unmarked legacy default rejects config3, marked strict3 rejects config1/2, unsupported marker rejects;
- lifecycle launcher passes the exact marker into the delegated call and restores prior parent environment on return and exception;
- existing authenticated v3 composition stays pinned with no fallback; audit factory opens only for explicit3.

Run unchanged protected Task5 case and all new Task31/legacy suites, four repository commands and unchanged99-obligation Pre-QA. Independent native QA still required; no prior result is inherited.

## Evidence / assumptions

Read only candidate extension.load_config/on_startup, new lifecycle launcher, protected test lines61-69, scoped new Task31 tests, original approved R1 and the exact existing parent-environment copy at launch_meta_xr_simulator.py lines70-74. No new vendor/public runtime API assumption or scientific/governance choice. The extra opt-in narrows default behavior while retaining all approved explicit v3 capabilities.
