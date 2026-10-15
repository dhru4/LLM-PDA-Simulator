# TASK-0036 independent QA cycle 1

**Verdict: FAIL. Classification recommendation: ENVIRONMENT_ERROR.**

Stop tier: Tier 2 native smoke. Exact failed assertion: `bounded_normal_stop`.
No production defect is inferred from this environment/tooling failure.

## Executed evidence

- Independently authenticated canonical anchor SHA256
  `89798223fb80845d7fce86ed7eda0afb5b2fea6bf6499c264887a821d3830a89`, approval
  tuple, unchanged obligation equality and all 29 obligations: PRE_QA_READY.
  Evidence: `pre-qa-independent.json`.
- Independently checked exact untracked app_exts inventory and bytes against the
  accepted Task8 preservation file authenticated with handoff SHA256
  `c06a0d29ae5ef4d605fb63469bedc4fec564244083f999420dd6ac60199be246`:
  `preservation-audit.json`.
- All candidate source/build/served-route identities match implementation receipt:
  `candidate-identity.json`.
- Required four offline commands exit 0, 658 Python tests; focused JS wrappers
  executed through the independent gate and full suite. Gateway JS 17 tests pass.
  Evidence: `offline-results.json`, `offline-1.log` through `offline-5.log`.
- Exact rebuilt EXE SHA256
  `f97701a20669fc577c970efe403c9e834fcf8f190fe22946fe9abeb2f543d3ed`
  launched using explicit unchanged Task8 private profile. Kit110.3 native scene,
  service, gateway and media readiness all true; state EMPTY and timeline paused.
  No trial auto-start observed. Evidence: `exe_smoke/result.json`,
  `exe_smoke/bootstrap-ready.json`, `exe_smoke/samples.jsonl`.

## Failing scenario and tooling evidence

Run ID `7287e50bcbebe2596d8ed71cff1bd9ed`, Kit PID 3808, launcher bootstrap PID
4636 and GUI PID 3564. Native ready observed Unix time 1792038781.252963.
Expected: normal launcher Stop within the smoke observer's 600-second bound,
followed by clean owned shutdown. Observed: Computer Use `sky.get_window_state`
with screenshot/text stalled for 521.6 seconds; after recovery,
screenshot-only `get_window_state` stalled for 72.7 seconds. Both calls were
interrupted by root coordination. `list_apps`, `list_windows` and `get_window`
returned promptly. No UI Stop input was executed. The observer failed
`bounded_normal_stop` at 1792039381.4006853. Preserved original failure:
`exe_smoke/result.json`. Native scene/service control smoke checks and tiers 3/4
were not executed; strict tier stop applies.

After verified native cleanup, one freshly selected exact-window `sky.press_key`
Alt_L+F4 attempt also stalled for 359.7 seconds and was interrupted. Its completion
was not observed, so it is not a passing UI close test. Root subsequently cleaned
the exact remaining GUI/bootstrap processes; its evidence is
`../orchestrator/cycle1-gui-cleanup.json`. Final independent process inspection
finds all three PIDs absent. No more native UI attempts were made.

## Cleanup

Verified exact lease/run and process creation identities before writing the
unchanged owned `stop.json` contract through `runtime.write_exclusive`. This is
programmatic cleanup, **not UI Stop PASS**. Kit exited normally; the launcher
reported `stopping` reason `child_exit_zero`, then `stopped` at
1792039436.7173865. Kit process, run directory, lease and all reserved listeners
were absent. Evidence: `exe_smoke/programmatic-cleanup.json` and
`../orchestrator/cycle1-gui-cleanup.json`. Full raw current-run Kit and telemetry logs
are preserved as `exe_smoke/raw-*.log`; no matching `[Error]` or Traceback line
was found in the Kit log. No production/test repair, profile/key/ACL change,
trust/firewall change, Git operation or previous evidence mutation occurred.

## Unexecuted acceptance

Public browser enrollment/connect/Enter XR, actual decoded native media badge,
PC selection/preparation/START with active stream and WSS-only loss, native
head-view/warning/audio/reset/abort/completion, media loss/reentry/stale events,
and full affected runtime/edge regression remain **NOT_EXECUTED**. They block
PASS. Physical Quest manual acceptance remains researcher-owned.

## Proposed route (requires Orchestrator retry dispatch)

Resolve the native UI helper environment or avoid its blocked snapshot/input
path without changing acceptance: use the existing launcher
`--qa-stop-after-seconds` bounded normal `DemoWindow.stop('qa_timer')` path for
owned shutdown smoke and document UI Stop separately as unexecuted. Use scoped
QA-only native public StudyService/PlatformRuntime probes for basic control
smoke, unique logs and objective state. Only after smoke passes, use the
host-managed Chrome tab prepared by root for trusted browser enrollment and
IWER/native streaming feature checks, browser DOM/screenshots and exact source
identity. Browser capture capability alone does not establish authenticated
IWER/native integration. No new native/browser runtime was launched after this
failure. Browser authentication must remain within the host capability's normal
session or visible enrollment, with researcher entry if needed; do not import
filesystem-derived proofs or cookies into the browser. Root owns classification,
fresh readiness gate and counted retry.
