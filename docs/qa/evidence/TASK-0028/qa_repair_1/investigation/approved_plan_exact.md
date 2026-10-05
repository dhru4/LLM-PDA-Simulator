# Task3 repair1: public settings-resolution diagnostic

2026-10-03 UTC. **RECOMMEND_DESIGN_REVIEW — diagnostic only.** Initial QA0 production rejection remains FAIL/API_ASSUMPTION_ERROR; this is the same counted repair1/3. No proposed production setter substitution, weakened exactFalse gate, source change or anchor change. Research made no runtime calls.

## Evidence and bounded hypothesis

QA0 `qa_verdict.json` identifies adapter extension.py175 rejecting the matteObject native getter before VR request. Native **before** was True/bool, Carb transient beforeNone. Rejected return, immediate post-set Carb readback and resolved location were NOT_CAPTURED. None of those missing facts is supplied by inference.

Concrete configuration difference: `tools/launch_meta_xr_simulator.py:51–59` appends only extension/autoStart/manifest arguments; `/xr/persistence/enabled=false` is absent at launch. Production sets Carb persistenceFalse later in `start_viewing` after XRCore/XRSettings singleton acquisition. Installed NVIDIA OpenXR `config/extension.toml` test args explicitly include `--/xr/persistence/enabled=false` before initialization; preserved Task2 launcher does likewise. Installed XRProfile Python wrapper caches persistence_prefix once by profile, but **that is not the native XRSettings resolution algorithm**. Its prefix guard passing does not prove native location equality. Late versus initial persistence configuration is a source-supported hypothesis, not established failure cause.

Candidate offline Harness.native_getter directly maps `(profile/persistent/key,vr)` to `/xr/profile/vr/key`; this assumes the disputed behavior rather than exercising native location/type resolution. Repair tests must represent divergent locations and types honestly.

## Exact supported public API

Resolved core109 source root: `C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.xr.core-15af871be4d33151/`.

`omni/kit/xr/core/scripts/xr_class_wrappers/xrsettings_class_wrapper.py`:

- line35 `SettingToken = XRToken | str | tuple[XRToken | str, XRToken | str]`.
- lines76–84 `set_setting(self, setting_token: SettingToken, value: SettingValue) -> None` delegates native. **Not exercised/proposed by this diagnostic.**
- lines95–105 `get_setting(self, setting_token: SettingToken) -> SettingValue` delegates native unchanged.
- lines124–136 `get_default_setting(self, setting_token: SettingToken) -> SettingValue` delegates native unchanged.
- lines160–170 `get_setting_location(self, setting_token: SettingToken) -> str` returns native setting location.
- lines172–182 `get_default_setting_location(self, setting_token: SettingToken) -> str` returns native default location.
- SettingValue includes int/float/bool/str/tuple/None. Preserve actual Python type; only `value is False` satisfies override acceptance. Neither0 norNone nor stringFalse is accepted.

Installed `test_utils/xr_vr_test_case.py:54–70` calls public setter with `(token,name)` tuples; `test_utils/xr_test.py:416–420` delegates those tokens to XRSettings. Correct tuple order is **(setting token, profile name)**, already used by production. Python wrapper adds no tuple/path normalization or cache: native owns resolution. Do not claim how `persistent` expands without actual location evidence. Profile wrapper `xrprofile_class_wrapper.py:35–50,95–102` independently caches prefix from Carb persistence state at profile construction.

Kit public header `D:/ov/kit-app-template/_build/windows-x86_64/release/kit/dev/include/omni/kit/xr/settings/IXRSettings.gen.h:122–138,267–285` exposes native location/default-location methods and returned strings. No C++ bridge/private interface is needed. Public documentation [Spatial settings/core concepts](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/development/core-concepts.html#xr-settings) and [API reference](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/development/api-reference.html) describe settings/profile scope; exact installed wrappers are authoritative for these extra location APIs on this pinned version. No broad inference from current docs' differing example prefixes.

## Minimal unchanged-candidate observation, for Root approval

QA-only collector on the main Kit update thread; no competing runtime, production monkeypatch, alternate getter, QA settings write, launch flag change, registry change, extra extension or vendor edit. Reuse exact initial launch/defaults/source/owner Meta3308. Hold automatic startFalse as in initial QA, open source through existing harness and invoke **production start_viewing once**.

Take detached JSON snapshot **A immediately before** production call. In one synchronous try/except/finally take **B immediately after return OR in catch before awaiting anything**. Production schedules async failed-activation restoration; snapshotB must occur in that same call stack before yielding, so it captures actual post-set state. Do not intercept `_set`, native getter or coroutine. Save original exception text/type/location as observed; rethrow or record independent failure after safe teardown rather than hiding it.

For each of exactly three `(profile/persistent/<override>,vr)` tuples, one snapshot records token/profile strings and actual typed values of native get_setting/get_default_setting; public actual/default location strings; Carb raw get at the two returned locations if bounded absolute Carb paths, and the fixed `/xr/profile/vr/<override>` candidate write path. Also record typed Carb persistence flag, profile.get_persistent_path(), runtime token actual/default locations and values (`persistent/system/openxr/runtime`), and tuple display token actual location/value. Maximum five tokens, two snapshots; no recursive settings inventory. Getters unavailable/raise/return unsupported type: preserve exact API error and mark fieldNOT_EXECUTED; no private fallback or coercion. Do not turn this snapshot utility into a replacement production check.

Correlate source root canonical serialization/disk fingerprint/edit target/authored ego-camera, native inactive state and candidate19 owned/readback settings/callbacks. If start unexpectedly returns successfully, snapshotB then **stop immediately** and await normal teardown; no stereo claim/extra capture. Otherwise await existing failed-activation teardown. Verify native inactive, nineteen actual prior values/absence restored, candidate3→0 on disable, QA collector subscriptions released, Kit natural exit and exact owned-child absence. Preserve owner frontend/registry, logs, exceptions and all Task2 fingerprints. No frame capture, Meta input/media action or later feature test in this diagnostic. Use existing bounded smoke/update/teardown limits and return evidence even on a getter error.

## Decision after actual data

1. If native location resolves outside permitted transient `/xr/...`, rawFalse differs from native value or default resolution remains selected, record exact result. Do not write through a native setter to an unverified persistent/stage/default location.
2. **Candidate correction to review only if evidence supports:** add child CLI `--/xr/persistence/enabled=false` before extension/native initialization, retaining all existing source/refusal/readback/cleanup checks. This matches installed NVIDIA startup test configuration and stays in the approved Task3 launcher file. No saved-default/app/vendor change. Verify actual native locations and boolFalse after production sets; no assertion that startupFalse alone fixes it before test evidence.
3. If direct Carb raw storage is not exactly boolFalse, diagnose that actual type/path/write observation instead; do not call it native caching.
4. If these reads cannot resolve the mismatch, return the concrete public API boundary for another supported design review within this same repair1. No speculative native setter or cache reset.

Any supported production change then routes Root review -> Implementation -> original frozen105 external-anchor PreQA -> independent QA. Scope stays six files; likely delta launcher, extension diagnostics only if needed, existing tests and user documentation. Tests keep original names and add cases for startup argv persistenceFalse, distinct public location versus Python prefix, actualboolFalse versus0/None/string, guard refusal before enable, and compare-before restore after failed activation. Frozen105/approval tuple/digest remain unchanged; meaningful tests are strengthened, never replaced by mocked PASS. Initial QA0 and missing-value evidence remain preserved.
