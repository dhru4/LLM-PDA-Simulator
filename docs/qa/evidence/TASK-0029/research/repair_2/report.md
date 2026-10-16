# TASK-0029 repair2: reset phase investigation

**RECOMMEND_DESIGN_REVIEW.** The gateway's ordinary-update placement allows the unchanged ScenarioManager to advance a freshly reset trial once before the pending timeline stop takes effect. The smallest supported correction is to subscribe the gateway's existing bounded callback to `get_post_update_event_stream()` instead of `get_update_event_stream()`. Keep its existing subscription ownership, callback, dispatcher, host facade, protocol, lifecycle methods and work limits. No priority number, timeline commit, extra stop, repeat reset, delay timer or simulator change is required.

Root approved this exact phase-only correction after inspecting the native comparison and dispatched Implementation within repair2. This Research record supplies the diagnosis and references, not an implementation or QA verdict. Frozen r3 design/64 obligations and previous QA failures remain immutable.

## Evidence and cause

Cycle1's production JS/verified TLS RESET result was correlated ARMED, but three updates later the service reported trial time0.03313, cleared events, stopped timeline and front gap40.33. Research inspected the actual gateway startup subscription, dispatcher/Host RESET and unchanged StudyService -> PlatformRuntime -> ScenarioManager chain. `reset_all` requests timeline.stop, zeros trial time, resets traffic/ego/events and clears perception. `_on_update` subsequently increments time and steps traffic/perception whenever timeline.is_playing remains true. The gateway subscribes at startup, before the editor creates its ScenarioManager; both callbacks use the ordinary update stream with default ordering.

After QA confirmed cycle1 resource cleanup, Research launched a bounded native phase comparison using the accepted Kit110.3/Meta application, the scene and the editor-owned StudyService. It registered the ordinary diagnostic callback before creating the manager, matching the gateway composition, and a separate public post-update callback. Each callback invokes only the same `service.reset()` after a short real VALIDATION trial. This is direct phase diagnosis; it does not replace a production WSS round trip or independent QA. No production monkeypatch, lifecycle duplication, network listener or TLS credential was used.

Successful run: [native trace](phase_4a483db5a0db4d51aa3626d78a4f4a14/native.json), natural Kit exit0, [cleanup result](phase_4a483db5a0db4d51aa3626d78a4f4a14/quit.json). Source USD SHA-256 before/after is equal. Measurements are native observations; simulator frame counters describe callback observations, not physical timestamps.

| Observation | Ordinary update | Post-update |
|---|---|---|
| Immediately after reset | time0; timeline still playing; front z4420cm | time0; timeline still playing; front z4420cm |
| Next settled observation | time0.017264, exactly reset callback dt; front z4437.264cm; gap40.17m | time0; front z4420cm; perception gap null |
| Three later observations | same advanced time and transform, stopped timeline | time0, stopped timeline, empty events; prepared ego/front transforms unchanged |

The trace establishes a same-frame manager step after ordinary reset: the reset returns0 while timeline still reports playing, and the subsequent time equals that callback's exact dt. Post-update leaves no remaining ordinary manager step before the next frame applies stop. Front displacement is now measured directly in this diagnostic; cycle1 itself did not reach its transform assertion. Null post-reset perception is the existing cleared-history behavior, not invented gap data.

The first native setup attempt exited1 because the scratch probe used an incorrect RuntimeMode import. It released both subscriptions and closed the stage without saving. Its failed logs and exact executed probe are preserved under `phase_d22a6f8cedc04f7b9418aeb962c92d51/`; the corrected successful probe imports existing `runtime_mode.RuntimeMode`. An earlier sandbox process-inventory attempt failed before native launch. These are research setup failures, not independent QA cycles or production repairs.

## Supported API and local path

NVIDIA documents that timeline mutations take effect at a subsequent frame boundary and `commit()` executes callbacks immediately, potentially changing callback/thread assumptions. The recommended phase correction preserves normal deferred operation. [Frame integrity and thread safety](https://docs.omniverse.nvidia.com/kit/docs/omni.timeline/latest/FRAME_INTEGRITY.html).

The public [IApp reference](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/omni.kit.app/omni.kit.app.IApp.html) exposes post-update streams. Installed `kernel/py/omni/kit/app/_app.pyi:132` declares `get_post_update_event_stream`; installed `dev/include/omni/kit/IApp.h:225` forwards it to the RunLoop post-update stream. `AppTypes.h:94-112` specifies pre/update/post streams pumped in phase order. `KitUpdateOrder.h:61` identifies pending timeline-state refresh early in ordinary update, before default callbacks; its comments distinguish scripting before versus after USD update/render scheduling. These installed public files are hashed in [observations](observations.json), not copied into the report. No numeric priority from that header is proposed.

The stream API is deprecated in favor of Events2.0, but remains public, installed and already used by this project. The [official legacy mapping](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/guide/legacy_events.html) identifies its post-update equivalent. Changing only the existing stream accessor is smaller than an unrelated event-system migration. The callback consumes the fixed host phase; it never publishes, forwards or dispatches a network-selected Kit event.

The accepted local editor `_on_reset_trial` calls the same existing service reset without force commit, extra timeline ownership or a reset state machine. Native scripting via `next_update_async` also normally resumes later than default manager callbacks; installed Kit ordering documents that placement. These paths explain why local smoke can pass while an early ordinary gateway callback fails. Research did not exercise an actual UI click here and does not claim universal UI callback ordering.

## Exact repair and validation scope

Change only `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/extension.py`: select the public post-update stream for the one existing `GatewayOwner.update` subscription. Keep `create_subscription_to_pop(callback, name=...)`, normal default priority and existing unsubscribe/shutdown behavior. No changes to Dispatcher, Host, StudyService, PlatformRuntime, ScenarioManager, traffic, physics, science, accepted app/provenance, lifecycle receipts, wire schema, r3 report or frozen obligations.

Strengthen existing `tests/test_xr_gateway_lifecycle.py::LifecycleTests.test_shutdown_reenable_and_partial_startup_release`: test the actual `GatewayExtension.on_startup` composition with an injected public App/stream seam, asserting post-update is chosen, ordinary update is unused, exactly one subscription is owned, repeated shutdown unsubscribes once, and partial startup/re-enable retains fail-closed cleanup. Exercise before/after phase callbacks in a deterministic deferred-stop test fixture if useful, while retaining the native acceptance assertion. Avoid a test that merely scans source text for the accessor name. Existing bounded dispatcher cases stay unchanged.

Independent QA must rerun the exact failed production JS/verified TLS RESET round trip, observing time0, empty events, stopped timeline and prepared world transforms after at least the original three native updates. Preserve exact assertions and do not compare cleared perception to an invented valid sample. Retest related START/ABORT, local reset freshness, re-enable/shutdown and the remaining frozen feature/regression/adversarial cases. Post-update still has the same one-mutation/four-read bound and main-thread ownership; a command arrives for a later boundary, with no promised physical latency. Natural frame-boundary stop remains pending immediately after receipt as it did before; the correction prevents post-reset simulation advance.

## Provenance, cleanup and limits

[Observations](observations.json) records installed API/source hashes, immutable core comparison, repair1 checkpoint and native trace hash. Candidate comparison was recorded after Root's repair2 dispatch; a concurrent approved Implementation delta must not be attributed to this diagnostic. The repair1 checkpoint itself remains immutable. Research edited only its new evidence/probes and appended manifest section7; it did not edit production/tests or other manifest sections.

Both owned native attempts exited naturally, released subscriptions and closed stages without saving. [Identity-aware final child check](owned_cleanup.json) found all recorded telemetry/nvngx children already gone; none were killed and no unrelated/preexisting process was altered. No credentials/listener/trust-store change occurred. Actual ExperimentLogger output used unique synthetic `QA29_PHASE_*` identities, stayed in the existing research data location and was recorded by hash rather than deleted/overwritten.

This comparison establishes the phase cause for the observed configuration, not a PASS for Task29 or a full runtime security/regression qualification. No further Research runtime test is required. Orchestrator owns approval, Pre-QA rerun and independent QA routing; automatic repair count remains2/3.
