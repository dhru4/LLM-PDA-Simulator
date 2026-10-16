import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
N=Path(__file__).resolve().parent;E=N.parent;Q=E/'qa_cycle_17';R=E.parents[3];H=Q/'browser_residual_v2'
sys.path.insert(0,str(R));sys.path.insert(0,str(Q))
import source_expectations_v17 as o
from tools.qa import qa_harness as q
read=o.read;sha=o.sha
def save(n,v):(N/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
before=read(N/'dependency_before.json');after=read(N/'dependency_after.json')
assert before['source']==after['source']==o.snapshot() and after['source']['count']==54 and not after['source']['mismatches']
assert before['static_pins']==after['static_pins']==read(H/'recipe.json')['static_pins']
assert sha(H/'freeze.json')=='d9a91e6c21effd1d7d97a9be5be767baeb3aefb900afcf05d7548a987530ef82'
assert all(sha(H/p)==h for p,h in read(H/'freeze.json')['files'].items())
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert q.sha256_json(read(o.WARNING_ANCHOR))=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
assert sha(E/'orchestrator/pre_qa_28_placement_batch_ready.json')=='ea3f003b3b042c2ba7fd6f42b74fe694fe46b7b56d936e0978d3b456a5b537b3'
prior=(E/'qa_cycle_17_browser_residual_v1_resume1/finalize.py').read_text();segment=prior[prior.index('prior='):prior.index('assert count==3121')]
ns={'read':read,'sha':sha,'E':E,'Q':Q,'N':N};exec(segment,ns);count=ns['count'];assert count==3121
base=E/'qa_cycle_17_browser_residual_v1_resume1';assert sha(base/'sealed_hashes.json')=='f45b6933d2d56aeacbd29c05986e5c2c64db368cf48a54a02527b0c477d3e266'
for p,h in read(base/'sealed_hashes.json').items():assert sha(base/p)==h;count+=1
assert count==3185;pres=o.preservation();assert not pres['failures']
checks=read(N/'native_checks.json');package=read(N/'native_package_admission.json');samples=[json.loads(s) for s in (N/'native_samples.ndjson').read_text().splitlines()]
assert len(checks)==51 and all(x['passed'] for x in checks) and package['passed'] and len(package['checks'])==79
assert read(N/'exit.json')=={'code':0,'natural':True} and read(N/'quit.json')['code']==0 and read(N/'quit.json')['trials']==1
quality=read(N/'observer_quality.json');assert quality['sample_count']==quality['written_samples']==len(samples)==2692 and not quality['failed'] and not quality['sample_overflow']
assert not read(N/'control_profile.json')['armed']
fields=('runtime_state','event_sequence','preparation','time_s','events_fired','logger_active','timeline')
def equal(a,b):
 x=read(N/f'boundary_{a}_before.json');y=read(N/f'boundary_{b}_before.json');return all(x[k]==y[k] for k in fields)
assert equal('selected','input_cancelled') and sha(N/'journal_selected_before.ndjson')==sha(N/'journal_input_cancelled_before.ndjson')
assert equal('ready','confirm_cancelled') and sha(N/'journal_ready_before.ndjson')==sha(N/'journal_confirm_cancelled_before.ndjson')
assert sha(N/'journal_completed_before.ndjson')==sha(N/'journal_complete_exit_before.ndjson')
loss=read(N/'boundary_control_loss_before.json');lost=read(N/'boundary_control_loss_after.json');recovered=read(N/'boundary_control_recovered_before.json')
assert all(loss[k]==lost[k]==recovered[k] for k in fields) and recovered['session_generation']!=loss['session_generation']
journal=[json.loads(x) for x in (N/'command_journal.ndjson').read_text().splitlines()]
outcomes=[x for x in journal if x.get('phase')=='outcome'];assert [(x['command'],x['accepted']) for x in outcomes]==[('PREPARE',True),('START',True)]
assert any(s['trial_state']=='COMPLETE' and not s['logger_active'] for s in samples)
ledger=[json.loads(x) for x in (N/'browser_actions.ndjson').read_text().splitlines()]
assert 'Demo stopped.' in (N/'completed_exit_result.txt').read_text() and 'Pinch press' not in (N/'completed_exit_result.txt').read_text()
assert 'Complete' in (N/'generation2_connected.txt').read_text() and 'XR unavailable.' in (N/'generation2_entered.txt').read_text()
assert not (N/'boundary_media_loss_before.json').exists() and not (N/'cleanup_running_abort.json').exists()
cleanup=read(N/'final_owned_cleanup.json');assert not cleanup['owned_processes'] and not cleanup['listeners'] and not cleanup['temporary_D_proof_exists']
assert read(N/'https_shutdown.json')['returned'] and read(N/'credentials_cleanup.json')['all_absent']
assert before['profile']['settings']==after['profile']['settings']
assert [x for x in read(N/'processes_before.json') if x['Name'].lower()=='metaxrsimulator.exe']==[x for x in read(N/'processes_after.json') if x['Name'].lower()=='metaxrsimulator.exe']
save('preservation.json',{'source54_exact':True,'static86_exact':True,'frozen_helpers_exact':True,'prior_files_exact':count,'protected':pres,'profile_before':before['profile'],'profile_after':after['profile'],'other_drift':'UNKNOWN','exclusions':[],'preexisting_meta_unchanged':True})
scope=[
 ('T32-B1-resume2-catalog-cancellation','PASS_CURRENT','Actual simulated catalog pinch plus held hand loss and blur cancellation; no activation, exact journal/state unchanged; target catalog, not Prepare'),
 ('T32-B1-resume2-confirmation-cancel','PASS_CURRENT','START/RESET/EXIT opened and Cancel acquired by simulated head/pinch; exact Ready/journal/event/preparation unchanged'),
 ('T32-B1-resume2-control-reconnect','PASS_CURRENT','Stopped public Dispatcher.invalidate produced lost UI; ordinary Connect fresh generation/current Ready with no mutation/autoSTART; host session loss, not network outage'),
 ('T32-B1-resume2-completed-EXIT','PASS_CURRENT','One actual no_warning trial naturally completed; later explicit EXIT/Confirm gave Demo stopped/input removal and unchanged journal/no ABORT; current subsequent Connect showed Complete'),
 ('T32-B1-resume2-running-EXIT','NOT_EXECUTED','Required running ABORT not acquired within 11s: START01:33:44.874, modal Confirm focus01:33:53.431, next action01:34:52.229; TEST_ERROR timing, zero ABORT'),
 ('T32-B1-resume2-view-reentry','FAIL','After completed EXIT, ordinary Connect showed Complete then one Enter XR showed XR unavailable; exact internal exception unavailable, cause UNKNOWN'),
 ('T32-B1-resume2-three-generations-aborted-reconnect','NOT_EXECUTED','Only first generation decoded; second entry failed, no third; no aborted-trial branch'),
 ('T32-B1-resume2-final-profile-loss','NOT_EXECUTED','No request_disable_profile acceptance action after re-entry failure; normal teardown is not loss-test proof'),
 ('T32-B1-resume2-native-cleanup','PASS_CURRENT','51 native assertions all passed, writer2692/2692, runtime/claim/resources/barriers/unsavedstage release, Kit21428 natural0; parent identity-guard failure separately retained'),
 ('T32-final-security-confidence-union','NOT_EXECUTED','Eligible previous proofs preserved; final acceptance remains blocked by running EXIT and view/loss/repeated-generation gaps')]
save('current_scope.json',{'checks':[{'check_id':a,'status':b,'scope':c} for a,b,c in scope],'actions':10,'trial_count':1,'journal_outcomes':[{'command':x['command'],'accepted':x['accepted']} for x in outcomes],'native_assertions':51,'package_assertions':79,'complete_samples':2692,'new_quality_profile':'NOT_EXECUTED; eligible prior evidence retained','acquisition_deviation':read(N/'acquisition_deviation.json'),'tool_errors':['Two stale DOM node clicks before Prepare made no action; refreshed node/click same call succeeded','Running EXIT Confirm acquisition was delayed beyond trial; no retry','Parent cleanup identity assertion prevented its remaining receipts; separate exact-hash cleanup completed without identity bypass/process kill']})
verdict={'verdict':'FAIL','classification':'UNKNOWN','first_failed_tier':3,'first_uncovered_required_case':{'case':'running EXIT accepted ABORT','classification':'TEST_ERROR','cause':'observed browser-action scheduling missed 11s trial; no ABORT or production failure inferred'},'new_observed_failure':{'case':'second ordinary Enter XR after completed EXIT','utc':'2026-10-11T01:36:21.647Z','public_ui':'XR unavailable.','internal_diagnostic':'NOT_RECORDED','underlying_cause':'UNKNOWN','same_native_crash':False},'native_exit':0,'parent_exit':1,'parent_failure':'owned-helper identity guard assertion after successful native exit and HTTPS shutdown; no bypass/kill; subsequent inventory absent','trials':1,'source54_exact':True,'prior_files_exact':3185,'automatic_retry':False,'full_task_pass':False,'proposal':'Owner review of the recorded re-entry boundary, then narrowly approved diagnosis/fix only if demonstrated; separately schedule remaining running EXIT in one bounded supported browser sequence to avoid cross-turn delay. No implementation, investigation or further retry performed.'}
save('verdict.json',verdict)
mapping=read(Q/'final_reconciliation_B1_pending/mapping.json')
for item in mapping['references'].values():assert sha(R/item['path'])==item['sha256']
mapping.update(schema='task32_final_independent_reconciliation_B1_resume2_v1',runtime_authorized=False,overall_pass=False,prior_mapping_sha256=sha(Q/'final_reconciliation_B1_pending/mapping.json'),current_scope=read(N/'current_scope.json'),current_verdict=verdict,remaining_exact=['Running EXIT: one accepted durable ABORT and fresh nonrunning before disposal','Aborted-state reconnect and required repeated actual browser media generations','Actual final native-profile loss feedback/input/media cleanup without service mutation','Final full acceptance/security/confidence union after these facts pass'],provenance_limits=['IWER is simulated desktop head/hand input, not Meta or physical headset','Eligible installed Meta native left-eye text and original Windows playback initiation remain separately reused; no audible/loudness/Meta decoded-audio claim','No interpretation of 101/listeners as decoded media','Original renderer guard uncertainty retained under owner bounded container decision','Historical raw profile differences not restored/excluded; each current run admitted independently'])
save('final_reconciliation.json',mapping)
cp=q.load_checkpoint(E/'qa_cycle_17_browser_residual_v1_resume1/phase_checkpoint.json');deps={'admission':sha(N/'admission_copy.json'),'helper_freeze':sha(H/'freeze.json'),'before':before,'after':after};paths=[p for p in after['static_pins'] if not Path(p).is_absolute()];fp=q.fingerprint(R,paths,deps);ev={p.name:sha(p) for p in N.iterdir() if p.is_file() and p.suffix in ('.json','.ndjson','.txt','.jpg')}
for cid,status,detail in scope:cp['checks'].append({'check_id':cid,'status':status,'origin':{'task':'TASK-0032','cycle':17,'commit':cp['checks'][0]['origin']['commit']},'candidate':after['source']['sha256'],'reference':None,'domains':['browser','media','lifecycle'],'dependencies':deps,'valid':True,'invalidation_reason':None,'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'dependency_facts':deps,'evidence':ev,'scope':detail})
cp.update(state='B1_RESUME2_FAILED_REENTRY',verdict='FAIL',classification='UNKNOWN',overall_qa_complete=False,verdict_scope='Current B1 and final Task7 acceptance gate; historical scoped positive proof retained');assert not q.validate_checkpoint(cp);q.save_checkpoint(N/'phase_checkpoint.json',cp)
(N/'report.md').write_text('''# B1 resume2: FAIL / UNKNOWN

The one owner-authorized restart did not repeat the native crash. Kit21428 exited naturally0 with all51 native assertions passing. The remaining browser gate still fails: after a successful completed-trial EXIT, explicit Connect showed Complete, then one Enter XR showed XR unavailable at01:36:21.647Z. No second decoded generation was established. The internal error was not captured; its cause remains UNKNOWN. No investigation, retry, source edit or additional trial followed.

Fresh manual enrollment, trusted TLS, package79/native setup and actual cockpit/highway pixels in BOTH browser views passed. Catalog selection used simulated head-look/pinch. Root approved cancellation on the selectable catalog because the fixed5-degree acquisition did not reach Prepare: held hand loss and blur each cancelled the press. The catalog target is recorded explicitly; journal bytes and authoritative state/event/preparation/time/logger stayed unchanged. Ordinary visible DOM Prepare then produced an accepted durable receipt. START, RESET and EXIT modal Cancel each used actual simulated pinch, with zero command-journal/state delta.

Stopped public Dispatcher.invalidate produced Connection lost feedback and disabled controls. Ordinary Connect established a fresh session and Ready without mutation or autoSTART. This proves host-session retirement/reconnection, not network outage. Actual first-generation media and input remained simulated IWER; separate native Meta evidence is retained and is not replaced by this browser tier.

Exactly one unchanged no_warning trial START was accepted01:33:44.874. Running EXIT focus was observed01:33:45.555 and Confirm focus01:33:53.431, but the following browser action was not completed until01:34:52.229. Natural completion had already occurred at11.016simseconds; no ABORT was journaled. This is TEST_ERROR acquisition timing, not a demonstrated product defect. Running-EXIT remains NOT_EXECUTED. Later stopped EXIT/Confirm reached Demo stopped and removed the canvas/input controls; its journal was byte-identical/no ABORT. Fresh subsequent Connect showed Complete before the failed Enter XR. The transient late-confirmation copy (Demo changed / Could not load the demo) is retained without root-cause interpretation.

No second trial, native profile-loss request, aborted reconnect or third media generation occurred. Root permitted only safe existing completed-EXIT/final-loss continuation after the timing miss; re-entry failure stopped it. Remaining required running ABORT/repeated-generation/aborted reconnect/final native-profile-loss checks and final confidence remain incomplete. Prior warning placement/expiry/reset, installed Meta left-eye text/Windows playback initiation, desktop/protocol/reset, renewal, sentinel/managed ownership and pre/post audit quarantine proofs remain separately preserved with their original limits.

Cleanup: native51/51, writer2692 accepted=written/nooverflow/failedfalse, one trial, XR inactive, media/gateway/claim released, original runtime restored, same-context barriers and unsaved stage close, natural Kit0. Parent21284 returned1 at its post-native owned-helper identity comparison guard; no identity bypass or kill occurred. Fresh independent inventory showed all owned processes/children/listeners absent. HTTPS returned; exact hash-matched C temporary credentials removed in a separate completion receipt, approved D proof absent, persistent TLS and preexisting Meta untouched. No clean parent0 claim. Complete NDJSON retains all2692 rows despite convenience-ring overwrites; no repeated profiling/quality experiment.

Both supplied anchor digests/Gate118/source54/static86/frozen helpers and3185 historical sealed artifacts remain exact. Raw current profile before/after and unchanged three safe setting records are recorded; other drift UNKNOWN, no restoration/exclusion. The existing frozen-obligation/security mapping is retained, supplemented only with current scoped outcomes and explicit missing checks. No full Task7 PASS or Git operation.

Proposed next step for owner review: a narrowly scoped review of the recorded re-entry failure boundary, repair only if a cause is demonstrated, and only the remaining running-EXIT/repeated-view/loss acceptance afterward. The running-EXIT action sequence must execute within one bounded supported browser call to avoid another cross-turn timing miss. No such diagnosis, implementation or next session is authorized/performed here.
''',encoding='utf-8')
manifest=R/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';t=manifest.read_text(encoding='utf-8');entry='''### QA17 B1 resume2 — partial passes; FAIL / UNKNOWN re-entry

One authorized restart completed without repeated crash: Kit21428 natural0,51 native checks and2692/2692 writer rows passed. Actual BOTH decoded IWER views/catalog simulated pinch; catalog held-hand/blur cancellation and START/RESET/EXIT Cancel exact journal/state-zero-delta; stopped public session invalidation/ordinary reconnect; one no_warning natural completion and completed EXIT/noABORT/disposal passed scoped. Running EXIT missed11s due action scheduling (Confirm focus01:33:53.431, next action01:34:52.229), TEST_ERROR/unexecuted ABORT, no extra trial. Second ordinary Connect showed Complete, EnterXR01:36:21.647 returned XR unavailable; cause UNKNOWN, no second decoded generation/finalprofileloss/third generation. Stop/no diagnosis/retry. Parent cleanup identity guard returned1 after native0/HTTPS; separate exact-hash cleanup and fresh inventory verified absence without kill/bypass. Source54/static86/prior3185 exact; immutable qa_cycle_17_browser_residual_v1_resume2 report/checkpoint/final_reconciliation. Previous Meta/native/audio/security/audit proofs retained, no physicalMeta/browser substitution/fullTask7PASS/Git or count change.

''';assert entry.splitlines()[0] not in t;manifest.write_text(t.replace('## 11. Orchestrator routing decision',entry+'## 11. Orchestrator routing decision',1),encoding='utf-8')
save('sealed_hashes.json',{p.relative_to(N).as_posix():sha(p) for p in N.rglob('*') if p.is_file() and p.name!='sealed_hashes.json' and '__pycache__' not in p.parts})
print(json.dumps({'files':len(read(N/'sealed_hashes.json')),'profile_after':after['profile']['raw_sha256'],**{p:sha(N/p) for p in ['sealed_hashes.json','report.md','verdict.json','phase_checkpoint.json','final_reconciliation.json']}}))
