# TASK-0017 manual backend acceptance

Use deterministic localhost/fake fixtures only. Do not enter or use a real provider credential.

From the repository root, replay the actual HTTP transport acceptance with the tested invocation:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File docs/qa/evidence/TASK-0017/qa_cycle_10/run_task_0017_probe.ps1 -Tier 3 -Mode http_loopback -TimeoutSeconds 300
```

Expected result: `TASK-0017 Tier 3 probe: PASS`. Confirm `wrapper_evidence.json` and
`task_0017_evidence.json` are both PASS, process exit is zero, no forced termination/unexpected error or
remaining Kit process is reported, `actual_json_http_connector_selected` is PASS, and all 16 checks pass.

Replay the remaining lifecycle/throttle acceptance with the tested invocation:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File docs/qa/evidence/TASK-0017/qa_cycle_10/run_task_0017_probe.ps1 -Tier 4 -TimeoutSeconds 300
```

Expected result: `TASK-0017 Tier 4 probe: PASS` with 9/9 checks. Verify the second rate request is rejected
inside the 60-second interval with one total transport call, no resource leaks remain, the delayed in-flight
result produces zero HMI after shutdown, and three extension disable/re-enable cycles leave zero external
workers.

The validated runs are `20260920T031706136Z-d265bd70d82a4dcbb60d691fe8cfb9a5` and
`20260920T031125181Z-823bd2a17cb440cab87fe97761fcf3bf`. The HTTP server binds only literal loopback on
an ephemeral port and is shut down by the probe.
