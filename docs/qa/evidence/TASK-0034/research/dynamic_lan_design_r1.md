# TASK-0034 — XR Task8 dynamic private LAN design r1

**Research handoff: RECOMMEND_DESIGN_REVIEW.** Proposed implementation, not QA approval. Research read repository/role/governance and relevant Task8 source/docs; no production edits, native application launches, process investigation or network/runtime testing occurred. Safe private inventory exposed only selected nonsecret path/network metadata and tool hash. Reopening/restart investigation, fixes and repeated launches are **out of scope** under the latest researcher correction. Original Task33 history/3-of-3 count and Task7 Confirm/look-focus UNKNOWN/unfixed limitation stay preserved; TASK34 is its separately authorized continuation.

## Existing code and observed setup

The Task8 controller already creates exclusive ACL-checked external run directories, copies Task7 configs, rotates finite grant/proof, invokes original validators/server/Kit composition, checks TLS through the approved CA, and stops exact owned resources. Change only endpoint discovery and private leaf/config construction inside that preparation boundary. No change is needed in original gateway/protocol/client/media/CloudXR/StudyService, fixed native bootstrap, scientific contexts, or shutdown/reopening behavior.

Current canonical setup is `C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8`. Its private profile references a LAN interface template whose HTTPS port is19444, control WSS port19443, both wildcard bind0.0.0.0, authority/origin using former IP10.31.60.196, and lan_approved true. This is metadata only; no current adapter/IP usability was tested by Research. Trusted public CA reference is sibling `XR-Task7/ca/rootCA.pem`; existing `rootCA-key.pem` and mkcert tool are present. Do not print or package their contents.

Exact existing mkcert tool: sibling `XR-Task7/mkcert-v1.4.4-windows-amd64.exe`, **4,896,256 bytes**, SHA256 **`d2660b50a9ed59eada480750561c96abc2ed4c9a38c6a24d93e30e0977631398`**. The launcher helper should pin this exact version/size/hash; no download, PATH search, upgrade, root generation, trust-store install or firewall change is needed or authorized. Installed EXE remains `D:/ov/XR Demo/LLM-PDA-XR-Demo.exe`.

## Minimal Windows discovery mechanism

Add `tools/xr_demo_lan.py`, exposing an injectable read-only adapter snapshot, deterministic candidate selector and bounded leaf issuer. Use stdlib `ctypes` with Windows system `iphlpapi.dll`; no PowerShell/Node command, Internet destination or third-party Python networking library.

Call **GetAdaptersAddresses(AF_INET=2)** with SKIP_ANYCAST|SKIP_MULTICAST|SKIP_DNS_SERVER plus INCLUDE_GATEWAYS. Use the documented initial15KB buffer/ERROR_BUFFER_OVERFLOW reallocation pattern, capped at three attempts and a finite allocation maximum (1MiB is sufficient policy); fail on other API errors. Define native structures from Microsoft SDK layout, with native Win64 alignment and explicit 32/64-bit/pointer types. Check returned structure Length before reading tail fields. Walk bounded lists and reject cyclic/out-of-buffer pointers in parser tests; no unbounded ctypes.string_at/wstring_at. Unicast nodes supply sockaddr family/address, prefix length and DadState. Snapshot plain bounded scalars, never retain native pointers after buffer lifetime.

For each candidate interface call **GetIfEntry2** with its InterfaceLuid (or InterfaceIndex, explicit zero-initialized complete MIB_IF_ROW2). This provides physical hardware/media flags that GetAdaptersAddresses alone lacks. An ifEntry failure is not permission to treat an interface as physical. Require operational Up, administrative Up/media connected, Type Ethernet6 or IEEE802.11 wireless71, TunnelType NONE, HardwareInterface+ConnectorPresent; reject FilterInterface, NotAuthenticated, NotMediaConnected, Paused, LowPower and EndPointInterface flags. Match LUID/index to the enumerated adapter. Adapter IPv4Enabled must be true and ReceiveOnly false. Defining the **whole** returned MIB_IF_ROW2 rather than a truncated struct prevents native buffer overwrite. ABI/layout tests and a read-only actual Windows adapter snapshot under Implementation/QA must independently qualify bindings before launching Kit.

Address policy: canonical IPv4 in explicit RFC1918 networks10/8,172.16/12,192.168/16, DadStatePreferred, finite nonzero lifetime/prefix valid for normal LAN (prefix1–30), excluding network/broadcast addresses. Do not rely on `ipaddress.is_private` alone, which includes addresses outside the requested private LAN use. Exclude loopback, link-local/APIPA169.254, unspecified0.0.0.0, multicast, public/CGNAT and IPv6. Accept only current preferred IPv4, not tentative/duplicate/deprecated/invalid entries.

Physical flags/type/tunnel rejection is primary VPN/virtual filtering. Add a bounded case-insensitive description/alias/name defense for explicit virtual/VPN families such as TAP/TUN, Wintun/WireGuard/OpenVPN, Hyper-V/vEthernet, VMware/VirtualBox, loopback, container/WSL, VPN and WAN miniports. Avoid relying only on the friendly name or broadly rejecting a physical USB adapter because its name contains a substring. Windows drivers report these properties; this is a practical filter, not cryptographic proof that every third-party driver is physical. Reject ambiguity/errors rather than fallback to a tunnel. Do not use socket.gethostbyname(hostname), enumerate arbitrary host addresses, parse localized ipconfig, or use UDP connect to8.8.8.8: those can select VPN routes and need not reflect LAN.

Selection policy: deduplicate candidates; prefer eligible physical adapters with a nonzero IPv4 gateway, then lowest **Ipv4Metric**, then Ethernet ahead of Wi-Fi only on metric tie, then stable adapter ID/LUID and numeric IP as deterministic tie-break. If one valid physical LAN lacks a gateway, it remains eligible for an offline same-subnet demo. Ipv4Metric is the interface metric, not total route preference; no route-table API is required for this narrow task and do not claim otherwise. Show selected adapter/IP in operator status/diagnostic scalar metadata. With two valid LANs the lowest metric is an explicit deterministic selection inference, not proof of which SSID/subnet the Quest joined. Quest must use the displayed network.

When there are no candidates, issue a finite `lan_unavailable` error before leaf issuance, credential lease or Kit. Before starting Kit, re-read only adapter metadata to confirm selected LUID and address are still preferred/physical and locally bindable. If it changed during preparation, fail `lan_changed`; do not reconfigure a running gateway, monitor/restart the app, or fall back to stale template IP. This task selects current IP for each fresh startup only.

## Explicit profile migration and preserved semantics

Keep exact v1 profile support with its existing static endpoint semantics, including explicit qa-local profile. Introduce exact additive launcher **v2** schema `llmpda_xr_demo_launcher_v2`, containing existing v1 fields plus `network_mode: "dynamic_lan_ipv4"` and absolute external `mkcert_executable`. The helper pins tool bytes in source; no caller-supplied tool digest permits arbitrary executables. Profile2 is explicit operator authorization for endpoint replacement; do not reinterpret v1 silently.

The Orchestrator/Implementation provisions the existing installed sidecar and canonical default private profile as v2 once, preserving an external before-copy/receipt. Thereafter the researcher edits no IP/cert fields. The template retains its approved catalog/context/ports/scientific/auth fields and is never rewritten at runtime. LAN mode requires both templates' lan_approved True. Do not turn a loopback-only or unauthorized LAN template into LAN silently. For this host the expected approved control origins is exactly the template interface origin; require coherent single-origin policy before replacement rather than silently dropping unrelated approved origins.

Within fresh **copies only** rewrite:

- interface.address and control.address = detected specific IPv4 (bind narrowly, not wildcard);
- interface.authority = IP:unchangedHTTPSport; interface.origin = https://thatAuthority;
- control.authority = IP:unchangedWSSport; control.origins = [newInterfaceOrigin];
- both certificate/private_key paths = fresh owned leaf/key;
- existing interface.control_config = owned copied control path; existing fresh proof/grant/deadline behavior unchanged.

Preserve every other field, especially protocol4, permissions/client ID/catalog/scenario/Condition/context/runtime mode/PREPARED/acknowledgment/media/development_enabled. Original strict load_config, certificate/key/CA/hostname validation, port reservation and existing HTTPS/WSS composition still decide admission. Trial identity is not incremented or inferred. No new gateway, route or auth/session system.

## Certificate issuance using existing trusted CA

In v2 before any subprocess require canonical private physical paths outside repo, owner/SYSTEM/Administrators ACLs, tool exact hash/size, and CA certificate path ending **rootCA.pem**. Derive CAROOT from that approved path's parent and require existing **rootCA.pem and rootCA-key.pem** there with acceptable ACLs and regular bounded files. Never create CAROOT. Validate CA public PEM as a trust input (ssl create_default_context(cafile=...)); snapshot exact CA cert/key file identities/digests internally and check unchanged after issuance. Key digests/contents are not logged. This prevents the tool's implicit missing-root path from intentionally creating a new CA and detects replacement; existing operator-controlled private directory protects the handoff.

Create only fresh leaf outputs inside the already-created exclusive run, with fixed names e.g. `lan-leaf.pem`/`lan-leaf-key.pem`; ensure neither preexists. Register both names in existing owned_files **before** invoking the tool so partial failed issuance can be cleaned by the original path-checked cleanup. Do not overwrite old leaf/CA/template files or introduce a persistent certificate cache.

Invoke only:

```text
<pinned absolute mkcert.exe> -cert-file <owned run>/lan-leaf.pem -key-file <owned run>/lan-leaf-key.pem <detected canonical IPv4>
```

Supply CAROOT=exact existing CA directory, shell=False, absolute executable/cwd, stdin/stdout/stderr redirected to DEVNULL, Windows CREATE_NO_WINDOW, finite subprocess timeout (e.g.20s), under existing frozen `child_dll_scope`/sanitized_environment. No `-install`, `-uninstall`, `-CAROOT` mode, CSR/client/PKCS12 option, network download, user-derived flag text or trust/firewall operation. A timeout applies only to this newly created owned issuer process; do not investigate or signal unrelated processes. Emit only finite tool/CA/issuance errors, never raw stdout/stderr or exception/config/proof/key payloads. Reuse original cleanup; do not change shutdown/reopening logic.

After success require both outputs are bounded regular physical files within the same admitted run and still strict ACLs; private key stays external. Call existing TLS pair-handshake/key/chain/time/hostname validator with selected IP authorities for both copied configs. This establishes SAN IP match and issuer chain through the exact configured CA, rejects wrong SAN/CA/missing/expired/mismatched key, and avoids adding cryptography/OpenSSL Python packages or private ssl parsing. Existing real trusted TLS GETs to selected IP must then pass. Do not claim browser trust from this local CA-based probe alone. Host and Quest CA trust remains existing one-time setup; CA key is never transferred. Generate leaf before issuing finite grant/proof so certificate work does not unnecessarily consume the900s enrollment lease.

The mkcert1.4.4 source makes root creation possible if rootCA.pem is absent, and issuance prints paths; these are why existence/unchanged checks and output suppression are mandatory. Its normal leaf mode with the existing CA does not install trust unless explicitly requested. No new CA is needed when only IP changes.

## Packaging and exact file scope

Approved scope proposal, **seven files**:

1. `tools/xr_demo_lan.py` NEW — ctypes discovery, pure selector and external leaf preparation helpers, no Kit references.
2. `tools/xr_demo_runtime.py` — explicit profile2 integration, finite errors, fresh-copy endpoints/owned leaf files.
3. `tools/build_xr_demo_exe.py` — include this new helper as third bundled launcher source, inspect actual module inventory; mkcert/IP Helper remain external.
4. `tests/test_xr_demo_lan.py` NEW — combined discovery/certificate tests.
5. `tests/test_xr_demo_launcher.py` — profile2/controller integration tests; original static/profile1 tests retained.
6. `tests/test_xr_demo_packaging.py` — exact third-module/source receipt and secret/external-tool exclusion checks.
7. `docs/XR_DEMO_EXE.md` — current auto-IP/leaf behavior and one-time v2 setup, remove manual IP rewrite/reissue advice and repeated-launch QA requirement for this scope.

TASK34 manifest/evidence plus ignored rebuild artifacts are administrative. Do not edit GUI/fixed native bootstrap, old Task33 records/evidence, Task7/source/governance or reopening behavior. Rebuilt EXE still bundles Python/Tk/stdlib and only launcher modules; no mkcert executable, CA/key/certificate/templates/run secrets. Windows iphlpapi system API and existing pinned mkcert are external dependencies. No new PyInstaller version or dependency graph beyond this helper/stdlib module collection; ipaddress/ctypes/subprocess already exist in bundle requirements.

## Exact proposed focused test names to freeze

New `tests/test_xr_demo_lan.py`:

- `test_select_physical_rfc1918_preferred_ipv4_over_vpn_virtual_and_apipa`
- `test_selection_gateway_metric_and_stable_tie_break_are_deterministic`
- `test_single_offline_physical_lan_without_gateway_is_eligible`
- `test_no_eligible_private_lan_fails_without_stale_ip_fallback`
- `test_native_adapter_buffer_bounds_cycle_and_required_length_fail_closed`
- `test_native_api_errors_and_if_entry_failure_never_admit_virtual_fallback`
- `test_win64_interface_struct_layout_and_native_snapshot` (read-only IP Helper, no Kit/process test; exact implementation known sizes/offsets independently checked)
- `test_changed_ip_updates_only_allowed_copy_fields_and_leaves_templates_unchanged` (inject two independent snapshots/copy inputs, **no launcher reopen**)
- `test_selected_address_change_during_preparation_fails_before_kit`
- `test_mkcert_pin_and_existing_ca_key_are_required_before_invocation`
- `test_leaf_command_is_hidden_bounded_pinned_and_has_no_install_flags`
- `test_ca_material_replacement_and_tool_failure_are_redacted_and_fail_closed`
- `test_partial_owned_leaf_outputs_are_registered_for_existing_cleanup`
- `test_real_leaf_ip_san_chain_key_and_wrong_ip_validation` (new owned external certificate fixture, existing CA or separately approved offline fixture only; no trust installation/Kit)
- `test_generated_leaf_acl_and_external_paths_remain_private`

Existing launcher suite additions: `test_profile_v2_dynamic_lan_is_explicit_and_v1_remains_static`, `test_dynamic_lan_preparation_uses_original_validators_and_preserves_catalog`, `test_dynamic_lan_failure_never_spawns_kit_or_https`. Existing packaging suite addition: `test_actual_bundle_contains_lan_helper_without_mkcert_or_ca_material`. Orchestrator may freeze discover targets for these three whole suites rather than individual methods. Real Windows/leaf tests must not merely skip on this delivery host; use admitted external private TEMP and no source writes.

## Validation and independent QA scope

Implementation runs all four normal commands plus focused suites, read-only actual Windows API qualification, real leaf TLS/ACL validation, rebuild/collection receipt and installed exact-byte admission. Offline changed-IP fixture proves coherent endpoint/SAN derivation without testing restart or reconfiguring network adapters. Freeze obligations/expected external anchor digest before dispatch.

QA independently verifies actual file scope/protected14,535 baseline hashes, frozen gate, fresh focused tests/build artifact/tool pin and private CA unchanged evidence. Reuse eligible unaffected old Task7/Task33 successes with exact current source/dependency/checkpoint facts, preserve failures; no blanket inherited PASS. Fresh native acceptance is **one** normal packaged launch from unrelated cwd/minimal PATH, actual selected physical IPv4 read-only evidence, exact pinned Kit/approved scene/service/gateway/media ready, paused EMPTY and no scientific trial logger active, trusted WSS+HTTPS on **that specific IP**, enabled displayed enrollment URL reachable on host with ordinary CA-verified request. Original templates and CA unchanged; leaf SAN matches selected IP.

Exercise unchanged normal participant enrollment/Connect through its public route/UI with fresh proof, authoritative accepted v4 session and GUI connection status, no select/PREPARE/START/trial. Do not bypass enrollment by injecting grant, call private app APIs or save tokens in URLs/storage/evidence. Quest device/EnterXR/stereo and Task7 Confirm/look-focus are excluded. If manual normal enrollment is needed, Orchestrator handles the authorized human interaction; do not infer acceptance. Finally one normal launcher-owned cleanup proves added leaf/key/config files released with unchanged existing cleanup. **No repeated launch, reopening/restart, stale lease recovery or stop-during-load investigation**. Relevant pure/offline errors are tested; runtime stops at first failing tier. No merge/tag before manual acceptance.

Limits: selected current physical LAN does not prove Quest is on it, WLAN isolation/firewall is open or browser trusts CA. Missing qualifying NIC/CA/key/tool fails clearly. Mid-session IP changes are not automatically followed. None of these limitations authorize stale-IP, VPN, insecure TLS or silent loopback fallback.

## Primary sources

- [Microsoft GetAdaptersAddresses](https://learn.microsoft.com/en-us/windows/win32/api/iphlpapi/nf-iphlpapi-getadaptersaddresses) and [adapter structure](https://learn.microsoft.com/en-us/windows/win32/api/iptypes/ns-iptypes-ip_adapter_addresses_lh): IPv4 enumeration, gateway/interface metric and native linked-list/buffer contracts.
- [Microsoft GetIfEntry2](https://learn.microsoft.com/en-us/windows/win32/api/netioapi/nf-netioapi-getifentry2) and [MIB_IF_ROW2](https://learn.microsoft.com/en-us/windows/win32/api/netioapi/ns-netioapi-mib_if_row2): LUID/index lookup and hardware/tunnel/media/interface flags.
- [Microsoft unicast structure](https://learn.microsoft.com/en-us/windows/win32/api/iptypes/ns-iptypes-ip_adapter_unicast_address_lh): preferred address validity/prefix metadata.
- [mkcert1.4.4 main.go](https://github.com/FiloSottile/mkcert/blob/v1.4.4/main.go), [cert.go](https://github.com/FiloSottile/mkcert/blob/v1.4.4/cert.go) and [official README](https://github.com/FiloSottile/mkcert): explicit output paths/CAROOT, IP SAN generation, existing-root vs implicit root creation, opt-in trust installation. Installed exact pin qualifies this proposed external executable.

The Windows selector/ranking/profile2/per-run construction is the proposed design inference from primary APIs and existing launcher boundaries. No researcher-controlled scientific change or additional protocol decision is needed. Root approves final schema/scope/tests before Implementation.

## API clarification — infinite static address lifetimes

Research's original phrase "finite nonzero lifetime" above was too restrictive and is superseded only for **Windows address lifetime** admission. Microsoft's [IP_ADAPTER_UNICAST_ADDRESS_LH documentation](https://learn.microsoft.com/en-us/windows/win32/api/iptypes/ns-iptypes-ip_adapter_unicast_address_lh) explicitly defines **0xffffffff as infinite** for both ValidLifetime and PreferredLifetime. It is a supported ULONG sentinel, not an invalid numeric value. A usable preferred static physical private IPv4 may therefore remain eligible with either/both lifetime fields at that sentinel.

Recommend exact plain-integer admission **1 <= lifetime <= 0xffffffff** independently for ValidLifetime and PreferredLifetime, preserving DadStatePreferred and every existing physical/private-address/filter/selection guard. Reject zero, negative, greater-than-ULONG, bool, float/NaN and malformed values. Do not require a DHCP lease or reject manual PrefixOrigin/SuffixOrigin. This clarification does not change finite subprocess, credential, native readiness or cleanup deadlines.

Add focused offline boundary tests in existing `tests/test_xr_demo_lan.py`: `test_preferred_static_ipv4_infinite_lifetimes_is_eligible`, covering both infinite and mixed positive/infinite fields; and `test_zero_or_malformed_lifetimes_are_rejected`, covering each field independently including zero, negative,0x100000000,bool and noninteger. Keep duplicate/tentative/deprecated/DadState failure checks rejecting even with infinite lifetime. These tests use injected native snapshot facts, with no runtime/network reconfiguration or reopening. No production edits, QA dispatch or repair cycle by Research; original report wording remains preserved for provenance.
