# XR Integration Task8 — host QA PASS, manual acceptance pending

Continue only on `codex/xr-task-08-demo-exe`; do not merge or tag before researcher
acceptance. Independent `qa_hotspot_repair2/final_verdict.json` is PASS for candidate
`992b2df5006919ea20db446e37595a1487ba2bfcf1286ffa0e343a60125fb447`.
Repair budget used2/3; no third product repair dispatched.

Double-click `D:/ov/XR Demo/LLM-PDA-XR-Demo.exe`. Windows Mobile Hotspot must already
be enabled, and the other device must join it. The installed external profile uses
`windows_mobile_hotspot`. Current observed address is192.168.137.1/24, but it is
detected anew and never hardcoded. HTTPS19444/WSS19443 and the fresh trusted leaf
IP SAN/origin follow the detected downstream interface. No Ethernet fallback or
hotspot/network/firewall/trust configuration is performed.

The launcher validates existing pinned Kit110.3/CloudXR6.0.8, scene, extensions,
private setup and authentication. It opens the approved scene, waits for a valid
initial viewport target, then the original two targeted rendered frames before
showing the participant URL. No select/PREPARE/START occurs. Use the displayed URL
on the other device, then Reveal enrollment proof locally and enter it on the
unchanged enrollment page. Trust for the issuing CA must already exist in that
browser; do not bypass TLS warnings. Use the launcher Stop/close for normal cleanup.

The original startup blocker was a dead retained launcher lease. Verified dead
ownership now permits archival of only that lease while preserving the old private
run. Current leases record exact process creation identities. A second qualified
startup gap was invoking the original render-completion coroutine before its
viewport handle existed. Current live evidence shows absent handle becoming ready,
then exactly one completed original frame wait. Earlier bare assertion/drain and
repair1 exact target-failure causes remain UNKNOWN; no retroactive diagnosis.

Two fresh installed-EXE runs passed under a standard token with Ethernet active:
ready34.455s/33.633s, normal cleanup1.621s/1.835s, trusted IP-SAN HTTPS/WSS, six assets,
public enrollment/bootstrap/authenticated v4 hello/status/catalog, GUI connected,
EMPTY/paused/no trial. No owned process/listener/current run/lease remained. Old
run/archive, sentinel and14810 protected source/evidence files were unchanged.
Independent630 full tests,113 focused tests,91 Pre-QA obligations and all four
normal checks passed. Changed IP is covered by fixtures, not by altering Windows.

Bundled: Python/Tk, launcher helpers and runtime libraries. External: pinned Kit,
NVIDIA driver/GPU, accepted checkout/extensions/scene, original gateway/participant,
websockets12, CA/mkcert/private templates/profile/credentials. Private material is
outside EXE/source control. Setup/details: `docs/XR_DEMO_EXE.md`.

USB/ADB planning additions were removed previously; exact inventory remains in
`orchestrator/hotspot/removed_plan_inventory.json`. No USB dependency remains in
the implementation. All accepted prior XR/non-USB work and evidence are preserved.

Physical other-device/Quest page access, EnterXR and stereo were not host-QA claims.
These remain manual acceptance. Task7 post-ABORT/reconnect START Confirm/look-focus
remains UNKNOWN/unfixed; second pinch/START remains blocked or unexecuted. This
task neither repairs nor reinterprets it. No USD/physics/science/CloudXR architecture
changes, automatic trial, forced process cleanup, merge or release tag.
