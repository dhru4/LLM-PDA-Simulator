# TASK-0032 initial independent QA — FAIL

Cycle0 stopped at Tier1. Classification recommendation: **API_ASSUMPTION_ERROR**.

The production default shutdown barrier in `app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py:23` calls `await viewport.next_frame_async()`. The pinned installed `omni.kit.widget.viewport-110.0.0+00c488ae` public `ViewportAPI` defines no such method, superclass or dynamic attribute fallback. Installed `get_active_viewport` documents its return as `ViewportAPI`. Installed viewport utility uses `viewport.usd_context.next_frame_async(viewport, n_frames)` for its own frame wait.

Expected: the default media cleanup path can await real supported render completion. Observed static contract: the method invoked is absent. `MediaOwner.finish_stop` catches this failure and returns False with failed/cleanup_failed; the participant completion callback only releases its active owner after a successful result. This is an installed-source/static finding, not a claim that native shutdown was executed. No production repair was made.

Reproduce the static check with bundled Python and `docs/qa/evidence/TASK-0032/qa_cycle_0/inspect_viewport_contract.py` (exit1). `viewport_contract_failure.json` contains the exact installed and candidate source hashes, method inventory and assertion. Installed API SHA256: `23fc9317020f42e17137ffaafeb9c74f410fbbcc4e4bfcbdacced997b3b493dd`; utility SHA256: `99ec45eca632fdff9e255d37b56f59511e33534297f6f7cec8aa4a7291ef0dd9`.

| Check | Result |
|---|---|
| Independent anchored Pre-QA | READY,105 obligations; full exact approval tuple and candidate equality verified |
| Project validator | exit0 |
| Saved USD paths | exit0 |
| Full Python unittest | exit0,484 tests |
| Deterministic extension build | exit0 |
| Accepted/new JavaScript | exit0,33 tests,0 skipped |
| Installed public API static check | FAIL: default viewport method absent |
| Tier2 minimal native smoke | NOT_EXECUTED: stopped at Tier1 |
| Tier3 native feature/baseline + real browser/IWER/decoded CloudXR media | NOT_EXECUTED: stopped at Tier1 |
| Tier4 security/resource/audit/loss/re-enable edges | NOT_EXECUTED: stopped at Tier1 |

Raw command logs and exact argv/timing are retained in this directory. The command group was already active during static inspection; no native/browser launch followed the failure. Python3.12.14 and Node24.19.0 executable hashes match before/after. This cycle inherits no prior PASS or exception.

All51 source files match Root's checkpoint `5d500ea9f0dd074baea39f9a4c264914303f26196b95816e5090280a68e68262`. Preservation verifies6777 protected tracked files,1052 preexisting untracked files,1381 accepted Task6 raw evidence files and accepted refs. Exact final facts are in `source_final.json` and `preservation_final.json`. Anchor canonical digest remains `5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a`.

No native processes, native listener, stage, deployment credential or browser enrollment was created; no forced exit, owner process action, source repair, trust import, network change or Git mutation occurred. Automated TLS fixtures are unit-test provenance only. Browser-trusted origin/certificate provisioning remains unresolved independently of this failure. Physical headset sensing, optical stereo, wireless quality, comfort and timing remain unclaimed manual limitations.

Recommended route: Research verifies the supported same-context render-completion contract, followed by scoped implementation repair and a fresh anchored QA admission. Required runtime and browser/media coverage remains blocking.
