# Unsent NVIDIA support question — Kit-owned downstream audio

Installed stack: Kit110.3; `omni.kit.xr.cloudxr`6.0.8+109.0.2.wx64.r.cp312 (runtime6.0.8+356019602.c6eadece); `omni.kit.xr.system.openxr`109.1.0+00c488ae.wx64.r.cp312; CloudXR.js6.1.0; Windows; existing Kit-registered `cloudxr-webrtc` service. Browser stereo streaming has existing evidence; auditory streaming has no end-to-end evidence.

The installed CloudXR extension changelog says audio streaming is disabled by default since6.0.4. The release6 standalone runtime API documents boolean `audio-streaming` with defaulttrue and `nv_cxr_service_set_boolean_property`, applied before service start. The Kit extension's public config/Python/API files inspected do not identify an enable/readback seam for its already-owned service.

Please provide the exact supported Kit6.0.8 setting path or public method to enable and read back Windows downstream audio on the existing `cloudxr-webrtc` service, including:

- type/default, whether it applies to native and WebRTC factories, and effective-value readback;
- timing relative to profile/runtime start and whether a restart is required;
- public service ownership/access, if configuration uses the runtime C API rather than Carb settings;
- transient snapshot/restore and stop/re-enable behavior;
- system-speaker capture selection and browser CloudXR.js6.1 playback/gesture requirements.

We retain existing authoritative `winsound.PlaySound` playback of unchanged generated/hash-verified WAV assets. We need downstream capture of that output, without another service, private handles, binary patches, new control/audio transport, browser-resynthesized tones, or global default-device/security changes. No microphone/upstream audio is requested.

Primary references: [runtime configuration](https://docs.nvidia.com/cloudxr-sdk/release/6/usr_guide/cloudxr_runtime/runtime_mgmt_api.html#streaming-configuration), [Windows downstream capture](https://docs.nvidia.com/cloudxr-sdk/latest/usr_guide/cloudxr_framework/audio.html), [6.1 public SessionOptions](https://docs.nvidia.com/cloudxr-sdk/apis/cloudxr-js/6.1.0/api/CloudXR/interfaces/SessionOptions.html). Installed-source hashes are in `auditory-delivery-observations.json`.

This is reviewable request content only. Nothing was sent or uploaded. No auditory runtime attempt is proposed until the supported opt-in contract is established.
