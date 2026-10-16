# TASK-0035 — physical Quest HTTPS reachability investigation r1

**Current handoff: BLOCKED_TECHNICAL_UNCERTAINTY pending exact endpoint/network evidence.** This records read-only findings and a bounded diagnostic plan, not a repair or QA PASS. Root still owns effective firewall inspection and collection of the researcher's exact Quest URL/error/IPv4/network metadata. No production/environment/firewall/trust changes, app launches/stops, user-instance interaction, process investigation, enrollment/trial actions or reopening work were performed by Research.

Preserve all Task33/34 source/evidence/verdicts/checkpoints and counts; Task34's local endpoint PASS remains valid only for its executed scope and does not prove remote Quest ingress. Commit/push HOLD and no merge/tag remain. Task7 post-ABORT/reconnect Confirm/look-focus remains UNKNOWN, unresolved and out of scope.

## Observed facts supplied by Orchestrator

- User reports the installed EXE works, approved scene loads and streaming starts locally, but Quest Browser reports the address unreachable on the same Wi-Fi. Exact typed URL/error code and Quest IPv4/prefix/gateway remain pending.
- User confirmed a **campus/work Wi-Fi** network.
- Current PC Wi-Fi address is **10.251.41.98/16**, gateway **10.251.255.254**, active Windows **Public** network profile.
- User had already closed the application before Root's inspection; expected listeners were absent. This is not evidence of failed bind or app startup. Research did not relaunch or manipulate it.
- Root found effective-store enabled inbound Public allow rules for exact installed `D:/ov/XR Demo/LLM-PDA-XR-Demo.exe` TCP Any local port/Any remote plus UDP, and corresponding Public allow rules for exact pinned Kit verification/packman executable. Effective broad block/profile/GPO conditions are still being examined by Root. Thus there is no demonstrated missing basic Windows allow rule.
- Current installed candidate SHA supplied by Root is **b57a2cf4dfb8f202c2f72be85ef245cd9c427dc5bbf52451b3d430b021dadf63**; unchanged Task34 normal local trusted TLS/enrollment/control connection evidence is already preserved.

Do not infer campus isolation as confirmed from these facts. Same SSID and even equal IPv4 prefix are not proof of permitted peer communication. Do not infer TLS failure from the word "unreachable" without its exact browser error.

## Exact current transport architecture

The unchanged Task7 HTTPS ParticipantServer serves `/participant/enroll` and static assets on **TCP19444**, inside the packaged launcher process. It binds the dynamic selected physical IPv4 in copied private configuration. The participant browser's first page GET needs only that HTTPS listener and trusted TLS for its current IP.

After successful one-use enrollment, the ordinary HTTPS `/participant/bootstrap` response provides `wss://<same-IP>:19443/xr-control`. The unchanged participant client then connects directly to **TCP19443**, owned by the existing GatewayOwner inside **Kit**, with exact origin/subprotocol/authentication. Thus allowing19444 alone may load the page but cannot prove Connect. A blocked19443 cannot explain failure of the initial enrollment page GET, which precedes that connection.

CloudXR signaling follows authenticated HTTPS19444 `/participant/media/sign_in`, proxied by the original server to fixed loopback49100. Do not expose49100 externally or change media architecture to repair page ingress. Native/WebRTC media ports are a later separate acceptance surface and are not diagnosed by an enrollment page load failure.

No source defect has been demonstrated: inspected copied-config coherence, explicit IPv4 socket binds, HTTP Host/origin and bootstrap endpoint follow the existing accepted architecture. Do not rewrite it, add a proxy/tunnel/alternate gateway, bind all interfaces, disable TLS/auth, or blame Task7 input behavior.

## Bounded evidence needed before repair

1. Researcher supplies exact **entire displayed URL** and entire **typed URL**, including `https://`, current IP, `:19444` and `/participant/enroll`; exact Quest browser message/code; Quest IPv4/prefix/gateway and whether it is guest/enterprise Wi-Fi. No proof or credentials should be sent in chat/screenshots. A bare address/omitted port/wrong old IP is corrected in operator usage, not production code.
2. Root completes current read-only effective Windows policy review: active Public profile, default inbound/action, AllowInboundRules/BlockAllInboundTraffic equivalents, local rule merge/GPO, enabled Public/Any explicit Block filters whose Program is Any or the actual listener executable and whose TCP ports/address/interface/package/service/user filters cover19444 or19443. Explicit block wins over a competing allow. Preserve raw metadata/evidence, no automatic policy edits or Public→Private conversion on campus.
3. If current authorisation permits one fresh normal launch, QA—not Research—admits exact installed/source bytes and captures actual selected bind address, listener ports/PIDs and full executable image paths while ready. A historical ruleset or executable basename is not proof of the current actual listener owner. Verify local trusted GET on the displayed exact address, then the researcher's **physical Quest** attempts the same exact enrollment page. No enrollment or START is needed merely to test GET.
4. If ambiguity remains, one authorised second remote device on that same intended peer LAN can attempt the same trusted page. It differentiates Quest-specific trust/input from broader ingress, but cannot replace required physical Quest evidence. Neither ping failure nor PC self-IP GET is conclusive remote TCP ingress evidence. Any bounded packet/log capture requires separately qualified ownership and secret exclusion; do not capture authenticated bodies/grants or broadly sniff campus traffic.

No restart/reopening/repeated launch, stale lease recovery, stop-during-load or unrelated Task7 investigation is authorised. A fresh runtime must use normal workflow gates and preserve user-instance ownership.

## Symptom-to-action decision table

| Observation | Meaning supported by evidence | Minimum next action |
|---|---|---|
| URL lacks HTTPS,19444,path or uses old IP | Wrong endpoint; still verify actual latest URL | Use exactly the displayed secret-free URL; preserve TLS. |
| ERR_ADDRESS_UNREACHABLE | Browser reports missing/unreachable route; generic cause still unknown | Compare PC/Quest network metadata and permitted routing/AP policy. |
| ERR_CONNECTION_TIMED_OUT | TCP attempt received no timely connection completion | Correlate effective host policy and campus/AP peer-access policy. |
| ERR_CONNECTION_REFUSED | Connection attempt refused, often no matching live listener | Check actual ready listener/address/executable at attempt time. |
| ERR_CERT_AUTHORITY_INVALID / date/name errors | Server responded with a certificate, then trust/identity failed | Establish actual supported Quest trust for public CA cert/current SAN/time; never bypass verification. |
| Enrollment page loads, subsequent Connect fails | Initial HTTPS ingress works; control path is separate | Inspect direct19443 exact Kit owner/rule and WSS origin/trust/auth, no trial. |
| Host local GET works, multiple remote peers fail, effective firewall allows | Consistent with network routing/isolation; not independently proven | Obtain network administrator policy/log confirmation or authorised private peer LAN test. |

Chromium's official error list supports these distinctions; browser UI paraphrases must not be treated as exact error codes. CA-based host TLS success is not Quest CA trust evidence. Existing certificates/keys remain outside source and executable; only public issuing CA certificate may be provisioned to the headset through an authorised supported mechanism, never its private key.

## Repair / setup recommendation is conditional

**At current facts, recommend no production or firewall mutation.** Existing Public exact-program allow rules make another guessed Private rule unhelpful, and changing campus Public profile classification or disabling firewall would not be justified.

If later effective policy shows the precise ingress block, request a concrete administrator-approved repair scoped to actual listener **program + TCP local port + intended interface/local IP + authorised peer address/subnet + approved active profile**, with stable rule names, recorded before/after and exact rollback. HTTPS19444 belongs to launcher; direct control19443 belongs to Kit. Do not use wildcard executable paths, allow all programs/ports/networks, OverrideBlockRules, turn off protection, alter GPO or remove unrelated rules. Any explicit block or organisational policy must be resolved by authorised administration; a conflicting new allow cannot override it. A narrow setup rule is not a change to experimental/protocol architecture.

If campus AP/VLAN/client isolation is confirmed, source changes and Windows allow rules cannot repair policy upstream of the PC. Preferred setup is administrator-approved peer access for the lab's PC/Quest, or an **authorised private lab Wi-Fi/router network** that allows PC–Quest traffic. Both devices must join that network and use the launcher's current auto-detected IP. A private peer LAN fallback does not require a new simulator, cloud service, public Internet port-forward, VPN/tunnel, hardcoded IP, or TLS bypass. Do not automatically reconfigure campus/router policy. Actual allowed device setup is owner/admin-controlled; no assumption that a particular phone hotspot permits peer traffic.

If actual Quest certificate trust is the first failure, use the existing trusted issuer's public certificate through supported headset/browser management, with exact current IP SAN and device clock. Where the headset cannot support that local issuer, return the explicit compatibility limitation for a separately approved trusted HTTPS deployment design; do not introduce it within a reachability patch or ask the user to proceed through a certificate warning/insecure-origin flag. NVIDIA sample bypass options are not permitted by this repository's strict trust policy.

## Scope, tests and acceptance

No production-file scope is justified yet. Required current work is Task35 evidence/manifest research records and read-only diagnostics. A concrete demonstrated source/config/setup defect must be routed through Orchestrator design approval before Implementation. An eventual operator documentation change can describe exact endpoint/program/port/profile/isolation/trust setup after diagnosis; never overwrite historical reports.

Preserve normal validation and independently verified eligible unrelated evidence; do not replay Task7 behavior. If source changes become necessary, freeze exact affected test/obligation scope and run applicable normal checks. Environment-only policy/setup correction requires independently captured exact effective policy and unchanged source/artifact checks rather than a fake production test repair.

**New required endpoint acceptance:** the physical Quest Browser loads the exact current HTTPS `/participant/enroll` page on the intended network with proper trusted TLS, no warnings/bypass and no trial. If normal Connect is included by Root, execute unchanged enrollment/public bootstrap/direct authenticated19443 connection and observe authoritative nonrunning status, no START. Native/local-only PASS or second-device success alone cannot satisfy this Quest page-loading criterion. Record actual headset/browser/network combination and exact tested time/IP/error/outcome, without secrets. Existing user-launched application remains under user ownership until explicitly approved normal QA cleanup.

Task35 must not claim PASS while physical remote check or required trust is NOT_EXECUTED/failed. Commit/push remains held; no manual acceptance or merge/tag follows from this research.

## Primary technical sources

- [Microsoft Windows Firewall rule precedence](https://learn.microsoft.com/en-us/windows/security/operating-system-security/network-security/windows-firewall/rules): explicit block/allow/default policy and complete program path distinctions.
- [Microsoft New-NetFirewallRule](https://learn.microsoft.com/en-us/powershell/module/netsecurity/new-netfirewallrule?view=windowsserver2025-ps) and [Get-NetFirewallRule](https://learn.microsoft.com/en-us/powershell/module/netsecurity/get-netfirewallrule?view=windowsserver2025-ps): exact program/port/profile/interface/address filters and effective-policy readbacks. No mutation performed.
- [NVIDIA Meta web client connection prerequisites](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/clients/meta/03-connect.html) and [networking guide](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/networking.html): network/firewall/device trust prerequisites; stock sample ports and insecure shortcuts are not this repo's approved architecture.
- [Chromium primary error definitions](https://github.com/chromium/chromium/blob/main/net/base/net_error_list.h): unreachable, refused, timeout and untrusted-authority outcomes are separate.
- [Cisco Meraki client isolation](https://documentation.meraki.com/Wireless/Operate_and_Maintain/How_Tos/Firewall_and_Traffic_Shaping/Wireless_Client_Isolation): concrete vendor example that peer/VLAN isolation can block same-network traffic; no claim the current campus uses Meraki or this exact policy.

Conclusions about this host combine inspected architecture and Root-supplied observations. Campus isolation/firewall/TLS causes remain hypotheses until endpoint/effective-policy evidence decides them.

## Read-only delta — exact Quest endpoint and effective policy

The researcher has now confirmed the exact Quest URL **`https://10.251.41.98:19444/participant/enroll`** and Quest Wi-Fi IPv4 **10.251.48.69**. The typed endpoint matches the expected current launcher HTTPS address/port/path. A wrong URL/omitted port/old IP is therefore no longer the leading explanation. PC10.251.41.98/16 and the supplied Quest address lie within the PC's connected10.251.0.0/16 prefix; the Quest's own prefix/gateway and explicit error code remain unrecorded. Campus/work Wi-Fi is confirmed; neither shared SSID nor this address comparison establishes allowed peer traffic.

Root's current read-only effective policy review finds Public firewall ON with **BlockInbound,AllowOutbound**, its normal default rather than block-all. Enabled ActiveStore Public program-specific TCPAny allow rules cover the exact installed launcher and exact pinned Kit. Enabled inbound Block enumeration contains unrelated Private games/GCC entries and Public `D:/metaxr/ls_server/local_sharing_server.exe` TCP/UDP, with no launcher/pinnedKit or ProgramAny matching block identified. No firewall mutation occurred. These facts do not justify another guessed allow rule, changing Public to Private or disabling firewall. They reduce support for the initially plausible missing-basic-Windows-rule hypothesis; organisational/AP policy and actual live listener still require endpoint proof.

Root ran exactly two targeted PC-to-Quest pings. First timed out. Second returned **"Destination host unreachable" from PC10.251.41.98**, not a reply from Quest10.251.48.69. The Wi-Fi neighbor entry was observed State0, interpreted by Root as likely Unreachable. These are failure observations, not successful Quest reachability. Ping alone does not prove HTTPS failure cause, and local unreachable/neighbor failure is consistent with an unresolved on-link peer, sleeping/disconnected/stale-address device or WLAN isolation. It does **not** independently prove campus isolation or a TLS error. The Quest's awake/current association at those ping timestamps is unknown.

### Narrow recommendation from current evidence

**No production or firewall repair is demonstrated or recommended.** The next step is to qualify the permitted physical peer network, rather than broaden the launcher or weaken TLS. Ask the researcher to confirm Quest is awake and still associated with the intended Wi-Fi/current10.251.48.69 address when trying the exact URL; record the actual error code and network details. Do not repeat network probes indefinitely or treat the two failed pings as a software regression.

If these device facts remain current, obtain campus administrator confirmation that PC–Quest peer traffic on this WLAN is permitted (and, if approved, exact peer access for the lab). Alternatively the owner can choose an **authorised private lab peer Wi-Fi/router network** with both PC and Quest attached. No tunnel/public port-forward/CA-key transfer/insecure-origin setting or automatic network-policy change is needed. The unchanged dynamic-IP launcher already generates the selected-IP leaf/config for a fresh authorised run; no source patch is justified merely because campus peers cannot reach one another.

Once the intended peer network is established, Root may admit **one fresh normal native/HTTPS setup** under the existing workflow, then require the physical Quest to load the trusted enrollment page. This is endpoint qualification, not a reopening/repeated-launch behavior test. Actual ready selected bind and full listener executable/PID should be recorded for that attempt. If Quest instead reaches a certificate warning, that is a new precise device trust failure to resolve through supported public-CA provisioning; do not accept the warning or alter TLS. No enrollment/START is needed to establish page reachability.

The current investigation remains **BLOCKED_TECHNICAL_UNCERTAINTY** on the unresolved peer/device/network cause and required physical endpoint proof. Root may approve the bounded environment qualification plan; no Implementation production change, QA runtime action or counted repair was initiated by Research. Original r1 findings and old Task33/34 evidence remain preserved. Commit/push HOLD, reopening exclusion and Task7 Confirm/look-focus UNKNOWN/unfixed remain unchanged.

## Final r2 findings — awake Quest, unreachable on-link neighbor

At Root's recorded **2026-10-13T20:04:41.8348864-07:00**, the researcher kept Quest awake and connected. One further bounded read-only ping attempt still produced two **Destination host unreachable** responses from local PC10.251.41.98 and one timeout; no Quest reply. Get-NetNeighbor `State.ToString()` now explicitly reports **Unreachable** on Wi-Fi for10.251.48.69. This supersedes only the earlier uncertain interpretation of numeric neighbor State0 and reduces the sleeping-device explanation for this observed attempt. It preserves all prior failures/evidence.

Combined with the correct exact HTTPS URL, both supplied addresses within the PC connected /16, existing effective Windows Public program allow rules and no matching block identified, current evidence supports a **peer network reachability blocker**, with no demonstrated launcher/config/TLS/software defect. The explicit unreachable neighbor shows the PC could not resolve/reach that peer at this attempt; it does not identify the responsible campus AP/VLAN/security policy. Campus isolation remains a plausible inference requiring administrator confirmation, not a proven diagnosis.

Final recommendation: **no production, firewall or trust mutation**. The Orchestrator has asked the owner to choose an authorised private peer Wi-Fi/lab LAN for PC and Quest, or pause while campus IT permits/confirms peer access. Hold all further actions for that environment choice. Subsequent acceptance, once authorised, remains one current-IP fresh setup with actual physical Quest trusted HTTPS enrollment page loading; local-only evidence, pings or another device cannot replace that required endpoint. No reopening/restart/repeated test, tunnel, Internet exposure, certificate warning bypass, trial or Task7 behavior change is included.

Research is complete for this bounded diagnosis and recommends the above environment decision. Runtime/Quest endpoint remains unvalidated; TASK35 cannot claim QA PASS yet. No production edits, environment writes, application interaction or repair dispatch by Research; commit/push HOLD and all previous task limitations/history remain preserved.
