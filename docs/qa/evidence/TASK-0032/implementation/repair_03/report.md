# TASK-0032 final automatic repair3 implementation

READY_FOR_PRE_QA: YES. Implementation does not issue a QA verdict.

Exactly two paths changed:
- `clients/xr_participant/app.js`
- `clients/xr_participant/tests/app.test.mjs`

The only production delta binds the two constructor defaults:
`globalThis.setInterval.bind(globalThis)` and
`globalThis.clearInterval.bind(globalThis)`. Explicitly injected functions remain
exactly supplied, with their existing ParticipantApp method-call receiver. Callback,
1000ms period, timer token, polling/read guards, generation, reconnect, disposal,
copy, EXIT, preparation and all simulator/security contracts are unchanged.

The existing frozen reconnect_reset_and_read_budget_never_auto_start test now
exercises the constructor defaults with strict ordinary global timer functions.
No real Node interval is created. The test checks successful ordinary Connect and
catalog, exact delay/callback/token, one live interval after reconnect, polling
through refresh with no mutation, cancellation on dispose and no work from either
recorded callback after disposal. A finally block restores both original globals.
Normal injected functions separately prove unchanged identity and ParticipantApp
receiver. The original reset, pending-connect generation disposal, stale-confirmation
and no-auto-start assertions remain. No new case name or frozen obligation changed.

The same expanded test ran before the production edit:3 passes/1 failure, exit1,
with the explicit successful-Connect assertion seeing Simulator unavailable after
its strict receiver stub threw. After the one-line production edit it passes4/4,
exit0. Both raw logs and exact app/test/log hashes are retained in regression.json.
This is an intentional failing-before regression, not an unrelated repair failure.

## Final validation and seal

| Command group | Exit | Seconds | Log |
|---|---:|---:|---|
| app | 0 | 0.109 | `app-final.log` |
| javascript | 0 | 0.187 | `javascript-final.log` |
| project | 0 | 0.156 | `project-final.log` |
| usd | 0 | 0.063 | `usd-final.log` |
| unittest | 0 | 82.656 | `unittest-final.log` |
| build | 0 | 0.484 | `build-final.log` |

Focused app4/4, all JS33/33 (17 accepted plus16 Task7), and full Python484/484 pass.
All four required repository commands exited0. Every final command ran freshly on
sealed source; no prior result is relabeled fresh or independently QA-approved.
Before/after51-file checkpoint SHA256: `35ddb73bac4cb70764ef6e50c35dfdb7dce57d6ebbc5cdc0a62b1fe236bd98e7`; identical through validation.
All49 unaffected file hashes match repair02 `9524bd3f504e7639873b17b0b51926ca8e00a6a69a516e30480e3071ad6f89a0`, including both earlier
repairs. scoped-impact.json and repair.diff contain exact before/after source hashes
and the minimal patch. Prior implementation/QA/environment-resume evidence is untouched.

Approved Research design SHA1949087ce1e3b47925d59cbf3aff6778de6bfa42abd09c8265e27ca7c9f09ba4
was verified. Frozen105 and the read-only external trust-complete anchor canonical
SHA5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a remain unchanged.
No native/browser/Computer Use execution, readiness gate, Git, install/trust change,
or unrelated production/config/vendor/scientific edit occurred.

The actual Chrome exception and WSS close cause remain unobserved. The strict Node
fixture demonstrates the approved source/API receiver contract and repair only; it
does not establish the full cause of the earlier browser outcome or prove native
browser, Meta, IWER, hand input, decoded media, or overall Task7 acceptance. Root's
fresh readiness gate and independent remaining QA are required. No implementation
blocker or deviation remains. No source edits follow this final checkpoint.
