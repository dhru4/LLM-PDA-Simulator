# XR Integration Task 8 — Windows demo launcher

Build artifact: `dist/xr-demo/LLM-PDA-XR-Demo.exe`. On this host the Orchestrator
installs the identical candidate at **`D:\ov\XR Demo\LLM-PDA-XR-Demo.exe`**, beside
the external `LLMPDA-XR-Demo.profile.json`. Double-click the installed EXE.
The artifact is a development candidate until independent Task8 QA passes;
manual researcher acceptance remains required before merge. No merge/tag is authorized.

The operator window validates prerequisites, opens the existing pinned Omniverse
XR application and `scenes/highway_v4_physics.usda`, waits for the existing service,
v4 gateway and native media ownership/listener, starts the original Task7 HTTPS
participant server, and shows the enrollment URL and remaining credential lease.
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
Close the owned Omniverse application normally; an operator may remove its retained
launcher lease only after confirming that exact recorded PID is no longer running.
Do not delete participant/audit data or old runs. An interrupted/crashed launcher
can similarly leave a lease and requires this explicit recovery.

## One-time setup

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

This host's LAN profile uses current Ethernet IP `10.31.60.196` with HTTPS `19444`
and WSS `19443`, explicitly approved LAN binding and an IP-SAN certificate. Quest
must be on that same network with permitted private-network firewall rules and no
client isolation. Use stable DNS/DHCP reservation; if the address changes, reissue
the certificate and update the external authorities/origins/bind settings coherently.
The launcher checks configured ports, native signaling port `49100`, TLS authority,
origin and original strict validators. It does not open firewall rules automatically.
The separate `qa-local.profile.json` uses localhost and is explicitly desktop-only;
localhost is not a Quest LAN URL. Physical Quest trust/reachability remains manual
acceptance until actually exercised.

An external profile contains exactly these fields (all path values below are
illustrative; replace with the canonical approved installation paths):

```json
{
  "schema": "llmpda_xr_demo_launcher_v1",
  "repo_root": "D:/ov/LLM-PDA-Simulator",
  "kit_root": "D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release",
  "interface_template": "C:/private/xr8/interface-template.json",
  "run_root": "C:/private/xr8/runs",
  "websockets_path": "D:/approved/pip_prebundle",
  "ca_certificate": "C:/private/xr8/ca.pem",
  "startup_timeout_seconds": 180,
  "shutdown_timeout_seconds": 45,
  "credential_seconds": 900
}
```

Actual pinned `websockets==12.0` must be available in the configured external directory
for the original gateway and HTTPS proxy. Existing CloudXR.js `6.1.0` and IWER
`2.2.1` client bundles/licenses must pass `fetch_xr_participant_dependencies.py`
verification. This is one-time asset provisioning, not an end-user Node requirement.
Each launch generates independent 43-character grant/proof values and an exclusive
private run directory. On Windows that directory inherits its already verified
private parent's DACL; the unchanged strict owner/SYSTEM/Administrators admission
then checks the actual new directory and keeps foreign principals rejected. No
existing deployment ACL is altered. The existing absolute lease maximum is 900 seconds, not
extended by startup, readiness or reconnect. Restart after expiry for a fresh launch.

## Included and external dependencies

Included: new GUI/controller, Python interpreter/stdlib, Tk/Tcl and native launcher
support DLLs. No private material, Task7 implementation, scene, Kit installation,
Node runtime, QR library, scientific state or participant data is bundled.

External: unchanged repository source/approved scene/Task7 clients, fixed bootstrap,
accepted Kit/profile/package bytes, GPU/driver/CloudXR, pinned websockets, private
approved setup, network/trust/firewall and Quest. No installed Python, Node or
PowerShell command entry is required for ordinary packaged execution.

## Build and verification

Build on Windows x64 using isolated `build/xr-demo-build-env` with pinned
`PyInstaller==6.22.3`. The build entrypoint is `tools/build_xr_demo_exe.py` and its
explicit onefile/windowed allowlist contains only GUI/controller source plus the
audited stdlib dependencies of external accepted launch/server/websockets modules.
The build explicitly collects urllib.request/error, http.client, asyncio and their
normal stdlib transitive dependencies, while keeping Task7 and websockets source
external. Build
Python is separate from Kit's exact embedded Python; actual Python/Tcl/Tk versions,
collection command, source hashes, EXE hash/size and external dependencies are
recorded in `dist/xr-demo/build-receipt.json`, including inspection of actual embedded
PYZ modules/native extensions. Missing required bundled modules or copied Task7/
websockets modules fail the build. Generated build/dist outputs are ignored.

Focused tests: `tests/test_xr_demo_launcher.py` and `tests/test_xr_demo_packaging.py`.
Run normal project validation, USD-path validation, full unittest discovery and
extension build as required by AGENTS. The researcher's Task8 QA scope ends when
Omniverse, gateway, HTTPS and the enabled participant URL are working. Quest URL
entry and headset testing are excluded from this QA task. Independent runtime QA must test the actual
windowed EXE, trusted startup/readiness, three owned stop generations where practical,
startup errors, occupied ports/second instance, early child exit, cleanup and
unchanged paused EMPTY zero-trial state. A GUI-only diagnostic option writes a new
external private secret-free receipt (`--diagnostic-output`) and an optional bounded
launcher stop timer (`--qa-stop-after-seconds`, 5–600); these never acquire trial
authority or constitute QA approval.

Missing setup produces a clear profile error; **Choose profile** supplies the external
file. Pin/vendor mismatches, invalid catalog/context, ACL/path failure, TLS/name/expiry
failure, occupied ports, native timeout and cleanup failure have separate finite
operator messages. Original exception/config/credential payloads are not printed.

## Preserved Task7 limitation

Task7's post-ABORT/reconnect START **Confirm/look-focus issue remains unresolved**,
with cause **UNKNOWN**, and the second pinch/START blocked or unexecuted. Packaging
does not fix, reinterpret, accept or erase that issue. All Task7 source, evidence,
QA history and checkpoints remain protected. Task8 launcher QA does not imply a
blanket Task7 PASS or physical Quest hardware validation.
