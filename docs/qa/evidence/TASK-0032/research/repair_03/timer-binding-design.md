# TASK-0032 final repair03: native timer receiver

**RECOMMEND_DESIGN_REVIEW.** Automatic repair3/3, Research only. No source/test edit, browser fixture, native run or test execution. Preserve the repair02 candidate checkpoint `9524bd3f504e7639873b17b0b51926ca8e00a6a69a516e30480e3071ad6f89a0`, initial/repair/environment QA records and fixed105 obligations/anchor. Root approves Implementation, then gate and independent QA within this final cycle. Failure afterward has no fourth automatic attempt.

## Contract defect and evidence limits

app.js7 takes native setInterval/clearInterval as defaults, stores them in Object.assign on ParticipantApp, and calls this.setTimer at31 and this.clearTimer at27. This makes the ordinary JavaScript receiver the ParticipantApp instance. The [HTML timer algorithms](https://html.spec.whatwg.org/multipage/timers-and-user-prompts.html#dom-setinterval) use the receiver global's timer map for scheduling and cancellation. [WebIDL regular operations](https://webidl.spec.whatwg.org/#es-operations) require the receiver to implement the operation's target interface. ParticipantApp is not a browser global; the default-function call path conflicts with this contract.

The actual Chrome execution received catalog labels and then displayed unavailable/lost. The production catch discarded its exception. No captured Illegal invocation, error stack, exact failure clock or WSS close reason exists. This source/API defect is verified; attributing the complete observed flow or later socket close solely to it remains an inference. Absolute grant expiry was excluded by the retained119.237seconds at later stop, not by fabricated timing. See unchanged live_02/timer_contract_review.json and browser_failure_analysis.json. Observations/source hashes are sealed in this directory's observations.json.

## Smallest approved-scope recommendation

Modify only constructor timer defaults in `clients/xr_participant/app.js`:

```js
setTimer = globalThis.setInterval.bind(globalThis),
clearTimer = globalThis.clearInterval.bind(globalThis)
```

This is the public browser global receiver, including WindowProxy behavior. Explicitly injected functions remain the exact supplied objects and receive the same ParticipantApp method-call receiver as before. Do not globally bind Object.assign arguments or all injected functions. Retain existing callback,1000ms period, polling guards, generation checks, timer token, stopPolling, reconnect, dispose, feedback/copy, security, uncertainty latch, preparation and EXIT behavior. No new lifecycle, retry, interval, scheduler or exception-swallowing workaround is proposed. No production scope beyond app.js and its existing tests/app.test.mjs is justified.

## Meaningful regression inside existing test file

Exercise the **default** constructor path, which existing fixtures replace with permissive timer arrows. Expand `reconnect_reset_and_read_budget_never_auto_start` or add a focused case `default_timers_use_browser_global_receiver_and_injected_timers_remain_exact` in the same approved app.test.mjs. Temporarily replace globalThis.setInterval/clearInterval with strict ordinary functions that throw if this is not globalThis. Keep token/callback/delay accounting bounded; do not start real Node intervals. Restore the original globals in finally and avoid concurrent global-stub tests.

Instantiate ParticipantApp without either timer injection. Connect through the ordinary existing client/catalog fixture. Require empty success feedback, real entries, delay1000, function callback, nonnull timer and correct global receiver. Reconnect must clear its prior token and leave exactly one live timer. Exercise the recorded polling callback through refresh; disposal clears with the same global receiver, leaves zero tokens, and an already-recorded callback after disposal sends no refresh/mutation. Also retain the existing pending-connect/generation disposal case.

Separately supply normal-function injected timers; assert exact function identity and original ParticipantApp receiver. This prevents a broad fix that accidentally changes the injection contract. Under current source the strict-default path throws during interval creation and connect catches it: assertions on successful feedback/timer must fail rather than count the swallowed error as a passing test. Node's real timer tolerance and unchanged permissive fakes cannot prove this browser contract.

The specification plus source call path is sufficient for this narrow design, so Research did not launch an optional unauthenticated HTTPS proof fixture. Independent QA must freshly run the real trusted browser's default production Connect, observe live repeated status polling and cleanup/reconnect without unavailable caused by timer receiver, then all remaining original XR/media/control/edge gates. A Node contract test is not a claim of browser or Omniverse QA PASS. New Meta visual selection requirement is separately addressed in meta-browser-path.md; do not substitute IWER for it or infer that this timer correction proves media/hand support.
