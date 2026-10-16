# XR Integration Task 8 — Windows demo launcher

Build artifact: `dist/xr-demo/LLM-PDA-XR-Demo.exe`. On this host the Orchestrator
installs the identical candidate at **`D:\ov\XR Demo\LLM-PDA-XR-Demo.exe`**, beside
the external `LLMPDA-XR-Demo.profile.json`. Double-click the installed EXE.
The artifact is a development candidate until independent Task8 QA passes;
manual researcher acceptance remains required before merge. No merge/tag is authorized.

Start/Stop can be used repeatedly in the same launcher window. Start and Choose
become available after that run's worker has exited and its owned lease is released.
Cleanup failure retains ownership and blocks another Start. Old run events and
optional QA timer callbacks cannot control or overwrite a newer run. Ordinary
double-click launches schedule no QA stop timer.

Live status and optional GUI receipts use paired Windows shared readers and atomic
ReplaceFileW publication; observers must open live snapshots with READ/WRITE/DELETE
sharing. The initial publication cannot overwrite another file. Replacement errors
are terminal, with no delete/recreate fallback or retry. Existing five-second health
freshness, TLS/authentication and credential expiry are unchanged. Bootstrap failure
diagnostics are persisted before attempting the failed status snapshot.

New Windows snapshot opens can briefly encounter missing-name or sharing errors
during an otherwise successful atomic publication. Only those CreateFileW errors
(2/32) may reacquire within one25ms QueryPerformanceCounter budget, at most8 attempts
with waits up to2ms. Every further attempt/wait checks that deadline, and a late
successful handle is closed and rejected. This runs on the worker. OS scheduling
can delay return; the budget bounds permitted further acquisition work, not real-time
Windows scheduling. No access-denied, post-open read/conversion, parser or health
failure is retried, and no old healthy snapshot is cached. Freshness still requires
the newly read snapshot's exact identity/types and wall age0..5s.

The existing optional `--diagnostic-output` receipt correlates events by generation
and records a fixed cleanup reason such as operator Stop/close, QA timer, child exit,
credential expiry, invalid/failed status or startup/runtime error. It excludes raw
exceptions and credentials. No default persistent log or new diagnostic UI is added.
If that exact read is rejected, the same stopping event can include fixed stage/
rejection and bounded open code/attempt/deadline/elapsed/age facts before cleanup.
This distinguishes acquisition failure from parsing, identity or time rejection
without recording paths, raw JSON or exception messages. Controlled tests prove the
open-collision path; the prior native incident did not record which2/32 occurred.
These repairs address demonstrated file/callback defects; the researcher's reported
physical-Quest delayed shutdown cause remains UNKNOWN pending observed acceptance.

The operator window validates prerequisites, opens the existing pinned Omniverse
XR application and `scenes/highway_v4_physics.usda`, waits for the existing service,
v4 gateway and native media ownership/listener, starts the original Task7 HTTPS
participant server, and shows the enrollment URL and remaining credential lease.
Before declaring media ready it waits for an initially available default-context
viewport, context, viewport ID and render handle belonging to the retained approved
stage. Missing initial fields remain pending within the existing startup deadline;
handle zero is valid. It then retains that exact target, rechecks it at task entry
and waits once for the unchanged participant `render_completion()` targeted native
two-frame check. Getter/type/foreign-target errors and changes after admission are
terminal; failed frame tasks are never retried or relatched. Scene/service/gateway/media
facts are revalidated after that check. The finite wrapper wait continues handling
status and Stop; it never substitutes update ticks or modifies the original media
shutdown/render limits. A timeout or changed viewport/context target blocks readiness.
Startup diagnostics contain only bounded presence/equality booleans, fixed phases,
attempt count and allowlisted exception class, with before/after failure observations.
They contain no raw viewport IDs, handles, objects, paths or exception messages.
The explicit dynamic LAN v2 profile selects the current physical private IPv4 and
generates a fresh matching leaf certificate from the existing private CA. The
displayed URL follows that address without manual IP or certificate edits.
The separate explicit `windows_mobile_hotspot` mode selects only this PC's already
active Windows Mobile Hotspot downstream address, even when Ethernet supplies
internet. Its URL, HTTPS/WSS binds and fresh certificate use that hotspot IP.
It does **not START, prepare, select, reset or abort a trial**. The existing
participant interface retains those explicit actions. Gateway starts inside the
existing participant extension during application startup; the launcher does not
create a second gateway or simulator.

When HTTPS is ready, open the displayed URL in Quest Browser on the same network.
Use **Reveal enrollment proof** locally and enter that proof through the unchanged
enrollment page, then Connect / Enter XR and operate the existing demo. The proof
is never placed in the URL, QR, source, executable, diagnostic receipt or logs.
QR is omitted. Authenticated connection status describes control-session enrollment;
native readiness does not establish decoded stereo, physical headset identity,
eye gaze or hand tracking.

**Stop**, closing the window, startup failure, expiry, or normal owned application
exit shuts down only the original HTTPS owner and the launcher-created Kit child.
The fixed local bootstrap verifies the retained approved stage, disables only its
original participant extension, and waits for the original media/native XR,
gateway workers/subscription/journal and audit ownership to drain. It directly
closes that owned stage without saving, progresses callbacks, then requests
`post_quit`. This automatic launcher Stop/close path avoids the open-stage save
prompt. Closing the Kit window directly retains Kit's original save UI behavior.
All cleanup awaits share a finite deadline within the configured child timeout.
Foreign/replaced stages or failed/quarantined drains are retained with a cleanup
error; they are never discarded or forcibly cleared. The launcher never kills Kit
by name or touches another application's process. If graceful shutdown times out,
the GUI reports a cleanup error, retains that run and lease, and refuses replacement.
Close the owned Omniverse application normally. On a later startup, the launcher
can archive an eligible dead retained lease automatically under a process-owned
Windows Global named mutex keyed to the canonical private run root. It requires
strict matching run/child evidence, conclusive dead recorded owners, no reserved
IPv4/IPv6 listeners or conflicting pinned application, and a second exact lease
identity check. Only the lease is archived to a new private filename with a bounded
recovery receipt. The entire previous private run remains byte-for-byte in place,
and none of its certificates or credentials are reused.

New leases record the launcher's PID/creation FILETIME and atomically add the exact
owned child's PID/creation FILETIME after spawn. Live/reused/unqueryable owners,
missing child proof (including a crash in the spawn/receipt gap), malformed or
changed files, access denial or conflicts stay blocked. Abandoned mutex ownership
does not establish a stale lease. The verified own onefile bootloader parent is
excluded from conflict checks; other launchers are not. No old process is killed,
adopted or signaled. Do not delete participant/audit data, archived leases or old
runs. Ambiguous retained state requires reviewed recovery; a dead PID alone is
insufficient authority for manual deletion.

Shutdown diagnostics copy bounded original public media/status/failure enums and
ownership/gateway/journal booleans/counts at fixed phases and distinct failure
predicates. They omit settings, paths, grants, IDs from protocol payloads and raw
exceptions. The first failure survives successful failure-path cleanup. These
facts aid independent QA; the earlier public-route assertion and drain cause
remain UNKNOWN until new evidence establishes them.

## One-time setup

For the installed hotspot demo, Windows Mobile Hotspot must already be On. Connect
the participant device to that hotspot through Windows' normal network setup.
The launcher does not enable, configure or stop sharing, request administrator
access, change firewall rules or reveal an SSID/password. Ethernet/upstream Wi-Fi
addresses are never substituted when the selected hotspot mode is unavailable.
The existing operator profile explicitly sets `network_mode` to
`windows_mobile_hotspot`; all other v2 fields remain the same below.

Keep the accepted installation, source checkout and pinned profile available at
their admitted locations. This EXE is installation-bound, not a portable Omniverse
distribution. Configure NVIDIA GPU/driver/native CloudXR requirements and the Quest
browser/device as documented by the existing XR setup. Kit remains exactly
`110.3.0+feature.371399.00c488ae.gl`, embedded Python `3.12.13`, native CloudXR `6.0.8`.
The existing Task7 `omni.kit.scene_view.xr` `1.0.4` package under
`logs/xr-task7-warning-runtime-qa15` must retain its approved 42-file receipt/hash.
The launcher verifies that unchanged receipt and inventory before adding its
existing extension folder. No upgrade, download or replacement occurs.

Provide existing approved Task7 control/interface **templates** and explicit catalog,
VALIDATION/PREPARED context, permissions and acknowledgments. Templates are complete
original Task7 JSON configurations. They remain unmodified; stale template grant/proof
values are replaced only in fresh private per-launch copies. There is no inferred
Condition, identity, scientific setting, catalog, acknowledgment or default study.

Store operator profile, templates, certificate, private key, issuing CA PEM and a
dedicated existing run directory outside the repository, with physical absolute
canonical paths and ACLs allowing only this user, SYSTEM and Administrators. Reparse
paths and redirected ancestors are rejected. On this MSIX host, canonical private
setup lives under
`C:\Users\Dhru\AppData\Local\Packages\OpenAI.Codex_2p2nqsd0c76g0\LocalCache\Local\LLMPDA\XR-Task8`.
An external sidecar beside the installed EXE is discovered first; otherwise the GUI
tries `%LOCALAPPDATA%\LLMPDA\XR-Task8\launcher.profile.json`. **Choose profile**
also supports explicit installation without shell commands. Profiles inside the
repository, including beside the primary dist artifact, are rejected.

Certificates must match both configured HTTPS/WSS authorities and private keys,
be unexpired, and chain to the specified trusted CA; hostname verification stays
enabled. The browser and Quest must actually trust that issuer. NVIDIA requires
certificate trust on the development computer and headset in its
[Meta setup documentation](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/clients/meta/02-setup-and-build.html).
Provision a genuinely trusted issuing CA or public-CA hostname deployment before
using the headset. This launcher never installs trust, ignores warnings, disables
TLS verification, or changes firewall settings. Exact headset CA provisioning is
device/browser dependent and is not claimed tested here.

This host's dynamic LAN profile keeps HTTPS `19444` and WSS `19443`. Each fresh
startup selects the current preferred RFC1918 IPv4 on an operational physical
Ethernet or Wi-Fi interface and binds both services to that specific address. It
rejects loopback, APIPA, public addresses, tunnels and identified virtual/VPN
interfaces. When several physical LANs qualify, it prefers a gateway, then lower
IPv4 interface metric, Ethernet on ties, and stable adapter/IP order. A physical
same-subnet LAN without a gateway is eligible. This selection is deterministic;
it does not establish which network the headset joined. The chosen adapter/IP is
shown during validation and the current IP remains visible in the URL. Quest
must be on that same network with permitted private-network firewall rules and no
client isolation. IP changes between fresh starts need no manual certificate or
config changes with v2. A change during preparation fails clearly before Kit;
changes during an active session are not followed or reconfigured automatically.
The launcher checks configured ports, native signaling port `49100`, TLS authority,
origin and original strict validators. It does not open firewall rules automatically.
The separate `qa-local.profile.json` uses localhost and is explicitly desktop-only;
localhost is not a Quest LAN URL. Physical Quest trust/reachability remains manual
acceptance until actually exercised.

Discovery uses Windows' read-only
[GetAdaptersAddresses](https://learn.microsoft.com/en-us/windows/win32/api/iphlpapi/nf-iphlpapi-getadaptersaddresses)
and [GetIfEntry2](https://learn.microsoft.com/en-us/windows/win32/api/netioapi/nf-netioapi-getifentry2),
with bounded native buffers and complete Win64 interface structures.

Hotspot mode uses a fixed hidden Windows PowerShell 5 read-only probe of modern
WinRT tethering state and current kernel adapter/IP metadata. It requires tethering
On and exactly one Up Microsoft Wi-Fi Direct component with matching PnP/provider/
driver identity, virtual wireless type71/medium9, and a preferred private IPv4 whose
GUID/index/address/prefix agree with native IP Helper and WinRT readback. The
interface display name, metric, default hotspot subnet and upstream address are
not identity inputs. Zero or multiple candidates, transient/off state, permission
or API failures and disagreement produce finite errors before Kit. This joint
qualification is an evidence-based inference for the tested Windows installation;
it does not establish a universal private-interface API guarantee.

The current address and prefix are detected each fresh start and rechecked before
Kit spawn. They are never hardcoded. Hotspot changes between starts require no
IP edits or manual leaf replacement; an address/prefix/identity change during
preparation fails safely. The existing CA/leaf and config validators described
below remain unchanged. No legacy ICS, UAC helper, extra network service or
transport architecture is introduced. Windows PowerShell5/WinRT/NetAdapter must
be available for hotspot mode; the packaged launcher supplies the fixed command
automatically without any shell commands from the operator.

The dynamic external profile contains exactly these fields (all path values below are
illustrative; replace with the canonical approved installation paths):

```json
{
  "schema": "llmpda_xr_demo_launcher_v2",
  "repo_root": "D:/ov/LLM-PDA-Simulator",
  "kit_root": "D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release",
  "interface_template": "C:/private/xr8/interface-template.json",
  "run_root": "C:/private/xr8/runs",
  "websockets_path": "D:/approved/pip_prebundle",
  "ca_certificate": "C:/private/xr8/ca/rootCA.pem",
  "network_mode": "dynamic_lan_ipv4",
  "mkcert_executable": "C:/private/xr8/mkcert-v1.4.4-windows-amd64.exe",
  "startup_timeout_seconds": 180,
  "shutdown_timeout_seconds": 45,
  "credential_seconds": 900
}
```

One-time v2 setup must point to the existing private `rootCA.pem` and sibling
`rootCA-key.pem`, the already installed external mkcert `1.4.4` Windows amd64 tool,
and approved templates with `lan_approved: true` and one coherent HTTPS origin.
The Orchestrator preserves the previous external profiles before their explicit
v2 migration. The tool is pinned to 4,896,256 bytes and SHA-256
`d2660b50a9ed59eada480750561c96abc2ed4c9a38c6a24d93e30e0977631398`.
The launcher neither downloads the tool nor creates a root CA or installs trust.
It checks the tool, private CA files and ACLs before invoking hidden bounded leaf
issuance with the existing CAROOT; CA bytes/identities must remain unchanged.
Only fresh `lan-leaf.pem` and `lan-leaf-key.pem` in the exclusive external run are
created. Both original config copies use them, and unchanged TLS validators verify
key/chain/expiry/IP SAN before Kit starts. The existing cleanup owns these two files
including partial issuance failures. Keys and proofs never enter the EXE or URLs.

The exact `llmpda_xr_demo_launcher_v1` schema remains supported with its original
static endpoint semantics: omit `network_mode` and `mkcert_executable`. The separate
v1 localhost QA profile stays explicit and desktop-only. No silent migration,
stale-IP fallback, loopback substitution or VPN fallback occurs.
The same exact v2 schema also accepts `network_mode: "windows_mobile_hotspot"`.
Its certificate and source dependencies remain identical; dynamic LAN and static
profiles keep their original behavior and physical-LAN filtering.

Actual pinned `websockets==12.0` must be available in the configured external directory
for the original gateway and HTTPS proxy. Existing CloudXR.js `6.1.0` and IWER
`2.2.1` client bundles/licenses must pass `fetch_xr_participant_dependencies.py`
verification. This is one-time asset provisioning, not an end-user Node requirement.
Each launch generates independent 43-character grant/proof values and an exclusive
private run directory. On Windows that directory inherits its already verified
private parent's DACL; the unchanged strict owner/SYSTEM/Administrators admission
then checks the actual new directory and keeps foreign principals rejected. No
existing deployment ACL is altered. The existing absolute lease maximum is 900 seconds, not
extended by startup, readiness or reconnect.

## Included and external dependencies

Included: GUI/controller/LAN helper, Python interpreter/stdlib, Tk/Tcl and native launcher
support DLLs. No private material, Task7 implementation, scene, Kit installation,
Node runtime, QR library, scientific state or participant data is bundled.

External: unchanged repository source/approved scene/Task7 clients, fixed bootstrap,
accepted Kit/profile/package bytes, GPU/driver/CloudXR, pinned websockets, private
approved setup, Windows system IP Helper (`iphlpapi.dll`), pinned external mkcert
and preexisting private CA for v2, network/trust/firewall and Quest. No installed Python, Node or
PowerShell command entry is required for ordinary packaged execution.
Hotspot mode additionally uses the installed System32 Windows PowerShell5 and
Windows WinRT/network cmdlets through the fixed hidden bounded read-only command.

## Build and verification

Build on Windows x64 using isolated `build/xr-demo-build-env` with pinned
`PyInstaller==6.22.3`. The build entrypoint is `tools/build_xr_demo_exe.py` and its
explicit onefile/windowed allowlist contains only GUI/controller/LAN/hotspot helper source plus the
audited stdlib dependencies of external accepted launch/server/websockets modules.
The build explicitly collects urllib.request/error, http.client, asyncio and their
normal stdlib transitive dependencies, while keeping Task7 and websockets source
external. Build
Python is separate from Kit's exact embedded Python; actual Python/Tcl/Tk versions,
collection command, source hashes, EXE hash/size and external dependencies are
recorded in `dist/xr-demo/build-receipt.json`, including inspection of actual embedded
PYZ modules/native extensions. Missing required bundled modules or copied Task7/
websockets modules fail the build. Generated build/dist outputs are ignored.

Focused tests: `tests/test_xr_demo_hotspot.py`, `tests/test_xr_demo_lan.py`, `tests/test_xr_demo_launcher.py` and
`tests/test_xr_demo_packaging.py`.
Run normal project validation, USD-path validation, full unittest discovery and
extension build as required by AGENTS. The authorized TASK0034 continuation validates
one fresh packaged launch with current physical LAN discovery, trusted IP-SAN leaf,
native gateway/HTTPS readiness and a working current URL. Normal public enrollment
and Connect must establish an authoritative v4 session and GUI connection status
without select/PREPARE/START, followed by normal owned cleanup. Offline fixtures
test changed IP and negative cases without altering host adapters. Reopening,
restart, repeated launch testing, stale-lease recovery and stop-during-load are
explicitly excluded. Quest entry/headset/stereo and Task7 Confirm behavior are also
excluded; previous Task33 evidence and failures remain preserved. A GUI-only diagnostic option writes a new
external private secret-free receipt (`--diagnostic-output`) and an optional bounded
launcher stop timer (`--qa-stop-after-seconds`, 5–600); these never acquire trial
authority or constitute QA approval.

Current TASK0035 hotspot scope supersedes TASK0034's restart exclusion: independent
host QA must verify one current hotspot native/HTTPS/WSS launch, normal public
authenticated enrollment/control with no trial commands, normal Stop/close, then
a second fresh packaged launch and cleanup. Changed IP/prefix fixtures exercise
derivation without changing Windows networking. Stop during scene loading and
Task7 Confirm behavior remain excluded. These host checks do not establish actual
Quest trust, page reachability, EnterXR or stereo media connectivity. Physical
headset claims still need separate observed hardware evidence.

Missing setup produces a clear profile error; **Choose profile** supplies the external
file. Pin/vendor mismatches, invalid catalog/context, ACL/path failure, TLS/name/expiry
failure, no suitable LAN, changed address, invalid tool/CA/leaf setup, unauthorized
LAN templates, occupied ports, native timeout and cleanup failure have separate finite
operator messages. Original exception/config/credential payloads are not printed.

## Preserved Task7 limitation

Task7's post-ABORT/reconnect START **Confirm/look-focus issue remains unresolved**,
with cause **UNKNOWN**, and the second pinch/START blocked or unexecuted. Packaging
does not fix, reinterpret, accept or erase that issue. All Task7 source, evidence,
QA history and checkpoints remain protected. Task8 launcher QA does not imply a
blanket Task7 PASS or physical Quest hardware validation.


## Task 9 simulation-only immersive presentation

The launcher, private deployment and enrollment workflow are unchanged. Use Connect
then Enter XR on the participant page; select, prepare and START from the PC/researcher
panel. XR displays the native simulation plus one small media status badge and no
trial/menu controls. Enter XR does not start a trial. Connected refers to current
CloudXR media readiness; WSS/control loss remains distinct. Genuine media loss uses
existing cleanup and explicit Enter XR recovery. No new retry, auth lifetime, native
profile or scientific behavior is introduced. Task 9 build identities and automated
results are recorded under `docs/qa/evidence/TASK-0036/implementation/`; independent
native/browser QA and subsequent researcher acceptance remain separate gates.

## Task 10 close recovery

Normal child-first Omniverse exit uses the existing launcher cleanup. If an owned
child outlives the shutdown wait or HTTPS shutdown fails before any file deletion,
the launcher retains its owner, run and lease. Once that exact child has exited,
explicit Stop or window-close can retry cleanup on the same controller in one
background worker. The UI remains responsive and closes only after that worker
finishes and the lease is absent. Repeated clicks cannot start concurrent cleanup.

The retry verifies the exact retained lease under the acquisition mutex before
deleting allowed ephemeral files. Live/unknown child state, foreign/changed lease,
partial file deletion and ambiguous cleanup failures do not authorize recovery.
Unknown files, previous runs and participant data remain preserved. There is no
force-kill, child adoption, timeout change, automatic relaunch or native warning
namespace repair. A retained error may require normal Omniverse closure followed
by another explicit Stop. Initial failure evidence remains in diagnostic history.

Task 10 rebuilds only the candidate launcher EXE. The installed accepted EXE and
simulator ZIP remain unchanged. Independent Task10 QA passed on 2026-10-16:
the exact candidate EXE passed the idle Omniverse-first close test, and the
source-composed candidate passed native closure with projection active. The
researcher closed Omniverse, found Stop disabled after automatic cleanup, then
closed the launcher; process/listener/lease clearance was independently verified.
No actual Stop-button overlap or native timeout is claimed; those cases have
focused controller-test coverage. See
`docs/qa/evidence/TASK-0037/qa_cycle_1_resume/report.md` for evidence and limitations.
Researcher manual acceptance and physical Quest2 testing remain pending.
