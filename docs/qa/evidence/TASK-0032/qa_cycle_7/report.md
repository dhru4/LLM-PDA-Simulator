# TASK-0032 cumulative QA7 — FAIL

**UNKNOWN**, first failed Tier3. One explicit IWER Enter XR reached “XR view lost. Demo may still be running.” Required native decoded cockpit/highway imagery was not observed. Public diagnostics do not establish the loss cause. No retry, selection/trial command, settings change or QA production repair.

## Observed flow and precise limits

Owner manually enrolled in existing task tab882453092; actual redirect observed21:51:39.262UTC. QA then navigated exact https://localhost:19444/participant/?dev=iwer BEFORE Connect. One production Connect displayed both approved catalog labels and Choose a demo at21:52:02.914UTC. One Enter XR initially exposed the simulated-input classification; the next captured observation21:52:23.812UTC showed XR view lost and the ordinary panel, with no decoded native scene. No successful both-view media or head/pinch action is claimed.

The actual verified-default-TLS readiness response has exactly connect-src self, wss://localhost:19443 and data:, with all other CSP directives and security headers unchanged. The prior AVIF Failed-to-fetch error did not recur in captured logs. That is not proof of media interoperability or full SDK startup. Existing public info/warn/error logs and bounded XRView diagnostic lookup returned empty. No exact signaling URL/status/close code or SDK connection state was exposed by those observations.

Source app.js:118 assigns stream-lost feedback through XRView.onLost. media.js has separate WebGL-context-loss, stream-stopped callback and frame-exception routes into lost(); frame exceptions attempt a finite diagnostic, whereas the other routes need not. Empty tool logs do not identify the executed route or prove vendor incompatibility. loss_boundary.json distinguishes those source facts from observed behavior. No hidden browser objects, runtime JavaScript, private API or additional request was used to infer an error.

Native remained EMPTY/IDLE,time0,event0,XR/displayoff with no HMI and no active scientific logger. Operational journal contains only its header. No catalog selection, Prepare, START, RESET or ABORT ran. Explicit stop21:53:12.534UTC had697.5650074481964grant seconds remaining, excluding absolute expiry. Ordinary navigation to enrollment invoked pagehide cleanup after the failure; no new XR request or lifecycle acceptance test. Owner task tab remains open.

## Independent validation and checkpoints

Original external anchor canonical5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a and105 frozen obligations independently verified. Exact51-source checkpoint8426de8d5988adcf31762fede8557a77e95e1757fbd752c44e6ab67379a563f6 matched before/after. QA independently proved production bytes changed only by adding data: in connect-src; other49 sources unchanged from prior candidate.

Fresh focused security7, full Python485 and all four required repository commands PASS, exit0. Existing conservative fingerprints invalidated all four old commands; no old484 suite inherited. JavaScript39 PASS_REUSED through exact unchanged source/vendor/helper/authority/executable fingerprints and repository harness. Native public readiness/cleanup15 PASS_CURRENT; actual browser Connect PASS_CURRENT. Native/browser dependency snapshots and helper/input/config fingerprints are retained before/after, without profile exclusions or invented historical equality. offline36 sealed checkpoint remains exact; final phase checkpoint preserves completed portions and required NOT_EXECUTED cases.

## Cleanup, preservation and remaining scope

Kit12324 and HTTPS parent28844 naturally exited0; HTTPS shutdown returned. All15 native assertions passed, including sole editor service, same-context frame barrier, XR inactive, released writer/workers/subscription/claim, stopped timeline and unsaved stage closure. Original scene hash22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266 unchanged; no Kit Error/assertion/traceback. Identity-aware cleanup found no remaining owned processes/listeners19443/19444/49100 and performed no kills. Only matching external control/interface/proof files removed; Root's approved temporary D proof absent. Persistent CA/cert/key/trust and owner processes remain untouched.

Source51, protected6777/preexisting1052/acceptedTask6raw1381, refs/index, all838 earlier QA sealed files and portable-probe12 preserved. No Git or production edits. Raw logs and screenshots stay on disk.

Actual decoded both-view native media, simulated head-look/pinch catalog/PREPARE/START/completion/RESET/EXIT-ABORT/loss/reconnect, separate installed Meta native viewing, remaining native regression/compatibility/audit faults, Tier4 security/edges and confidence remain NOT_EXECUTED and block PASS. Browser score2/5 for observed portion: enrollment and Connect work, required media fails. No physical hardware/real-hand/eye claim. Root subsequently relayed a new owner-authorized additional repair request; this does not alter QA7 FAIL or authorize a further attempt in this run. Root owns classification and separate dispatch after sealing.

Evidence: browser_run/browser/entry_initial.json/jpg and media_failure.json/jpg; public_logs.json; served_security_headers.json; loss_boundary.json; native samples/checks/journal/full logs; exact cleanup/dependency receipts; phase_checkpoint_final.json and verdict.json.
