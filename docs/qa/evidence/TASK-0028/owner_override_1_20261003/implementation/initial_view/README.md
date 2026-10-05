# Initial driver-view lifecycle correction

Current handoff: DESIGN_BLOCKER / READY_FOR_PRE_QA:NO pending Root's historical adapter-hash assertion reconciliation. The three approved sources are frozen; no further production/test edit is authorized yet. Same owner extra cycle1/1; historical automatic3/3 and every prior result remain preserved.

The adapter makes one owned initial driver teleport on actual XR/viewport/session/valid-head/source readiness. It records attempt and anchor ownership before the native call. The unchanged pure Task2 Calibration helper counts successful initialization, independently of actual display. Public `calibration_count` now counts later output confirmation, without another teleport; `initial_view_count`, `initial_view_attempt_count`, `output_confirmed` and initializing/waiting_output/viewing status expose the distinction. Connection loss after initialization and output loss after confirmation require stop and explicit restart. Native-inactive detach, nineteen owned settings, restoration, startup/source/package guards and cleanup failure handling remain unchanged.

| Approved file | Frozen SHA-256 |
| --- | --- |
| `app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py` | `c10633ece83077f3c8034a6ebdb1695ff27668b9997771ac138f22f0e929d0ea` |
| `tests/test_meta_xr_simulator.py` | `65e8d531561c770113926a89e493e7e3e2ec7472cee321309cffdd326e41c88c` |
| `docs/XR_META_SIMULATOR.md` | `a5662110f15cc9622c4f7c1536e7a28792efba5de34de53877ff6a672960da3e` |

Affected discovery13 tests PASS4.636s. Four fixed new tests cover readiness before output, independent output confirmation, pre-output connection loss/explicit restart, partial scheduling failure and teardown timeout/cancellation/ownership retry. Mock scheduling never fabricates display success. Eight original test methods remain exact ASTs; only the authority-approved obsolete initial display prerequisite assertion was reconciled, preserving invalid-input/source/isolation/no-recenter checks. Source checkpoint verifies unchanged settings/routing/source/cleanup/helper methods, six other candidate files, 1273 protected rows, 896 Task2 files, 230 prior Task3 evidence files and 331 old critical files.

Required full discovery ran383 tests in36.755s:382 PASS, one FAIL. The unchanged historical `test_meta_and_old_baseline_preservation` at migration-test line205 requires old adapter SHA6c6c93... from B3 authority, conflicting with this explicitly approved adapter change. `full_units.log` preserves the exact failure. No migration test or historical authority was edited or bypassed. Root was notified immediately for narrowly authorized reconciliation; this result blocks readiness.

All unaffected required checks pass: project/USD/application validators, two deterministic baseline ZIP builds (SHA584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4) and eight legacy/migration dry-runs. `completion_checks_receipt.json` records packaging/dry-runs; the initial helper's assertion termination is preserved. USD validation uses the disclosed text fallback. Existing portable profile remained present, no actual launch/provision occurred.

Root holds independent150 gate authority with externally supplied canonical SHAe67249dec1d4165bdd1decd58a48540d07321b71de1ef91b2a154fe0017fbb01. Implementation did not run or regenerate it. No native launch, Meta frontend operation, scientific/source USD/vendor/app/provenance/helper change, stage/commit/push/merge/tag or acceptance claim. Positive diagnostic stereo is prior independently captured evidence; revised-candidate rendering, visible Meta delivery, physical-head/driver isolation and applicable scientific QA remain unexecuted by Implementation.
