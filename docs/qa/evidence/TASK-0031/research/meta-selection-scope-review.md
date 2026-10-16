# TASK-0031 Meta selection scope review

Research repair/review cycle 1/3, 2026-10-07. Read-only source and saved QA/UI evidence review; no production/test edits, native run, UI implementation, vendor investigation or accepted-source change.

**Final disposition: historical scope finding; interface requirement explicitly withdrawn by the owner.** During this review the owner stated: “my bad- interface design is not part of this task. carry on with this task without the interface requiremnt fro now”. Root directs continuation of the original approved API-only R1, 21-file scope and 99 frozen obligations, including remaining independent QA. This review supplies no PASS, coverage waiver or new implementation authority. The original QA0 FAIL and its evidence remain unchanged.

## Finding at the time of QA0

The added requirement to select an LLM-PDA scenario through the actual installed Meta OpenXR Simulator had no implemented participant input route in the examined approved source. This was a concrete scope gap, not evidence that Meta/OpenXR selection is globally impossible or that the API-only lifecycle implementation regressed.

Run `meta_cdddffd80b664bb9bdd06fe1f83f1a8f`, owned Kit PID 33436, established real native XR viewing and delivered the visible cockpit/highway. Saved `during_connection.png` shows that scene and Meta device/environment controls, with no LLM-PDA catalog or scenario selector. `selection_executed` and `meta_ui_has_scenario_selection` were both false. The required assertion combining these fields failed. Public stop-viewing and owned gateway/stage teardown completed; native exit 1 reflected the QA assertion. A second QA run with the same source could not create the missing UI/input integration.

## Existing routes examined

- `clients/xr_gateway/lifecycle_client.js` exposes programmatic `catalog()` and `select(selectionId)` alongside status/START/RESET/ABORT. It contains no participant rendering surface or native Meta input binding. Node-driven selection while the Meta view is open is separate API evidence.
- The accepted `app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py` is a viewing adapter. Its profile contains `gui/layers: []` and an empty tool layout, and it has no catalog-selection handler. Its accepted source remains protected.
- The unaccepted Task2 `clients/meta_webxr` page is streaming-only. Its README explicitly excludes scenario selection and trial controls; its existing connect/VR/config diagnostics do not supply this route. It remains unaccepted and untouched.
- Meta's environment chooser selects a vendor simulator environment, not an operator-approved LLM-PDA scenario through StudyService. Desktop researcher selection and fabricated QA selectors likewise do not satisfy an actual Meta-origin selection requirement.

The original API-only R1 did not authorize adding a participant UI merely because a client module or gateway file was within its approved file list.

## Minimum scope if the interface requirement returns

An approved design would need a real application-owned selection surface visible in the native XR view, supported Meta-origin input binding, and client composition that sends only host-approved IDs through the existing authenticated v3 WSS gateway to the same StudyService/PlatformRuntime. A visible correlated authoritative success/rejection receipt must follow the originating interaction. Operator-approved labels must be reused; no new participant wording, scientific behavior, second lifecycle or generic Kit event bridge is implied.

That is production UI/rendering/input/authentication composition, not a QA-helper repair. An additive component may be investigated to preserve the accepted viewing adapter, but supported API ownership and integration would need design review before promising a concrete route. No modification of Task2, the accepted adapter, vendor APIs or governance is recommended here. Reintroduction would require explicit owner scope approval and Root's corresponding file/test/native acceptance authority, while preserving existing security/lifecycle obligations. This historical review does not request that expansion now.

## Preserved evidence and exact references

Paths below are relative to `docs/qa/evidence/TASK-0031/`; SHA-256 values were read without modifying artifacts.

| Evidence | SHA-256 |
|---|---|
| `qa_cycle_0/verdict.json` | `1f7cece8cea6862533057b0f09f6a4cdda29cecdcb38c173bdd3b70c913ed9f8` |
| `qa_cycle_0/report.md` | `855c356870f31cce26764d7539d6908b20dda30260821f5ccd714b5c2a9f346e` |
| `qa_cycle_0/meta_selection_source_gap.json` | `09b5c465e84a03ded311cc853ff29acca7e0d77708a567ce69eb35afe0a39154` |
| `orchestrator/qa_scope_meta_addendum.json` | `ad23f243d407a12145b45ed256e6481c595b429b3f6d7e3bb975c3d5acb8c18e` |
| `orchestrator/meta_ui/during_connection.json` | `4a9b66859bb7015a47392326d5670d6b2c4fedfa406a1a97cced63cf7dab28ca` |
| `orchestrator/meta_ui/during_connection.png` | `7bee49042ec846f9cd2143ae59851794540f3c179596aaea2284b4e75ce4a6c4` |

The source-gap JSON records the exact six examined source digests. Original design-r1, its config clarification, the external anchor, QA0 records and prior accepted evidence remain byte-exact. Current disposition follows the explicit owner withdrawal, not a retrospective reinterpretation of QA0 or copied acceptance from an earlier task. Root controls routing and repair accounting; Research performed no additional QA attempt.
