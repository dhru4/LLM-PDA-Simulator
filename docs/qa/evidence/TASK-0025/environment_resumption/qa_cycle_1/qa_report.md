FAIL â€” TASK-0025 QA cycle 1 (2026-10-02).

ENVIRONMENT_ERROR. Required desktop full-shutdown smoke failed before XR startup.
Fresh independent frozen gate PRE_QA_READY (15 obligations), app validator, 17 foundation tests,
project/USD validators, all 347 regressions,normal extension build,and both actual-path dryruns passed.
No reused PASS checkpoint. Independent source normalization/protected scope/anchor checks passed.
Genuine XR packages now exist (core/UI109.0.0,CloudXR6.0.7); package resolution is not this failure.

Run 20261002T195023847Z-66df420f9606408ba3fd7af1098d4bc0 used actual repository desktop0.1.0,
Kit110.2.0+feature.342835.698af100.gl,simulator0.8.0. Accepted probe plus 11 extra observational checks
passed: repo app/module paths, scene/camera/stable prims,timeline play/stop,stage reopen/reset,
camera local-transform parity,sourceUSD unchanged,all approvedguardflagsfalse,desktopXRdisabled.
Normal full shutdown was exercised (app.fastShutdown=false), natural main exit0,stage close,
postquit/preshutdown andQAobserverrelease2->0 passed; this alone does not establish clean shutdown.

The unchanged wrapper no_unexpected_python_or_kit_errors assertion failed with 4 unexpected lines:
1. Installed omni.kit.dev.utilities.bundle0.2.1 on_shutdown extension.py:88 passes a bound method
   into remove_window_visibility_changed_callback; native API requires an integer handle.
   TypeError: remove_window_visibility_changed_callback(): incompatible function arguments.
2. Installed omni.kit.debug.python1.0.2 on_shutdown python.py:184 calls debugpy.log_to("").
   debugpy.configure already began logging at startup; server/api.py:71 explicitly rejects another
   log_to call. RuntimeError: logging has already begun.
Each exception also generated an omni.ext.plugin shutdown_extensions failure line. Full raw log,
1,015,668 bytes,is preserved. Graphics live-device refcount 9 and existing vendor object-reference
warnings also remain; QA did not dismiss those as proof of complete resource release.

Sampled OS owned-process/network evidence distinguishes loopback LISTENING sockets of the genuine
baseline debugpy child (127.0.0.1:3000 and 51730) from established HTTPS/telemetry connections.
No UDP endpoints were sampled. Immediate parent-exit snapshot included a transient owned telemetry
child; delayed identity-checked observation found0 remaining among 34 observed owned process identities.
No forced termination or cleanup of unrelated processes occurred. This is finite listener/process
observation, not an XR/world-command capability or native-handler isolation claim.

Strict tier progression stopped. XR startup, all 5 XR enabled/base/runtime-settings reuse, actual profile
states/current-profile/XRinactive, XR native shutdown, repeated startup and desktop-after checks are
NOT_EXECUTED. No XRprofile/session/headset, scientifictrial/recording, frontend/gaze/remoteTask2,
sourceUSDsave, packageinstall, productionrepair or sourcecode change was performed byQA.
This controlled preference/profile-off QA run does not validate saved-user defaults or hardware.
Candidate source/accepted baseline and external anchor fingerprints stayed unchanged.

Evidence: offline_summary.json; independent_scope_proof.json; candidate_fingerprints_final.json;
qa_verdict.json; actual_installed_xr_packages.json; shutdown_failure_proof.json;
minimum_failure_excerpt.log; runtime_wrapper_delta.diff; and desktop_before/<runID>/full wrapper,
probe,lifecycle,foundation observer,graph/settings,network snapshots and stable completekit_run.log.
Only a dated cycle1 resumption subsection was appended to task manifest section10; cycle0failure
and earlier implementation evidence remain intact.

Minimum external action: obtain official compatible fixes for both installed vendor packages, or a
separately researcher-approved baseline change. Both observed bad shutdown calls are unconditional;
QA established no supported configuration-only remedy. Preserve full shutdown and error gates, and do
not silently remove baseline dependencies or patch vendor code. Root owns investigation/routing.
