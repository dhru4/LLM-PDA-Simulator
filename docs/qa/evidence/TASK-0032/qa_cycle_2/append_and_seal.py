from offline import ROOT,OUT,sha,save
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
raw=manifest.read_bytes();text=raw.decode();newline='\r\n' if b'\r\n' in raw else '\n'
heading='### Repair QA cycle2 — 2026-10-07 — FAIL'
assert heading not in text
entry='''### Repair QA cycle2 — 2026-10-07 — FAIL

Independent anchored gate105 READY. Fresh ingress protocol5 and four repository
commands/Python484 pass. Standalone JavaScript33 is explicit PASS_REUSED through
exact harness fingerprint/repair-impact verification; no native result inherited.
Actual repaired v4 smoke passes20 native +10 client assertions; feature baseline
passes40 native +25 client assertions. Real production InterfaceClient verifiedTLS
select/PREPARE/START/RESET/ABORT, same EMPTY editor service, approved visual/control
TOR3s/automation/HMI/natural completion/logging, deterministic three-update reset
and public desktop reset were observed. Journals correlate3+9 durable intent/outcome
pairs and bounded numeric server receive clocks. Both Kit runs naturally exited0;
XR inactive, public render barriers, writer/workers/subscription/claim released,
stage closed unsaved, owned helpers already exited, credentials removed, no listeners.

First failing Tier3 prerequisite: operator-approved browser-trusted HTTPS/WSS
hostname and certificate/key deployment remains unprovided; Root confirmed owner
answer pending. Recommendation ENVIRONMENT_ERROR. Browser enrollment/UI, synthetic
IWER head-look/hand-pinch and actual decoded native CloudXR stereo NOT_EXECUTED.
Remaining native full-regression/compatibility/service-stage replacement, Tier4
security/fault/quarantine/replay/loss/repeated cleanup and confidence remain required
and NOT_EXECUTED. No browser/physical-headset/media claim or TLS/trust bypass.

Evidence: `docs/qa/evidence/TASK-0032/qa_cycle_2/report.md`, `verdict.json`,
`browser_prerequisite_failure.json`, `native_evidence_review.json`, raw smoke and
feature logs, `phase_checkpoint_final.json`. Six current PASS phase checkpoints,
one JS PASS_REUSED and exact incomplete/failure states preserved. Source51, prior
QA22+63, protected6777/preexisting1052/accepted Task6raw1381 and refs unchanged.
Raw profile/per-setting drift retained without exclusions; ws bundle byte hash is
after-only, so missing future reuse provenance must fail closed. No production edit.

'''
needle='## 11. Orchestrator routing decision';assert text.count(needle)==1
updated=text.replace(needle,entry.replace('\n',newline)+needle)
manifest.write_bytes(updated.encode())
save('manifest_section10_append_receipt.json',{'before_sha256':__import__('hashlib').sha256(raw).hexdigest(),'after_sha256':sha(manifest),'section':10,'heading':heading})
files={str(p.relative_to(OUT)).replace('\\','/'):sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'}
save('sealed_hashes.json',files)
for name in ['report.md','verdict.json','phase_checkpoint_final.json','sealed_hashes.json']:print(name,sha(OUT/name))
