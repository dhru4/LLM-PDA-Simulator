# TASK-0032 repair cycle1 implementation

READY_FOR_PRE_QA: YES. No QA verdict is issued by Implementation.

Only the approved two paths changed:
- `app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py`
- `tests/test_xr_interface_composition.py`

The production default captures the default-context active public viewport, its USD
context, viewport ID, context name, current stage ID and nonmissing frame handle. It
validates that target before and after awaiting the captured context's supported
`next_frame_async(viewport, n_frames=2)`. The unchanged five-second wait follows
native inactivity, owned anchor detach and conditional settings restoration. XR must
still be inactive after the receipt. Stage ID0 or replacement before admission is
allowed; midwait stage/target/context/handle loss or change fails cleanup. No alternate
renderer, cached-frame/update fallback, private API or new subscription is introduced.

The existing named media composition test now exercises the actual production default
with a public-API-shaped Viewport lacking next_frame_async. Its context waits for two
independently delivered matching frame receipts. It checks ordering, no early success,
foreign frames, original stage replacement/close, missing/expired viewport/context,
midwait stage/context/viewport/id/name/handle changes, render errors, real wait_for
timeout cancellation, explicit cancellation, complete child unwind and re-enabled XR.
The original external-setting preservation and single-anchor assertions remain.

## Validation and seal

| Command group | Exit | Seconds | Log |
|---|---:|---:|---|
| composition | 0 | 0.203 | `composition-final.log` |
| javascript | 0 | 0.203 | `javascript-final.log` |
| project | 0 | 0.141 | `project-final.log` |
| usd | 0 | 0.062 | `usd-final.log` |
| unittest | 0 | 80.485 | `unittest-final.log` |
| build | 0 | 0.359 | `build-final.log` |

Composition4/4, JavaScript33/33 (17 accepted+16 new), full Python484/484. Required
project/USD/full-unittest/build commands all exit0. JavaScript was unchanged and also
rerun freshly. Every frozen new method name remains unchanged. Initial composition-01
was interrupted with exit1 after a test-only AsyncMock side-effect incorrectly returned
an unawaited coroutine; corrected async test scheduling passed composition-02 and final.
Both original logs are retained. Production changes did not expand during that correction.

Before/after51-file checkpoint SHA256: `aaecc707effdce49c17b5eac2b327e4865fcc28e78e3a57c75ac3c141b59c1b2`. All51 hashes are identical across
the final run;49 unaffected paths match original checkpoint
`5d500ea9f0dd074baea39f9a4c264914303f26196b95816e5090280a68e68262`.
`scoped-impact.json` gives exact two-path before/after hashes; `repair.diff` is the
minimal delta reconstructed against the hash-verified prior candidate text. The original
checkpoint, full01/full02/final implementation, QA0 and accepted evidence remain intact.

Research approval SHA f17de9442c882f709412d1d8257963d2b2dbb8a7a2ad4d6293a87d8068ad6c85
and API receipt SHA72de2ec91f1f85e9035769f9f44118b0b223abd71e142fe674d61a7e7e98a9df were
read; no authority artifact changed. Frozen105 and Root-held trust-complete anchor digest
`5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a` remain read-only.
No gate, native/browser QA, install/trust changes, Git mutation or unrelated repair ran.

No implementation blocker remains. These are offline contract tests, not native frame
evidence. The public coroutine owns its vendor observer through local lifetime; this
repair does not claim an explicit native unsubscribe guarantee, all GPU/vendor task
drain, or immunity to external changes after receipt. Fresh native cancellation/repeated
shutdown, actual render delivery and natural exit remain independent QA requirements.
