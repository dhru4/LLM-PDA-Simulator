# TASK-0032 QA repair cycle1 — FAIL

Tier2 minimal native smoke fails. Classification recommendation: **IMPLEMENTATION_ERROR**.

Run `smoke_77a74abac31b47e0869ec713a2539214`, owned Kit PID29148,
Kit110.3.0+feature.371399.00c488ae.gl, original highway_v4_physics.usda.
Native assertion `production_v4_tls_commands` failed at host time1791418676.4809356:
the production InterfaceClient exited1 with `unavailable` on its first PREPARE.
Before this failure, real verified-TLS v4 hello, EMPTY/unselected status, approved
catalog, selection and prepareAllowed=true/startAllowed=false all passed. No
researcher panel action, first-bundle preseed or parallel StudyService was used.

Source-supported cause: `wss.py:204,208` creates ReceiveClock only for version3.
Version4 passes None through Dispatcher.receive to LifecyclePipeline.receive,
whose line111 rejects audited commands without ReceiveClock before admitting the
attempt. The actual schema2 journal contains only its header, with no intent/outcome.
The native worker deliberately redacts exceptions, and this run did not capture raw
ingress frames/close codes. This is a source-supported diagnosis consistent with
the live failure, not a claim of an observed native traceback at line111. No extra
reproduction or source repair occurred.

The original repaired render contract passed both static/offline tests and the real
production default barrier in Kit (two matching frames,0.047s). Same editor-owned
service identity, original EMPTY runtime and explicit v4 owner were confirmed.
This positive subcheck is preserved separately; the complete smoke did not pass.

| Phase | Current evidence |
|---|---|
| Independent frozen gate | READY,105 obligations, exact external digest/tuple/equality |
| Failed API retest + composition | PASS, supported context call and4 tests |
| Required project/USD/unittest/build | all exit0;484 Python tests |
| Accepted/new JS | exit0;33 tests,0 skipped |
| Native smoke | FAIL;18 native assertions passed,1 failed;5 client pre-PREPARE checks passed |
| Native feature/full baseline | NOT_EXECUTED after smoke failure |
| Trusted browser/IWER/decoded native stereo | NOT_EXECUTED after smoke failure |
| Security/edge/resource/loss/re-enable | NOT_EXECUTED after smoke failure |
| Final runtime confidence | NOT_EXECUTED after smoke failure |

Owned shutdown released WSS workers/subscription/audit writer and the public claim;
XR was inactive, public frame barriers completed and the stage closed without saving.
Kit naturally exited1 for the failed assertion. Its telemetry/NVIDIA helper children
had already exited at final identity-aware cleanup; none was killed. No owned Kit,
helper or listener remains on19443/19444/49100. External credential directory was
removed. Native log warnings about an extension reference during asynchronous
shutdown and a scheduled frame being cancelled in shutdown remain preserved; this
failed cycle does not claim an overall clean native PASS. Owner processes were untouched.

Source51 exactly matches repaired checkpoint
`aaecc707effdce49c17b5eac2b327e4865fcc28e78e3a57c75ac3c141b59c1b2`.
All22 QA0 sealed artifacts,6777 protected tracked files,1052 preexisting untracked,
1381 accepted Task6 raw files and accepted refs remain unchanged. Exact source,
helper/input/CA fingerprints and raw profile/per-setting before/after facts are
retained. Raw runtime drift is recorded without exclusions; future reuse must
independently validate it. No inherited Task31 viewport exception or prior PASS used.

Full raw logs remain in the run directory. `ingress_failure_analysis.json` records
exact call sites/hashes and diagnosis limits. Repository-harness checkpoints preserve
five successful offline phases and the positive render-barrier subcheck separately
from failed smoke and required incomplete phases. Browser-trusted hostname/certificate
provisioning remains separately unresolved. Node verified TLS is not browser, IWER,
headset or decoded-media evidence; physical headset sensing/optical stereo/timing
remain unclaimed manual limitations.

Recommend Root route a narrow ingress-clock implementation repair, then fresh
anchored independent QA. No later tier, production edit or Git mutation occurred.
