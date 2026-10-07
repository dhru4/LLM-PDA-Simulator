# TASK-0031 QA3 profile provenance clarification

Read-only evidence clarification within the existing final cycle3. No production/vendor/settings/map/checkpoint/QA evidence edits, native run, additional repair cycle or QA verdict. Any reuse decision remains independently QA's.

**Finding:** installed `omni.kit.viewport.ready-1.0.9+00c488ae` uses `/persistent/exts/omni.kit.viewport.ready/shader_count` as a previous-run progress-display estimate. It is not the installed extension's first-frame readiness predicate. Its normal delegate cleanup writes a newly observed count, providing a concrete vendor-origin explanation for this changing profile value. This does not establish the exact writer in each recorded QA run or prove the complete profile harmless/equivalent.

## Exact installed meaning and paths

Package root: `D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/extscache/omni.kit.viewport.ready-1.0.9+00c488ae`.

- `config/extension.toml:49-50` declares shader_count default500 as an estimate of shaders to compile. Activity-progress display is enabled by default. Optional activity profiler/pump dependencies supply compilation activity messages.
- `omni/kit/viewport/ready/viewport_ready.py:29-46`, public `ViewportReadyProgressDelegate.setup_updates`, reads the persisted value once, starts its current count at0 and uses a nonzero prior value as denominator (otherwise1). It enables startup activity capture and registers an activity callback.
- Lines70-87, `activity_event`/`set_progress`, count matching HLSL compilation child names under a Ray Tracing Pipeline activity node, then set the UI progress model to current_count/previous_estimate and update its compilation label. This is observed callback count, not a cumulative lifetime shader count, compiler configuration or a guarantee of total shaders/remaining time. The estimate may differ between launches; source alone does not establish why the particular QA runs differ.
- Lines53-68, `destroy`, release the callback/UI objects and write the observed count to the exact persistent key. Cleanup can occur on normal first-frame completion or delegate destruction; its destructor also calls destroy. The installed extension's startup/shutdown paths create/remove this viewport loading delegate. Kit's documented persistent-settings autosave then explains why user.config bytes may change.
- Lines178-185,265-335: delegate completion destroys its UI; `ViewportReady` separately observes the actual USD `StageRenderingEventType.NEW_FRAME`. Its completion test checks the target viewport's frame handle, or legacy drawable availability. It does not compare shader_count/progress to a threshold. Thus the progress estimate does not decide first-frame readiness in this installed source.

## Scope and limits of causal evidence

Read-only `rg --follow --hidden --no-ignore` search of installed release `exts`/`extscache` in .py/.toml/.md/.h/.cpp found shader_count references only in the above ready source/config. The explicit package files were read fully for these paths. Repo `extension`, `app_exts`, `clients`, `tools`, `apps`, `tests` source search found no shader_count reference; app declarations only enable viewport.ready for loading information. No examined code path connects this value to StudyService eligibility, command/audit ownership, PlatformRuntime, scenario/Condition selection, physics, HMI decisions or scientific logging.

That is a bounded source finding, not proof of all possible consumers: compiled vendor binaries, dynamically constructed keys, custom delegates, broad settings snapshots and indirect UI/render scheduling effects were not exhaustively analyzed. The progress model and visible loading indicator do change; startup display/capture/performance observations must not be presumed identical. Actual render completion still requires its own fresh frame evidence. No runtime instrumentation of the vendor writer was performed.

QA3 `profile_settings_observations.json` identifies only this key as changed in fresh smoke/feature, with value digests rather than raw counts. Those observations are consistent with the installed cleanup writer but do not prove its exact invocation or complete configuration equality. Preserve complete before/after profile/runtime facts and all historical missing facts. This report authorizes no canonicalization, ignored key, narrowed dependency map, PASS_REUSED or retrospective PASS. QA must independently apply the existing harness, relevant evidence and approved authority; Research cannot make a settings exclusion safe by declaration.

## Exact provenance

SHA-256, paths relative to the installed package root:

| File | SHA-256 |
|---|---|
| `omni/kit/viewport/ready/viewport_ready.py` | `0af218b6639f21b30a45cd71277240e858bb6270d8f415166c903be41dca664d` |
| `omni/kit/viewport/ready/extension.py` | `9c3aa178d92bafe28cfac58b520439fd802506e8f91056e0995575af0bacf7f9` |
| `config/extension.toml` | `53b78280208c59ae03311811f88721cbbfb8f6b12ddc4ddb9ab8a30a44d22dda` |

Input `docs/qa/evidence/TASK-0031/qa_cycle_3/profile_settings_observations.json`: SHA256 `df169530f523e97e89769b295f39ecd9bbaa1999ead7c758f562eb3a8833a05c`. No raw profile/credential or vendor source is copied into this evidence report.

Official primary references: [viewport.ready1.0.9 Overview](https://docs.omniverse.nvidia.com/kit/docs/omni.kit.viewport.ready/1.0.9/Overview.html) identifies the exact extension version but provides little functional detail; [1.0.9 Changelog](https://docs.omniverse.nvidia.com/kit/docs/omni.kit.viewport.ready/1.0.9/CHANGELOG.html) records first-frame UI cleanup and activity progress history; [NVIDIA Configuration](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/guide/configuring.html) documents persistent settings and autosave. Exact shader-count semantics above come from the hashed installed source, rather than being invented from sparse public API documentation.
