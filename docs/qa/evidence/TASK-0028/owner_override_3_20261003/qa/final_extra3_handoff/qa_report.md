# Independent Task3 additional-cycle3 verdict: FAIL

Tier3 migration baseline, first saved case `ego_automation_test / fixed_visual_only`, run `20261004T055830377193Z-51ef5ff7406c453d82e278f707745efd` / Kit6532. **REGRESSION_ERROR**, exact cause UNKNOWN. The prepared DriverCamera authored `exposure:iso=100` becomes an attribute without a default during ordinary desktop play (first observed trial1.60963s). Composed ISO100, local camera matrix and source disk bytes remain unchanged. Full retained post-ABORT and post-service-shutdown USD corroborate the authored-default deletion; this is not a QA reader equivalence or vehicle-transform comparison fault. Exact writer and Kit-version causality remain unproven.

The desktop uses its approved default `saveUsdAttributes=True`; neither XR adapter was enabled and QA issued only existing public simulator lifecycle controls, with no USD/settings/pose writes. [Exact raw source diff](prepared_to_post_abort_source.diff) and [signed typed evidence](qa_verdict.json) retain all source opinions, including normal motion changes, without accepting them through key matching.

Ordinary ABORT finalized the unique developer logs. All5 independent cleanup checks pass: service/logger shutdown, named callback release, disk closure and stage close. QA subscriptions2→0. Natural exit1 is the failed assertion outcome; all owned birth identities and endpoints disappeared at 5.219s after quit. Raw combined exit0/shutdown gate remains failed, with no forced termination or inferred process leak. OwnerMeta27884 and approved shared profiles were preserved. No native Error/Fatal/actual traceback entries were found.

Current candidate-only carry/reconnect scoped PASS and current desktop-after24-check scoped PASS remain valid separate evidence. Current affected30 tests/validators/Root161 and unaffected prior automated evidence are reused with their pins. No completed saved migration case is claimed: all12 complete-case criteria remain NOT_EXECUTED after this failure. Consequently overall Task3 is FAIL and not researcher-ready.

Prior history is immutable. This closes the same additional3 cycle; no new cycle, source repair, launch or commit is authorized. Route to Orchestrator HUMAN_REVIEW_REQUIRED at the protected-source boundary. Signed Independent Omniverse QA Agent /root/qa, 2026-10-04T06:02:29.367330+00:00.

Final preservation supplement: all1932 prior Task3,1273 protected and9 current candidate rows match their immutable expected hashes. [Machine receipt](preservation_after_failure.json). No further test or native action.
