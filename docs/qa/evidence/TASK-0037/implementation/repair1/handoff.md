# Repair cycle 1 implementation handoff

READY_FOR_PRE_QA: YES. No native launch, staging, commit or artifact rebuild.

QA0 reproduced Exit XR erasing the disconnected-control warning while the
PC-authoritative trial continued. This repair changes only the Exit XR completion
handler in `clients/xr_participant/app.js` and adds one behavioral regression in
`clients/xr_participant/tests/projection_reliability.test.mjs`. Exact before/after
delta is `repair.diff`; QA0 source snapshots and evidence remain untouched.

Successful or failed media retirement now preserves non-media feedback. Where the
current feedback is empty or media-only, completion checks current uncertainty,
control session and connected status before clearing media feedback or showing an
XR cleanup failure. Current-owner/lifetime checks remain intact. No wording, trial
command, polling behavior, protocol, native or launcher changes.

The regression first failed against QA0 code (`regression-before.log`). It covers
30 combinations: warning present before/during delayed leave, success/failure,
disconnected/unknown/audit-failed/unconfirmed-stop feedback, unavailable control
without a callback repaint, current uncertainty, and healthy media-only feedback.
Existing clean Exit/reentry coverage remains unchanged. All cases assert no trial
commands; control-loss polling remains stopped and media-only polling remains owned.

`python docs/qa/evidence/TASK-0037/implementation/run_checks.py repair1 test_xr_projection_reliability`
passed both Python entries: 12 new projection JS cases plus all62 previous participant
JS cases (74 total). Logs/receipt are `../repair1-test_xr_projection_reliability.log`
and `../repair1-checks.json`. `git diff --check` passed.

No packaging identity was invalidated. `artifact-identity.json` independently
checks every bundled/recorded Python source against the existing build receipt and
confirms the candidate EXE, build receipt, installed EXE and simulator ZIP retain
their previous SHA256 bytes. The two changed browser/test files are not embedded
or represented as launcher build sources. EXE SHA256 remains
`4b37acdc60d3e2a3a294290ca3df86ebc8bd2b6944535f14cf8a7fb8366f485e`.
No unrelated suite or packaging build was rerun.

Blockers/deviations: none. Root must run the unchanged frozen gate and delegate the
exact QA0 failure-first check before any approval claim. This is not QA PASS.
