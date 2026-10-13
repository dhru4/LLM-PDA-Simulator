import copy,json
from pathlib import Path
from offline import ROOT,OUT,save,sha,snapshot,preservation,q,ANCHOR,EXPECTED
RUN=OUT/'smoke_77a74abac31b47e0869ec713a2539214'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
source=snapshot();assert not source['mismatches'];save('source_final.json',source)
protected=preservation();assert not protected['failures'];save('preservation_final.json',protected)
old=ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_0';sealed=read(old/'sealed_hashes.json')
historical={p:sha(old/p)==h for p,h in sealed.items()};assert all(historical.values())
save('prior_qa_preservation.json',{'count':len(historical),'checks':historical,'sealed_hashes_sha256':sha(old/'sealed_hashes.json')})
assert q.sha256_json(read(ANCHOR))==EXPECTED
native=read(RUN/'native.json');client=read(RUN/'client.json');cleanup=read(RUN/'final_owned_cleanup.json')
assert not cleanup['remaining_owned'] and not cleanup['relevant_listeners'] and all(x['result']=='already_exited' for x in cleanup['actions'])
assert read(RUN/'credentials_cleanup.json')['removed']
assert read(RUN/'exit.json')=={'exit_code':1,'natural':True,'source_scene_sha256_after':read(RUN/'launch.json')['source_scene_sha256']}
before=read(RUN/'runtime_dependencies_before.json');after=read(RUN/'runtime_dependencies_after.json')
file_drift={p:{'before':before['files'].get(p),'after':after['files'].get(p)} for p in set(before['files'])|set(after['files']) if before['files'].get(p)!=after['files'].get(p)}
leaf_drift={}
for p in set(before['profile_setting_value_digests'])|set(after['profile_setting_value_digests']):
    a=before['profile_setting_value_digests'].get(p,{});b=after['profile_setting_value_digests'].get(p,{})
    leaf_drift[p]={k:{'before':a.get(k),'after':b.get(k)} for k in set(a)|set(b) if a.get(k)!=b.get(k)}
save('runtime_dependency_comparison.json',{'raw_file_drift':file_drift,'profile_leaf_drift':leaf_drift,'exclusions':[],'future_reuse':'Any acceptance-relevant or unexplained drift requires invalidation; no Task31 exception inherited'})
helpers=read(RUN/'helper_inputs_before.json');assert all(sha(p)==h for p,h in helpers.items())
journal=(RUN/'command_journal.ndjson').read_text().splitlines();assert len(journal)==1 and json.loads(journal[0])['schema']=='llmpda_xr_command_audit_v2'
save('ingress_failure_analysis.json',{
 'recommendation':'IMPLEMENTATION_ERROR','runtime_failure':'InterfaceClient PREPARE reports unavailable after successful select and prepareAllowed check',
 'source_facts':[
  {'path':'app_exts/llmpda.xr.gateway/llmpda_xr_gateway/wss.py','sha256':sha(ROOT/'app_exts/llmpda.xr.gateway/llmpda_xr_gateway/wss.py'),'lines':[204,208,210,255,256],'fact':'Receive clocks sampled and instantiated only for version3; version4 supplies None to dispatcher'},
  {'path':'app_exts/llmpda.xr.gateway/llmpda_xr_gateway/dispatcher.py','sha256':sha(ROOT/'app_exts/llmpda.xr.gateway/llmpda_xr_gateway/dispatcher.py'),'lines':[81,82,101,102],'fact':'Version-pinned decoder forwards receive_clock to the lifecycle pipeline'},
  {'path':'app_exts/llmpda.xr.gateway/llmpda_xr_gateway/lifecycle.py','sha256':sha(ROOT/'app_exts/llmpda.xr.gateway/llmpda_xr_gateway/lifecycle.py'),'lines':[89,109,111],'fact':'Audited commands require ReceiveClock before attempt admission'}],
 'journal_records':len(journal),'journal_contains_only_schema2_header':True,
 'client_passed_checks':client['checks'],'client_error':client['error'],
 'limitations':['The worker intentionally suppresses raw exception details; no raw incoming frame or close-code capture was added in this run','The receive-clock cause is a source-supported explanation consistent with observed native client and header-only journal; no second reproduction or private fault injection executed','Native preparation/event-state after failed request was not separately sampled; no unobserved native mutation assertion is claimed']
})
report=f'''# TASK-0032 QA repair cycle1 — FAIL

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
| Native smoke | FAIL;{sum(x['passed'] for x in native['checks'])} native assertions passed,1 failed;5 client pre-PREPARE checks passed |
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
'''
(OUT/'report.md').write_text(report,encoding='utf-8')
checkpoint=read(OUT/'phase_checkpoint_offline.json');check=next(x for x in checkpoint['checks'] if x['check_id']=='T32-native_smoke')
native_fp=q.fingerprint(ROOT,list(source['sha256'])+['apps/kit1103/application_provenance.json','apps/kit1103/llmpda.sim.xr.kit','scenes/highway_v4_physics.usda','docs/qa/evidence/TASK-0032/orchestrator/qa_scope_r1.md'],{'runtime_before':before,'runtime_after':after,'helper_inputs':helpers,'approved_inputs':read(RUN/'approved_input_hashes.json'),'private_input_hashes':read(RUN/'private_input_fingerprints.json')})
check.update(status='FAIL',valid=False,invalidation_reason='Actual production v4 PREPARE unavailable',fingerprint_digest=native_fp['digest'],fingerprint_facts=native_fp,dependency_facts={'before':before,'after':after,'profile_exclusions':[]},evidence={p.name:sha(p) for p in RUN.iterdir() if p.is_file()})
barrier=copy.deepcopy(check);barrier.update(check_id='T32-native_repaired_render_barrier',status='PASS_CURRENT',valid=True,invalidation_reason=None,subcheck_only=True,scope='Actual production default render_completion called once after scene open; not overall smoke/cleanup/re-enable acceptance')
checkpoint['checks'].append(barrier);checkpoint['overall_verdict']='FAIL';checkpoint['failed_tier']=2
q.save_checkpoint(OUT/'phase_checkpoint_final.json',checkpoint)
save('checkpoint_final_validation.json',{'errors':q.validate_checkpoint(q.load_checkpoint(OUT/'phase_checkpoint_final.json')),'sha256':sha(OUT/'phase_checkpoint_final.json')})
save('verdict.json',{'task_id':'TASK-0032','cycle':1,'verdict':'FAIL','failed_tier':2,'classification_recommendation':'IMPLEMENTATION_ERROR','run':RUN.name,'assertion':'production_v4_tls_commands: client exit1, unavailable on PREPARE','fresh_offline':{'gate':105,'composition':4,'python':484,'javascript':33,'four_commands_exit':[0,0,0,0]},'native_passed_assertions':sum(x['passed'] for x in native['checks']),'client_passed_checks':5,'required_not_executed':['native_full_feature_regression','trusted_browser_production_ui','synthetic_head_hand_and_decoded_native_cloudxr_stereo','edge_security_lifecycle','final_confidence_gate'],'source51_unchanged':True,'qa0_22_unchanged':True,'cleanup_complete':True,'report_sha256':sha(OUT/'report.md'),'checkpoint_sha256':sha(OUT/'phase_checkpoint_final.json'),'classification_evidence_sha256':sha(OUT/'ingress_failure_analysis.json')})
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';raw=manifest.read_bytes();nl='\r\n' if b'\r\n' in raw else '\n';marker=b'## 11. Orchestrator routing decision';assert raw.count(marker)==1
addition='''### Repair QA cycle1 — 2026-10-07 — FAIL

Independent anchored gate105; failed API retest/composition4, four repository
commands/Python484 and JavaScript33 all pass freshly. No PASS_REUSED.
Tier2 ordinary native Task7 smoke fails at first production v4 PREPARE after
verified-TLS hello/status/catalog/select and prepareAllowed succeeded. Client
reports unavailable; schema2 journal has header only. Source inspection shows
WSS receive-clock construction restricted to version3 while v4 audited admission
requires ReceiveClock. Recommendation IMPLEMENTATION_ERROR; exact close/frame
exception was not captured, no second reproduction or production repair.

The repaired real default render barrier passed (two matching frames,0.047s),
same editor service/EMPTY confirmed. Kit29148 exited naturally1. XR inactive,
writer/workers/subscription/claim released, stage closed unsaved, external
credentials removed, owned helpers already exited and relevant listeners absent.
Tier3/browser/media/Tier4/final confidence NOT_EXECUTED and remain blocking.

New evidence: `docs/qa/evidence/TASK-0032/qa_cycle_1/report.md`, `verdict.json`,
`ingress_failure_analysis.json`, `phase_checkpoint_final.json` and raw run
`smoke_77a74abac31b47e0869ec713a2539214`. Five offline phases plus the positive
native barrier subcheck are checkpointed independently of failed smoke. Source51,
all22 initial QA sealed files,6777 protected tracked/1052 preexisting/1381 accepted
Task6 raw files and refs preserved. Runtime/profile facts retained without exclusions.

'''
manifest.write_bytes(raw.replace(marker,addition.replace('\n',nl).encode()+marker))
save('sealed_hashes.json',{p.relative_to(OUT).as_posix():sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'})
print(json.dumps({name:sha(OUT/name) for name in ['report.md','verdict.json','phase_checkpoint_final.json','sealed_hashes.json']}))
