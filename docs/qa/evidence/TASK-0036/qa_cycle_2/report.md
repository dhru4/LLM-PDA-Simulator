# TASK-0036 independent QA cycle 2 / authorized retry 1

**Verdict: FAIL. Classification recommendation: ENVIRONMENT_ERROR.**

Blocking test: `trusted_browser_enrollment_and_native_media`. The researcher did
not complete the normal visible browser enrollment during this bounded run.
Required authenticated browser/native-media acceptance remains **NOT_EXECUTED**.
No production defect is inferred. Retry 1 was unsuccessful; 1 of 3 retries has
been consumed. Further dispatch and task routing belong to the Orchestrator.

## Fresh offline and trust validation — PASS

- Independently authenticated supplied anchor canonical SHA256
  `89798223fb80845d7fce86ed7eda0afb5b2fea6bf6499c264887a821d3830a89`, exact
  approval tuple and obligation equality; all 29 frozen obligations passed.
  Evidence: `pre-qa-independent.json`.
- Exact preexisting app_exts inventory and accepted Task8 bytes independently
  authenticated using supplied preservation SHA256
  `c06a0d29ae5ef4d605fb63469bedc4fec564244083f999420dd6ac60199be246`.
  Evidence: `preservation-audit.json`.
- All source files, artifacts and served-asset input identities match the final
  candidate receipt: `candidate-identity.json` and
  `feature/candidate-after-smoke.json`.
- `python tools/validate_project.py`: exit 0.
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: exit 0.
- `python -m unittest discover -s tests -v`: exit 0, 658 tests in 77.25 seconds.
  This includes the focused participant JS wrappers; those were independently
  executed by the readiness gate as well.
- `python tools/build_extension.py`: exit 0; rebuilt ZIP still matches candidate.
- Exact three gateway JS test files: exit 0, 17 tests.
- Receipts and complete outputs: `offline-results.json`, `offline-1.log` through
  `offline-5.log`. No cycle 1 result was relabeled as freshly executed.

## Tier 2 smoke — PASS

`smoke-admission.json` pins the two independent component receipts.

**Exact EXE lifecycle.** The rebuilt EXE hash remained
`f97701a20669fc577c970efe403c9e834fcf8f190fe22946fe9abeb2f543d3ed`. It used the
unchanged existing profile with `--qa-stop-after-seconds 150`. Native Kit PID
12072 was created after approximately 132 seconds of preflight. Native readiness
arrived at approximately 149.5 seconds: expected scene/service/gateway/media all
ready, state EMPTY, timeline paused. The existing timer then invoked the normal
`DemoWindow.stop('qa_timer')` path. Kit, run, lease and reserved listeners were
released. The exact remaining idle GUI/bootstrap processes were cleaned only
after native cleanup was verified. This is timer-path validation; physical UI
Stop/Close remains NOT_EXECUTED. Evidence: `exe_smoke/result.json`, `gui.json`,
`preflight-processes.json`, `bootstrap-ready.json`, and complete `raw-*.log` files.

**Native public service controls.** A separate fresh run used the unchanged
DemoController's existing injectable Popen seam, an explicit QA-only `--exec`
wrapper, and the unchanged native bootstrap. No production source was patched.
Actual Kit 110.3 loaded `scenes/highway_v4_physics.usda` and the existing editor
StudyService. All 13 native checks passed: media owner readiness, EMPTY/paused
baseline, public `prepare_trial` and `prepare_warning`, START, native time and
ego/traffic motion, exact RESET after three updates, ABORT, log finalization, and
preservation of prior log hashes. Scenario was the unchanged
`m8_condition_demo`; condition was unchanged `no_warning_control`; mode was
VALIDATION. Synthetic identity was unique to this run.

At the movement sample, simulation time was 1.013186 seconds and reported ego
speed was 0.31 m/s. The ego world translation advanced from Z 0 to
10.508172988891602 in stage units. RESET restored initial ego/traffic translations
within 1e-5 stage units and cleared event/HMI state. A second run intentionally
reused the same synthetic trial identity to verify the existing `_run02`
non-overwrite behavior; original archived hashes remained intact.

Run `04a8727ddd9855a7557b17f4892a449f`, Kit PID 28988 exited 0. Controller worker,
run, lease and listeners were released. Evidence: `service_smoke/supervisor.json`,
`native-checks.json`, `prepared.json`, `running.json`, `reset.json`, `aborted.json`,
`scientific-logs.json`, complete `kit.log` and `console.log`. No `[Error]` or
Traceback match was found in the native smoke Kit log.

## Tier 3 attempted; authentication dependency blocks acceptance

After smoke passed, a fresh source-composed GUI used unchanged DemoWindow and
DemoController behavior with the explicitly approved factory adapter supplying
only the existing Popen injection seam. The unchanged original bootstrap ran
with a scoped QA native observer. Launcher, controller and bootstrap bytes were
independently equal to accepted commit
`cdad92ab6631057588cf59c596640899f7fdee77`; their hashes are in
`feature/supervisor.json`. This composition is distinct from the exact EXE test.

The approved template already had development mode enabled. Existing credentials
retained their configured 900-second lifetime; the existing GUI timer was 600
seconds. No profile, credential, ACL, trust, firewall or scientific configuration
was changed. No secret or cookie was imported into the browser.

The trusted normal enrollment page loaded in host-managed Chrome tab 882454379:
`https://192.168.137.1:19444/participant/enroll`. Its initial screenshot and DOM
showed the proof field and Connect button without a security interstitial. Root
asked the researcher to use the normal launcher Reveal flow and enter the proof
directly in the page. Subsequent checks read the page URL only, not the input
value. The page never transitioned out of enrollment during the test window.

All 13 publicly accessible HTTP assets matched exact candidate hashes over
validated TLS. The protected IWER asset correctly returned 403 to an
unauthenticated request. Evidence: `feature/public-static-assets.json`. This does
not establish authenticated IWER execution or media delivery.

Native run `0c3196d14377ade51ffec74c6197166e`, Kit PID 11848, remained healthy,
EMPTY, event sequence 0, simulation time 0, timeline paused, logger inactive and
control disconnected throughout the enrollment wait. No trial action was sent.
Only the observer's finite finish action was executed before the timer. Evidence:
`feature/enrollment-blocker.json`, `enrollment-wait-observations.jsonl`,
`native-ready.json`, complete `samples.jsonl`, `action-001-result.json`, and
`native-result.json`. The observer's `failed:false` means that observation ended
without a harness error; it is **not feature acceptance PASS**.

## Required checks that remain NOT_EXECUTED

- Authenticated normal browser connect and Enter XR with actual decoded native
  CloudXR media.
- In-XR simulation plus one small accurate badge, with no menu/action targets.
- PC selection/preparation/START while streaming and during control-only WSS loss;
  accurate badge through loss, recovery, renewal and replacement.
- Genuine media loss, explicit reentry and stale runtime callback behavior.
- No automatic selection, preparation or START on actual XR entry.
- Native streamed head-view changes and warning/audio presentation.
- Full applicable runtime completion/reset/abort, re-enable and adversarial
  regression while streaming. Smoke tests do not replace these checks.

Physical Quest sensing, comfort and final acceptance remain researcher-owned.

## Final cleanup and route

The original 600-second GUI timer stopped the native run normally. Kit exited 0;
the run directory, lease and all reserved listeners were absent. The
source-composed GUI closed normally through its existing close path. Evidence:
`feature/supervisor.json`, `final-gui-receipt.json`, `cleanup-and-final-identity.json`.
Complete `feature/kit.log` and `console.log` remain preserved; no `[Error]` or
Traceback match was found. Root independently confirmed cleanup and protected
source preservation.

The browser enrollment tab is preserved with its handoff mark; any unsent input
was left untouched. Its stopped-run URL is no longer served. Resume requires
researcher availability for normal enrollment in a newly authorized run; no
automatic retry or new native launch was performed. Root owns BLOCKED routing
and any later dispatch. All offline and smoke PASS evidence is retained without
claiming the pending browser/media acceptance passed.
