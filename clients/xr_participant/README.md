# Task7 participant client

This opt-in client uses the existing authenticated v4 WSS gateway for commands and
CloudXR.js 6.1.0 for view-only media. Open it through the verified HTTPS host described
in [deployment instructions](../../docs/XR_PARTICIPANT_INTERFACE.md).

The participant sequence is **Connect → Enter XR → choose a demo → Prepare → START**.
START, RESET and EXIT require confirmation. Prepare does not start a trial. A failed
or unknown mutation is never automatically resent. Unknown outcomes stay latched
for operator review across reconnects. Natural completion comes from the host's
`completed` flag, including a completed trial whose platform remains RUNNING.

Only the explicit authenticated `?dev=iwer` route with private development enablement
loads IWER 2.2.1. Its collapsed developer controls modify a closure-private synthetic
head/hand device; ordinary WebXR events drive the same interaction code. Arrow keys
adjust head direction by five degrees; press/release P across separate XR frames to
pinch. The controls never dispatch commands. Normal mode has no emulation fallback.

`dependencies.json` records independently acquired official archive/member hashes.
CloudXR is distributed with its original proprietary license; IWER retains its MIT
license. Run `python tools/fetch_xr_participant_dependencies.py --verify` from the
repository root. The fetch operation verifies pinned upstream bytes and never
installs packages, patches vendors or imports Task2 assets.

Offline tests: `node --test --test-reporter=tap clients/xr_participant/tests/*.test.mjs`.
These tests establish local logic and resource contracts, not decoded media, real
browser certificate trust, physical sensing, optical stereo or latency. Fresh
independent native/browser QA is required.
