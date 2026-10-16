# Cycle12 one read-only native + Node observation

The Root-approved frozen recipe executed exactly once. Supervisor, Kit and Node exited0. Native and client diagnostic outcomes passed independently; this is not formal QA or browser/headset acceptance. No source changes or second launch occurred.

Production v4 verified TLS results: hello35ms, status102ms, catalog102ms. Catalog contained1 entry. Both validated hello/status projections were reason=invalid_state, connected=true, ready=false, scenarioLoaded=false, consistent with the required EMPTY/IDLE admission. No identifiers/labels/raw response or credential was retained. Close1005 was observed after client disposal; it is not evidence for the historical browser close. Earlier browser control cause remains UNKNOWN.

Native admission observed17 healthy owned settings, cloudxr-webrtc, owned49100 listener and the same service/stage. Service before/after event_sequence0,time_s0,logger_active=false,sample_count0. The operational journal was header-only (1 line). All three native cleanup phases—disable, resources, stage_close—passed. The profiler was restored before cleanup. It retained128 records (32 per target), initial starts16–844ms; maximum gap among retained target records32ms, maximum duration16ms. Instrumentation cost94ms was measured. The record cap and clock quantization prevent claims about complete control-phase cadence or true zero-cost calls.

Kit Popen reported natural_exit=true (not force-killed), exit0; Node also exited0 without timeout. All33 retained child identities were already exited; inventory complete, zero gaps, zero cleanup errors, remaining_owned empty. The recorded shutdown used stage_close and normal quit; no owner assistance was requested by this helper. This is a bounded diagnostic shutdown observation, not full runtime acceptance.

After receipts confirm unchanged source51, global runtime manifest/DLL and persistent credential fingerprints; exact ephemeral private directory removed. Parent and child private ACLs validated without modification. Prior QA11 and v2/v3/v4 seals and the preparation seal remain byte-exact. No whole-app checks rerun because sources remain the validated d134d42947c2782d881ef50b371fc5b1d195b831c4f4517ae9e1e620ed8f4318 checkpoint.

Raw receipts are under control_observation_01/. Finite computed facts are in control-execution-summary.json. Root interprets the next step; this handoff makes no causal browser-failure or researcher-readiness claim.
