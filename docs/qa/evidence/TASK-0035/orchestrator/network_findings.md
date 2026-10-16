# Task35 network findings - Orchestrator

Investigation only, recorded 2026-10-13. No QA PASS or production repair claimed.

- User confirmed campus/work Wi-Fi, Quest IPv4 `10.251.48.69`, and exact typed URL
  `https://10.251.41.98:19444/participant/enroll`.
- User closed demo before inspection; absent listeners at that time are expected, not a startup defect.
- Host inspection: active Wi-Fi interface12, PC `10.251.41.98/16`, gateway `10.251.255.254`, Public profile.
- `netsh advfirewall show currentprofile`: Public ON, BlockInbound/AllowOutbound ordinary default.
- ActiveStore enabled inbound Public allow rules cover exact installed launcher EXE and pinned Kit
  executable, TCP Any with Any remote address; UDP companions also exist.
- Enabled inbound block-rule inspection found unrelated application rules, including MetaXR local
  sharing server, but none for this launcher's or pinned Kit's program path and no ProgramAny block.
  Those unrelated rules were not modified. GPO-store-only N/A output is not proof of local-rule blocking.
- Initial two-ping probe: timeout and local PC destination-host-unreachable, no Quest reply.
- User then explicitly confirmed Quest awake and connected. Repeat bounded command:
  `ping.exe -n 3 -w 1500 10.251.48.69`.

Repeat output at `2026-10-13T20:04:41.8348864-07:00`:

```text
Reply from 10.251.41.98: Destination host unreachable.
Request timed out.
Reply from 10.251.41.98: Destination host unreachable.
Sent = 3, Received = 2, Lost = 1
```

The two received messages were errors from the PC, not successful responses from Quest.
`Get-NetNeighbor -InterfaceIndex 12 -IPAddress 10.251.48.69` with explicit
`State.ToString()` reported `Wi-Fi / 10.251.48.69 / Unreachable`.

This strongly supports a network-neighbor/peer-path obstacle. It does not conclusively identify
campus AP isolation versus routing/association policy or independently establish the exact browser
error code. User's word "unreachable" is retained without inventing a Chromium error identifier.
No certificate failure or production source defect is established. Neither adding a duplicate allow
rule nor disabling TLS/firewall is justified.

User selected **Pause for campus IT**. Recommended IT check: authorized peer communication between
these devices, including Quest-to-PC TCP19444 HTTPS and TCP19443 authenticated WSS. Do not expose the
CloudXR loopback49100 proxy backend. Recheck current IPs when resuming; physical Quest HTTPS success
remains unverified. No app launch/stop, network change, certificate change, Git mutation, build or
production modification was performed in this cycle. Previous Task7 limitation and all earlier
evidence remain unchanged.
