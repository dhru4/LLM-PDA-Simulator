# Cycle11 outcome and proposed next repair

Task7 remains incomplete. This proposal is not implemented and does not allocate another repair cycle.

## Confirmed progress

The three-file GUI-layer settings correction passes18 focused tests,503 Python tests,44 JavaScript tests, project/USD validators and build. Root and independent QA each passed the frozen105-obligation gate. QA reused the exact unchanged JavaScript checkpoint and reran the affected conservative command phases.

Fresh native admission established the approved scene and existing editor service,17 owned settings, existing empty GUI-layer dictionary after the typed write, nonfailed media ownership, selected `cloudxr-webrtc`, and the real Kit-owned49100 listener. This is an admission PASS subset, not complete native or Task7 acceptance. The listener bound0.0.0.0; do not describe it as loopback-only.

Manual enrollment redirected successfully. Root deleted the temporary proof without logging its contents. One participant Connect attempt followed at `?dev=iwer`.

## New failures

1. **Participant control connection — exact cause UNKNOWN.** On2026-10-08 at6:13 p.m. Pacific, the page showed Simulator unavailable and then Connection lost, with no catalog. Native media remained healthy and the simulator stayed EMPTY/IDLE. No selection, preparation, lifecycle mutation, Enter XR, or media signaling attempt occurred. Saved DOM alone cannot identify whether hello, status, catalog, response validation, or connection closure failed. Do not label this as a TLS/authentication failure or as recurrence of the earlier CloudXR signaling failure without evidence.
   The grant still had103 seconds remaining when QA stopped the session, so absolute grant expiry is excluded for this attempt. No actual control response or close code was captured.
2. **Shutdown callback — concrete AttributeError.** At6:14:44 p.m. Pacific, `ParticipantExtension.on_shutdown.finished` accessed `self.gateway` after that attribute was absent. The media stop task had returnedTrue, but the callback threw instead of completing its guard-release logic. Natural process exit and successful resource assertions do not make this clean shutdown PASS. The original traceback is preserved in QA11 `browser_run/console.log`.

## Proposed scoped repair

1. Diagnose the control failure using bounded, developer-only observations at bootstrap, WebSocket open/close, validated hello, status and catalog boundaries. Reproduce from existing evidence or a deterministic fixture first. Record only fixed stage/reason enums, safe close codes, protocol version and request type; never grants, cookies, raw authentication frames, scenario paths, or arbitrary server errors. Keep TLS, authentication, protocol validation, rate limits and current deadlines unchanged. Correct only the demonstrated fault.
2. Make shutdown completion independent of attributes Kit may remove from the extension object. Review the supported extension teardown contract, capture the necessary stable ownership/cleanup facts before returning from shutdown, and release the active guard only after verified success for the same owner. Preserve cancellation/error reporting and failed-cleanup ownership; do not use missing attributes as implicit success or swallow the exception. Add a deterministic test that removes the instance attributes before the asynchronous completion callback runs, plus failure/cancellation and re-enable coverage.
3. Run affected tests and the unchanged frozen Pre-QA gate, then independent QA. Reuse valid unrelated evidence through its existing dependency map. Revalidate native shutdown for the changed extension and the failed control boundary before continuing to catalog/select, IWER entry, simulated head-look/pinch, PREPARE/START/completion/RESET/EXIT-ABORT/reconnect, actual decoded cockpit/highway imagery in both views, separate installed Meta native validation, and remaining edge/security/confidence checks.

The earlier QA8 CloudXR signaling failure remains unresolved because this attempt never reached media signaling. Preserve the working typed GUI settings repair, accepted tasks, all original failures and cycle history. No participant wording, scientific behavior, USD/physics, vendor code, transport architecture, or governance change is proposed. Full PASS is still required before commit/push; Task7 must not merge before manual acceptance.

Final independent QA11 is FAIL. The96-file seal is `ab42aa64796b6662226fc5e8388085c3ab48af7230aadf1d7a943d3e51c70cff`; Root independently verified all96 artifacts and51 source hashes. All owned processes/listeners and ephemeral credentials are removed, with no process kills. Runtime selection and prior GUI layers were restored; source USD stayed unchanged. The temporary enrollment proof is absent. Cumulative repair count remains11, latest allowance1/1; status HUMAN_REVIEW_REQUIRED and breaker TRIPPED. No additional implementation, runtime attempt, commit, push or merge is authorized by this report.
