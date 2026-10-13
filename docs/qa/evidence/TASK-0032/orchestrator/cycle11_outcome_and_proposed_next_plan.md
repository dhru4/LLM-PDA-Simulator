# Task7 cycle11 preflight stop and proposed probe correction

HUMAN_REVIEW_REQUIRED. Cumulative11/latest1of1 used at Research dispatch.
Owner required stopping and reporting a repair plan for ANY new error. A new
diagnostic-script preflight discrepancy was found before execution. No native
probe, browser attempt, independent QA cycle or production edit occurred.

## Established findings

Research inspected the installed public Carb bindings. Their generic getter
returns tuples for nonempty scalar arrays and a dictionary for zero-length
containers; the generic empty-list writer creates an empty dictionary. The
current finite media plan's ordinal8 GUI-layer value is an empty list, so raw
Python readback equality has a concrete incompatibility candidate. The exact
historical QA10 first failing operand remains unrecorded; earlier scalar writes
are not excluded. Typed-array empty-container behavior still needs the approved
isolated contract observation before choosing a production correction.

QA10 settings_write/settings_readback and cleanup_failed remain unresolved.
QA8 signaling0xC0F22202 also remains open. No native listener, handshake, decoded
media or Meta acceptance is claimed by this investigation.

## New preflight issue

Classification: TEST_ERROR in the proposed diagnostic script, not a newly observed
simulator failure. In research/repair_11/settings-contract-probe.py, each row
acquires a borrowed dictionary Item. The reference is cleared only at the
successful end of that row. If item inspection or serialization raises earlier,
control reaches the outer finally and destroys the owned settings prefix while
the local Item reference remains held. The approved recipe explicitly requires
releasing borrowed Items before destroying the prefix.

Implementation caught the mismatch during required preflight and did not launch
or edit the frozen probe. No crash, actual invalid dereference or vendor failure
was observed; those outcomes must not be inferred. Frozen probe SHA:
5248ac972382d71f2187b89f01d2527048ad3b04228430b800be5fbf8ddfd8d8.

## Proposed repair, not implemented

1. Preserve the original probe and create a separately versioned corrected probe.
   Initialize each borrowed Item reference to None before acquisition and put
   acquisition/inspection/serialization inside a per-row try/finally that releases
   it on every exit. Keep outer owned-prefix destruction after that release.
2. Add an offline diagnostic-fixture regression that injects failures after Item
   acquisition, during type/array inspection and during serialization. Prove
   release precedes prefix destruction, the original failure remains recorded,
   preexisting prefixes remain untouched and no second execution overwrites a
   receipt. This is probe testing, not native settings-contract proof.
3. Freeze and review the corrected script, tests and unchanged one-process recipe.
   After renewed authorization, execute the single isolated22-case probe with the
   same non-XR prefix, bounds, inactive-profile checks, finite output and identity
   cleanup. Do not relax settings validation, substitute private APIs or repeat a
   failed probe automatically.
4. Use the resulting evidence to select any narrow typed-setting repair, retaining
   independent cleanup-failure investigation. Any production change still needs
   concrete design approval, focused tests, frozen Pre-QA and independent QA.
5. After native readiness succeeds, continue the unresolved authenticated signaling
   path and actual decoded media/participant flow, separate installed Meta OpenXR
   Simulator validation and remaining required checks. Preserve all previous
   checkpoints and reuse only independently eligible results.

Root independently verified all51 current source files and77 sealed QA10 artifacts
unchanged. Source checkpoint remains
9c6217cdc002b29187a74ba6180ca7e013843540a14319af2b39bf28c1d86f3c.
No runtime settings, credentials, TLS trust, simulator, vendor, Git branch or
accepted evidence were changed. No commit, push or merge. Stop for owner review;
no automatic cycle12 or current-turn probe repair/execution.
