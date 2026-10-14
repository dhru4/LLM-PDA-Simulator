# Existing TASK-0035 / XR Task8 — Mobile Hotspot design r1

**Recommended design: strict fresh Windows tethering On + ICS private adapter GUID + current IPv4/prefix. Current API qualification blocker: ICS getters deny this host's normal token.** This superseding research concerns Mobile Hotspot only. Root removes USB work; no USB code/requirements carry forward. Same branch/task; preserve earlier campus/Task33/34 evidence and Task7 Confirm/look-focus UNKNOWN. Restart is now expressly in current scope. Research made no settings/firewall/trust/application/process mutations, and read no SSID/password/key.

## Actual read-only host facts

The owner enabled hotspot and Ethernet. Authorised elevated-sandbox CIM readback shows:

- downstream Wi-Fi Direct virtual adapter GUID `1a2eab90-eb7a-441f-bd52-89c780cec042`, ifIndex5, Up, Virtual true/Hardware false, wireless physical medium9; preferred IPv4 **192.168.137.1/24**;
- upstream Ethernet GUID `e9ebadcf-e0b3-4969-881d-df3e5db72b5a`, ifIndex19, Up, physical Ethernet; preferred **10.31.60.196/24**;
- physical Wi-Fi ifIndex12 disconnected, its old10.251.41.98 address deprecated; other virtual/tunnel/loopback interfaces present.

These values are observations, **never constants in detection**. Existing physical-only v2 selector would choose Ethernet and exclude the hotspot. Do not weaken that LAN selector globally.

Explicit `C:/Windows/System32/WindowsPowerShell/v1.0/powershell.exe` works as PowerShell5.1.26100.9549 for WinRT projections. Calling `NetworkInformation.GetInternetConnectionProfile` then `NetworkOperatorTetheringManager.CreateFromConnectionProfile(profile)` reads **TetheringOperationalState On**, ClientCount0, with the above Ethernet upstream GUID. WinRT GetHostNames reports downstream192.168.137.1/24 with its exact NetworkAdapterId and IanaInterfaceType71, plus Ethernet type6. Default shell/PowerShell7 could not resolve WinRT types; production must explicitly select Windows PowerShell5, not PATH/pwsh.

Important disproved assumption: the two-argument CreateFromConnectionProfile(profile,adapter) getter returned On for **both** downstream Wi-Fi Direct and Ethernet. Therefore per-adapter On from that overload does not identify the actual downstream; never use that alone to authorise a candidate.

ICS `HNetCfg.HNetShare` exposes the documented getters, but EnumEveryConnection returns null and explicit EnumPrivateConnections.Invoke(ICSSC_DEFAULT=0) fails **E_ACCESSDENIED0x80070005**. Readback confirms SharedAccess/icssvc/Netman already Running. Explicit STA probe still returns null; this is not resolved by apartment selection. Sandbox require_escalated does not produce an administrative UAC token. No service start/stop was attempted. GetConnectionProfiles omits the hotspot downstream, so ordinary profile enumeration is not an alternative authoritative identity source.

## Minimum reliable selector

Use a new `tools/xr_demo_hotspot.py` with a fixed **read-only** Windows PowerShell5 probe and a pure injectable Python selector. The probe must collect fresh TetheringOperationalState, upstream profile GUID, enabled ICS public/private connection GUIDs/types, and current interface/IP scalar metadata. It must never call EnableSharing/DisableSharing, Start/StopTethering, ConfigureAccessPoint, timeout setters, access-point configuration/password getters, registry writes or network/firewall changes.

Require tethering state **On**, exactly one enabled ICS **PRIVATE(type1)** GUID and coherent public/type0 upstream (when available) matching current internet profile. Join that exact private GUID to current GetAdaptersAddresses/CIM adapter GUID/ifIndex and WinRT IP adapter ID. Require Up/preferred RFC1918 IPv4 with valid prefix and current locally bindable address; accept infinite address lifetime sentinel as established in Task34. Require Wi-Fi type71 and consistent Wi-Fi Direct virtual identity/wireless medium; accept this particular authorised downstream despite HardwareInterface false. Reject Ethernet/upstream, VPN/tunnel/loopback, unrelated Hyper-V/VMware, ambiguous/private GUID drift, missing state, transitional/off tethering, missing/duplicate/deprecated IP or stale facts. Adapter names and192.168.137/24 are never selectors. No heuristic fallback if ICS/On cannot be proven.

Use bounded hidden subprocess, absolute Windows PowerShell5 path, sanitized DLL/PATH, shellFalse, finite timeout e.g.10s, captured stdout bounded to64KiB, exact strict JSON and finite errors. No raw stderr/exception/network-profile names in logs. Run outside Kit thread. Recheck exact tethering/private GUID/current address before Kit spawn, failing if changed. No enable/configure hotspot or mid-trial rebinding.

**Qualification decision needed before claiming usable standard launch:** actual ICS private identity is not yet readable under the normal token. Root can authorise a narrowly scoped **read-only administrative probe** to qualify its GUID/API, and determine whether that permission can be provided by a supported small read-only helper. Do not elevate the whole launcher/Kit merely to inspect ICS. If a separate UAC helper is necessary, its sole authority is returning a nonce-bound current scalar probe receipt, with no settings mutation or arbitrary commands; explicitly approve that deployment choice before implementation. Do not substitute cached private GUID or description/subnet heuristics for fresh authoritative identity. A one-time cached GUID would not prove current private binding after hotspot restart.

Until that access path is qualified, a strict helper can only report **hotspot_detection_unavailable**, not silently choose the observed virtual adapter. Thus host facts prove hotspot is On and show likely downstream, but ICS identity qualification remains **BLOCKED_TECHNICAL_UNCERTAINTY**. No additional broad research is needed; next bounded action is the administrative read-only getter qualification or an explicitly approved supported authoritative alternative.

## Existing integration and minimal scope

Prefer existing v2 field `network_mode` accepting explicit `windows_mobile_hotspot` alongside unchanged `dynamic_lan_ipv4`; all other v2 fields unchanged. Installed sidecar/default mode becomes hotspot after Root-approved setup. Explicit old LAN mode remains available; hotspot mode never falls back to it.

Copy original configs only; bind both existing HTTPS/WSS to selected hotspot IP, derive authorities/origin and original permissions as Task34 already does, issue matching IP-SAN leaf using existing pinned mkcert/CA, show current enrollment URL and selected prefix. Reuse same HTTPS server/gateway/native bootstrap/CloudXR/lifecycle/auth. No fixed IP, another webserver, trial START, certificate bypass or science change. Error instructs owner to enable Mobile Hotspot themselves; launcher must not change it.

Proposed scope: new tools/xr_demo_hotspot.py + tests/test_xr_demo_hotspot.py; existing tools/xr_demo_runtime.py, tools/xr_demo_launcher.py (hotspot transport note only), tools/build_xr_demo_exe.py, tests/test_xr_demo_launcher.py, tests/test_xr_demo_packaging.py, docs/XR_DEMO_EXE.md. Existing LAN helper/Task7/server/bootstrap remain protected. Authoritative-probe permission helper, if needed, requires explicit additional scope approval; do not invent it implicitly. Root freezes final anchor after qualification/design approval.

Focused tests: require On+exact private GUID; permit its virtual Wi-Fi Direct candidate while rejecting upstream Ethernet/more attractive metrics and unrelated virtual adapters; no fixed subnet/name; changed IP/prefix fixtures; Off/transition/ambiguous/denied/null/malformed/oversize/timeout fail closed; infinite lifetimes valid; no mutation API/process or SSID/password getters; existing origin/auth/catalog/CA preservation; exact packaged helper/dependencies; runtime current-address recheck. Original four normal checks remain required.

Fresh QA requires actual hotspot candidate while Ethernet remains attached, original trusted HTTPS/WSS/native/URL and physical Quest page/auth connection when hardware available, no START; explicitly requested normal launcher restart and changed-IP fixtures; normal cleanup and preserved data/source. Observe whether a restarted hotspot changes GUID as well as IP. All unexecuted physical/permission checks remain blocking rather than inferred from mocks/local GET. Task7 input issue remains untouched. Conditional commit/push requires all requested checks; no merge/tag.

## Primary documentation

- [NetworkOperatorTetheringManager](https://learn.microsoft.com/en-us/uwp/api/windows.networking.networkoperators.networkoperatortetheringmanager?view=winrt-26100) and [CreateFromConnectionProfile](https://learn.microsoft.com/en-us/uwp/api/windows.networking.networkoperators.networkoperatortetheringmanager.createfromconnectionprofile?view=winrt-26100): operational readback, public/Wi-Fi private construction, documented capability/error limits. No mutator used.
- [INetSharingManager](https://learn.microsoft.com/en-us/windows/win32/api/netcon/nn-netcon-inetsharingmanager), [private enumeration](https://learn.microsoft.com/en-us/windows/win32/api/netcon/nf-netcon-inetsharingmanager-get_enumprivateconnections), [sharing type getter](https://learn.microsoft.com/en-us/windows/win32/api/netcon/nf-netcon-inetsharingconfiguration-get_sharingconnectiontype): authoritative private connection enumeration/type; actual host access denial is retained, not represented as success.

Research recommendation is exact but permission-qualified. No guessed identification or automatic administrator/settings action is authorised by this report.
