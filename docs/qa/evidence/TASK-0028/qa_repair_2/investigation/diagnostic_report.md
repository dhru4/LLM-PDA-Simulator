# Signed passive ISO diagnostic — collection complete

Independent Omniverse QA Agent `/root/qa`, 2026-10-03T06:22:03.718817+00:00. Approved repair2 diagnostic only,
not acceptance/new project cycle. **Task acceptance remains FAIL.** Narrow required public ISO/event/control data
were collected; one task-local cleanup serialization TEST_ERROR is retained and corrected without rerun.

Run `20261003T061752178306Z-c1810fb1ad7e4a27ad2136426c782388` / Kit7464. Before: root spec present, authored default100.0/float,
composed100.0/float. At first loss and after native stop: spec present, **no authored default**, composed100.0/float.
Raw filmIso stays100.0/float at all three main-update snapshots. Controls remain ignoreSyncFalse/bool,
clearSamplesTrue/bool, restoreFromMetadataFalse/bool, saveUsdAttributesTrue/bool, useUsdAttributesTrue/bool,
useFabricAttributesTrue/bool. These values do not prove a prevention control or authorize toggling one.

Two USD records: first exact exposure:iso changed-info/default, then camera ancestor resync/kind during teardown.
One filmIso CHANGED event is delivered 0.109s after the first notice. Both Python stacks contain only
`iso_observer.py` callback/stamp frames, on thread16228; no exposed writer. Delivery ordering is
not causal/mutation ordering. No callback errors/truncation/overflow. `iso_public_observations.json` retains
complete typed snapshots, bounded primitive records and per-phase exact serialized source/diff provenance.

First source loss preserved; ordinary stop on next main update. Loaded source residue persists after disable
and stop; no restoration/source save performed. One cleanup row has `RuntimeError: await wasn't used with future`
because the collector stored a pending Task in JSON evidence. Its exact used helper/error are retained in
`pending_task_serialization_test_error.json`; the corrected helper records primitive awaitable metadata instead.
Source-after-disable JSON/diff were written before that error and remain available, while its failed check stays
TEST_ERROR. Other teardown observations continued independently; no missing-field PASS substitution.

Actual native inactive after stop, all19 actual settings restored, ownership clean, candidate3→0/singleton release
and prior-profiler restoration observed; nineteen-return observer restored prior profiler before teardown.
Diagnostic public listeners2→0 and QA2→0 observed; stage close returnedTrue and stage absent. Frozen source disk
closure and loaded/UsdUtils membership agree, while loaded canonical source remains FAIL. Natural Kit code1
preserves the source failure. All31 exact owned identities/endpoints absent, no force; owner Meta3308 and registry
unchanged. All1,279 protected/candidate rows and133 prior QA files match. Evidence-write receipts32,
WinError5 denials0; final lifecycle writes follow the main ledger flush and remain in
native evidence/log. No captures, Meta CLI queries, head/driver/desktop/edges or renderer PASS claim.

Raw log SHA256 `ee471a7c2b4f2882e862337d7b95e41655d665fbaf39c8f376a3179bf6269216`. Return unresolved public/native synchronization boundary to Research.
No further native launch, toggle, patch or exception is approved by this diagnostic; current root counter2/3.
