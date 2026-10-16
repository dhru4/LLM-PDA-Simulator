import sys,json,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
import offline as o
q=o.q;OUT=o.OUT;ROOT=o.ROOT;RUN=OUT/'meta'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
source=o.snapshot();assert not source['mismatches'];o.save('source_final.json',source)
preserve=o.preservation();assert not preserve['failures'];o.save('preservation_final.json',preserve)
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
history={}
for name,receipt in read(OUT/'history_before.json').items():
    base=OUT.parent/name;sealname='operator_wait_sealed_hashes.json' if name in ('qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5') else 'sealed_hashes.json'
    assert o.sha(base/sealname)==receipt['seal_sha256'];seal=read(base/sealname)
    bad=[p for p,h in seal.items() if o.sha(base/p)!=h];assert not bad
    history[name]={'count':len(seal),'seal_sha256':receipt['seal_sha256'],'mismatches':bad}
o.save('history_final.json',history)
checks=read(RUN/'native_checks.json');assert len(checks)==15 and all(x['passed'] for x in checks)
ex=read(RUN/'exit.json');cleanup=read(RUN/'final_owned_cleanup.json')
assert ex['natural'] and ex['code']==0 and not cleanup['remaining_owned'] and not cleanup['relevant_listeners']
assert read(RUN/'credentials_cleanup.json')['removed'] and read(RUN/'credentials_cleanup.json')['temporary_workspace_proof_absent']
assert all(x['runtime_state']=='empty' and x['event_sequence']==0 and x['time_s']==0 and not x['xr_enabled'] for x in read(RUN/'native_samples.json'))
assert len((RUN/'command_journal.ndjson').read_text().splitlines())==1
assert not any(x in (RUN/'kit.log').read_text(errors='replace') for x in ('[Error]','AssertionError','Traceback (most recent call last)'))
operator={'provenance':'Owner manually expanded existing Chrome console object and supplied these five fields to Root; Root relayed them to independent QA. Operator-observed text, not decoded by the managed browser tool. No new XR attempt.','record':{'stage':'request_session','error_name':'NotSupportedError','sdk_factory_present':True,'session_created':False,'cleanup_error_name':None},'tool_corroboration':read(RUN/'browser/xr_failure.json')['diagnostics'],'inference_limit':'Required requestSession rejected in this environment; exact unsupported feature/runtime/graphics/policy cause remains unknown.'}
o.save('operator_console_observation.json',operator)
inspection={'files':{p:o.sha(ROOT/p) for p in ('clients/xr_participant/media.js','clients/xr_participant/app.js')},'request':'navigator.xr.requestSession(immersive-vr, requiredFeatures=[local,hand-tracking]) remains synchronous before first await','source_boundary':'media.js stage=request_session immediately precedes the awaited public request; sessionCreated set only after it resolves','diagnostic_sink':'app.js console.info XRView failure + finite record, enabled only bootstrap development_enabled===true','no_causal_claim':'Connected/stream tracking guard not exercised; no session created per operator record; prior QA4 exact cause remains unknown','no_hidden_runtime_inspection':True}
o.save('source_contract_inspection.json',inspection)
cp=q.load_checkpoint(OUT/'phase_checkpoint_offline.json')
meta={'runtime_before':read(RUN/'dependency_before_launch.json'),'runtime_after':read(RUN/'dependency_after.json'),'config_hashes':read(RUN/'private_config_fingerprints.json'),'helpers_before':read(RUN/'helper_freeze.json'),'launch':read(RUN/'launch.json'),'parent_preflight':read(RUN/'parent_dependency_preflight.json'),'platform':read(RUN/'current_platform_identity.json'),'profile_exclusions':[],'scope':'Fresh integration readiness/cleanup and owner-enrolled production Connect; one normal Meta XR request failed','operator_diagnostic':operator}
paths=list(source['sha256'])+[str((RUN/p).relative_to(ROOT)).replace('\\','/') for p in ('prepare.py','launch.py','native_observer.py')];fp=q.fingerprint(ROOT,paths,meta)
evidence={str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in RUN.rglob('*') if p.is_file()}
common={'origin':{'task':'TASK-0032','cycle':5,'continuation':'owner enrollment resume20261008','commit':'a5d47674615134e88d353cd743f41386b336b79d'},'candidate':source,'reference':None,'domains':['authority','task32_native','task32_browser'],'dependencies':list(meta),'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'dependency_facts':meta,'evidence':evidence}
row=next(r for r in cp['checks'] if r['check_id']=='T32-native_smoke');row.update(common,status='PASS_CURRENT',valid=True,invalidation_reason=None)
cp['checks'].append(dict(common,check_id='T32-browser_connect',status='PASS_CURRENT',valid=True,invalidation_reason=None,scope='Actual owner enrollment redirect; production Connect/catalog stable across observations; no exact polling count claim'))
cp['checks'].append(dict(common,check_id='T32-native_meta_entry',status='FAIL',valid=False,invalidation_reason='Single normal EnterXR failed; owner-expanded finite record request_session/NotSupportedError/session_created=false; underlying unsupported requirement unknown'))
cp.update(verdict='FAIL',classification='ENVIRONMENT_ERROR',first_failed_tier=3,overall_qa_complete=False,prior_pass_observations_preserved=True,original_cycles_used=3,additional_cycles_used=2,automatic_relaunch=False)
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_final.json',cp)
o.save('checkpoint_final_validation.json',{'errors':q.validate_checkpoint(cp),'sha256':o.sha(OUT/'phase_checkpoint_final.json')})
o.save('verdict.json',{'task':'TASK-0032','cycle':5,'verdict':'FAIL','classification':'ENVIRONMENT_ERROR','first_failed_tier':3,'offline_pass_reused':5,'current_native_observer_assertions':15,'production_connect':'PASS_CURRENT','normal_meta_xr_entry':'FAIL','operator_reported_failure':operator['record'],'tool_decoded_fields':False,'exact_underlying_cause':'UNKNOWN','meta_session_displayed':False,'grant_remaining_at_later_stop_s':read(RUN/'stop.json')['remaining_seconds'],'source51_unchanged':True,'history':history,'natural_exit':0,'resources_credentials_clean':True,'remaining_required':'Meta visual/head-look/pinch; separate IWER/native decoded stereo; full native remainder; edge/security; confidence','browser_score':2,'cycles_original':3,'cycles_additional':2,'more_qa_authorized':False,'owner_requested_separate_research_proposal_after_seal':True})
report='''# TASK-0032 final cumulative QA5 — FAIL

Primary classification recommendation: **ENVIRONMENT_ERROR**, first failed Tier3. Required normal installed-Meta browser XR entry rejected at the public request-session boundary. Exact unsupported feature/runtime/policy cause remains **UNKNOWN**. No further runtime attempt or production repair by QA. After this failure, owner separately requested a new Research-only investigation/proposal; Root owns that dispatch and no new QA is admitted.

## Failure and provenance

Owner manually enrolled in existing Chrome task tab882453092. Successful clean normal /participant/ redirect observed18:32:07.613UTC. One production Connect received both approved catalog labels; Choose a demo remained stable across independent observations. No IWER query/document or alternate Node selection was used.

One Enter XR click produced XR unavailable. The new finite console diagnostic emitted18:32:58.284UTC. Managed dev.logs captured only `XRView failure Object`; it did not expose object fields. Root then requested owner read-only expansion of that existing console record. Owner supplied: stage=request_session, error_name=NotSupportedError, sdk_factory_present=true, session_created=false, cleanup_error_name=null. Those fields are explicitly operator-observed text, not tool-decoded/runtime-JS inspection. No repeated XR request, settings change or hidden JavaScript. No permission prompt observed.

Source media.js sets request_session immediately before unchanged immersive-vr request with required local/hand-tracking; sessionCreated becomes true only after resolution. This supports the failure boundary, not an unsupported-feature diagnosis. No actual Connected/stream media path, graphics setup or decoded stereo is proven. The repair's source-contract guard is not claimed to have fixed the prior unknown failure.

Actual native Meta screenshot after entry shows runtime enabled and ready for an application, no app session or participant panel. Native service remained EMPTY/IDLE,time0,event0,XR/displayoff; command journal contained only its header. No select/Prepare/START/RESET/ABORT/EXIT or head/pinch action executed. Grant548.2563seconds remained at later18:34:28.482UTC stop, excluding absolute grant expiry. Installed Chrome154.0.8037.98/Meta207.0.0.18.123, executable/manifest hashes and existing selected OpenXR runtime are recorded read-only; no browser/runtime/security changes.

## Executed and preserved

Independent original anchor canonical5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a, exact tuple/105 frozen obligations and current51 source checkpoint2e11b4133570e9c1d9fdfe665ef60e44bb5c0b43d626f3a993544ebe70df5ab1 verified. Source51 unchanged before/after. Protected6777/preexisting1052/acceptedTask6raw1381/refs/index preserved. Nine historical seals (22/63/131/88/49/94/56/64/74 files) remain byte-exact.

Five offline phases PASS_REUSED through repository harness exact source/helper/authority/executable fingerprints from sealed current QA5: fresh prior-run484 Python/39JS, project/USD/unittest/build all exit0. No redundant rerun. New bounded native readiness/cleanup15 PASS_CURRENT and production browser Connect PASS_CURRENT. Actual public scene/frame/same-editor-service health was freshly established before participant actions. Older scientific trial observations remain immutable; no broader native acceptance is inferred. Raw dependency/profile before/after fingerprints retained with no exclusions; current profile evolution is not claimed byte-identical.

## Cleanup and unexecuted work

Owned Kit35444/HTTPSparent22868 naturally exited0. Fifteen assertions passed including XR inactive, public same-context frame barrier, released writer/workers/subscription/claim, stopped timeline and unsaved stage close. Scene bytes unchanged; Kit log contains no Error/AssertionError/traceback. Identity-aware cleanup found no remaining owned helpers or listeners19443/19444/49100; no process killed. Only matching external control/interface/proof removed; Root removed approved temporary D proof after enrollment. Persistent local CA/cert/key/trust and owner processes/browser task tab/console preserved.

Strict first-failure stopped testing. Meta visual/head-look/pinch selection, separate original IWER/native decoded stereo/UI/lifecycle/loss, remaining native regression/compatibility/faults, Tier4 security/resources and final confidence are NOT_EXECUTED and block PASS. Browser experience score2/5 for observed portion: trusted manual enrollment, Connect and catalog work; required immersive entry fails. No physical Quest capability, media, eye gaze or hand tracking claimed.

Evidence: meta/browser/connected.json + connected.jpg; meta/browser/xr_failure.json + xr_failure.jpg; operator_console_observation.json; meta/meta_after_entry.png/json; native samples/checks/journal; complete kit.log/console.log/parent.log; exact cleanup/dependency receipts; phase_checkpoint_final.json and verdict.json. Root owns final classification/routing to HUMAN_REVIEW_REQUIRED after exhausted original3 plus owneradditional2. The newly owner-requested Research-only proposal is a separate future Root dispatch and does not alter QA5 FAIL.
'''
(OUT/'report.md').write_text(report,encoding='utf-8')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';raw=manifest.read_bytes();text=raw.decode();nl='\r\n' if b'\r\n' in raw else '\n'
entry='''### Cumulative QA5 final — FAIL (2026-10-08)

Same cycle resumed after bounded operator wait. Independent READY105/source51/all prior
seals verified. Five exact offline PASS_REUSED from fresh QA5 484Python/39JS/fourcommands;
new native15 assertions and production owner-enrolled Connect/catalog PASS_CURRENT.
First failed Tier3: one normal EnterXR emitted XR unavailable and finite diagnostic
18:32:58.284UTC. Browser tool retained only XRView failure Object. Owner manually
expanded the existing record: request_session / NotSupportedError, SDKfactory=true,
session_created=false, cleanup_error_name=null. Operator text provenance distinct from
tool evidence. Recommend ENVIRONMENT_ERROR; exact unsupported feature/runtime cause
UNKNOWN. Actual Meta screenshot remains enabled/ready without session/panel. No IWER,
retry, selection/lifecycle/hand action, hiddenJS or settings/security workaround.

Kit35444/HTTPS22868 natural exit0; all15 readiness/cleanup assertions, source51/prior641
sealed files/protected baseline pass. Native EMPTY/IDLE,time0,event0,XRoff; journal header
only. Grant548.256s remained at later stop. No owned process/listener remains, no kills;
matching ephemeral configs/proof removed, persistent TLS and owner tab/console preserved.
Remaining Meta UI/pinch, separate IWER/decodedstereo/native remainder/Tier4/confidence
NOT_EXECUTED block PASS. Final checkpoint/report/verdict in qa_cycle_5_resume_20261008.
Original3/3 plus additional2/2 exhausted; no new QA authorized. Owner separately requests\nResearch-only investigation/proposal after sealing; no implementation. Root owns final
HUMAN_REVIEW_REQUIRED routing. No production edit or Git action by QA.

'''
assert '### Cumulative QA5 final — FAIL' not in text
manifest.write_bytes(text.replace('## 11. Orchestrator routing decision',entry.replace('\n',nl)+'## 11. Orchestrator routing decision').encode())
o.save('manifest_section10_append_receipt.json',{'before_sha256':hashlib.sha256(raw).hexdigest(),'after_sha256':o.sha(manifest),'section':10})
o.save('sealed_hashes.json',{str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'})
for name in ('report.md','verdict.json','phase_checkpoint_final.json','sealed_hashes.json'):print(name,o.sha(OUT/name))
