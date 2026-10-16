# Cycle12 implementation and diagnostic preparation

Production shutdown correction is READY_FOR_PRE_QA. The native control diagnostic is separately ROOT_REVIEW_REQUIRED_NOT_EXECUTED. No native/browser launch, grant generation, private configuration creation or profile preparation occurred. Control cause remains UNKNOWN; no control timing/deadline/transport behavior was changed.

The stable operational record owns the existing media/gateway resources independently of the IExt dictionary. Deferred completion and subscription closures retain stable facts rather than the cleared IExt instance. Only the same claimant, successful gateway shutdown and media result exactly True release the guard. False/truthy values, exception, cancellation, failed startup/no media and gateway failure retain resources and quarantine. Four new focused cases cover dictionary clear, failure retention, different claimant and duplicate completion/re-enable. Public 6/5/10 schemas stay exact.

Validation: 22 focused composition tests; 507 full Python tests; 44 existing JavaScript tests; validate_project; validate_usd_paths on the approved scene; build_extension. All six command exits were 0. Full Python ran 56.469 seconds. Source bytes were identical before/after validation; exactly the two approved paths changed and other49 remain exact. All raw logs, diff and comparison are retained under production/.

The compact diagnostic uses production InterfaceClient and the accepted installed ws adapter: one connection, at most hello/status/catalog, verified CA/hostname/Origin, no retries or mutations. Validated status projection is only reason/connected/ready/scenarioLoaded. A public owner-thread profiler records at most128 timings for four hash-pinned repository functions, nesting8, no frames/args/results retained, and finally restores the original None profiler. No growing observation file is written during that phase.

Preparation tests: 6 Python and 5 Node cases pass (exit0), covering actual public profiling, preservation/restoration on exception, nesting/time bounds, redaction, held-handle identity checks, private ACL validation, exactly three ordered reads, first-error stop/disposal, strict status schema, bounds and safe code projection. Initial 5+5 passing logs are also retained. Existing logger.status() supplies sample_count and service.trial_status() contains it under logger; this is read-only. Parent/child private ACLs are validated without Set-Acl; only owned ephemeral files are removed. Previously failing PowerShell5 cleanup is not reused: the successful held-handle pattern runs with PowerShell7, checks PID/creation/executable/hash before Kill, and keeps incomplete inventory explicit. Existing supervisor_v4 monitor/identity primitives are reused without modifying sealed evidence.

Native execution, client control result, shutdown, inventory completeness and process exit are separate facts in acquisition-summary.json. A native success cannot imply control success or runtime acceptance. Public scene/render/shutdown behavior remains subject to actual observation. The recipe preserves the existing approved launcher verify/profile preparation pattern; no HTTPS server/main/browser starts. The strict interface configuration requires an unused random enrollment_proof field, but no proof file or browser enrollment operation is performed. Root reviews exact scripts and recipe before any launch.

Source checkpoint SHA256: d134d42947c2782d881ef50b371fc5b1d195b831c4f4517ae9e1e620ed8f4318
Diagnostic freeze SHA256: c71ffe1ecbde2356de38755a2e892a3a09cec93c976d18742e094b41cb53319d
Recipe SHA256: 3ab7e45e2d2eecacf0005af0208fa6808571cf54da0d075b48d49d8bb48a4c77

Only approved production changes (bytes/SHA256):
{
  "app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py": {
    "bytes": 7146,
    "sha256": "fc19e83f2bd9e33b5d66521647494eab35d7762740dd388e991c71e404eea28e"
  },
  "tests/test_xr_interface_composition.py": {
    "bytes": 52307,
    "sha256": "0d3c35d7e6b99bb086402e7bc9b1a7d732a848f072a84d7a3bb5b206825b5a82"
  }
}
