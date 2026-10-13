"""Root exact combined runtime admission after independently reviewed repair and QA."""
import hashlib,importlib.util,json,re,sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[5];E=ROOT/'docs/qa/evidence/TASK-0032';H=E/'qa_cycle_18/deleted_program_reentry_v1'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(H))
from tools.qa import qa_harness as q
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def load(name,p):
    s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
pins={'freeze.json':'893fa7357d16dfe090bec185880bfa0a2a734f20972a339a74394e6f009b23e3','recipe.json':'1443e04649d331b8d03e71fb3864c2e83e9e63ca2a535ebf980e09274dede4ff','phase_checkpoint_offline.json':'7c9a4741bd5ef8547f132ce03f6b97025881cd22010594cea9ce427a7bf605ab','report.md':'bd0b700aa03e6270640791a65cba6b3682efd7d275495fe86e48cafbdce8be6d','repair_impact.json':'89b7b22f2a242822d325e6f3012f9aae93b014e2f5c7227e1adf423c8a9e458f','reuse_decision.json':'85bed872741dd021c02fa792b00c84c13dd67c8703a76e39bf7744f1a79ab823'}
for p,h in pins.items():assert sha(H/p)==h,p
frozen=read(H/'freeze.json')['files'];assert len(frozen)==42
for p,h in frozen.items():assert sha(H/p)==h,p
recipe=read(H/'recipe.json');assert len(recipe['static_pins'])==recipe['static_pin_count']==93
for p,h in recipe['static_pins'].items():assert sha(Path(p) if Path(p).is_absolute() else ROOT/p)==h,p
package=read(H/'package_manifest.json');assert len(package['files'])==42
for p,h in package['files'].items():assert sha(Path(package['path'])/p)==h,p
o=load('root_restore_source',H/'source_expectations_restore.py');source=o.snapshot()
assert source['count']==54 and source['unchanged']==51 and not source['mismatches']
assert o.CHECKPOINT_SHA=='a0417150e0983d2f30ee21818a2bedec20ea23b06d2025a456045bf99f15b10e'
assert not o.preservation()['failures']
gate=E/'orchestrator/pre_qa_30_deleted_program_ready.json'
assert sha(gate)=='aca5717cb613cd867038531d9cb2bda4672d36fe9e4984f886aaf30717462569' and read(gate)['result']=='PRE_QA_READY'
anchor=Path('C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task32-xr7-preqa-anchor-trust-complete.json')
expected='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a';warning_expected='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
assert q.sha256_json(read(anchor))==expected and q.sha256_json(read(anchor.with_name('task32-cycle15-warning-anchor.json')))==warning_expected
old=H.with_name('combined_reentry_v3');diag=H.with_name('reentry_diagnostic_v2')
for name in ('bootstrap.py','preflight.py','package_manifest.json','observation.py','residual_observation.py','publication.py','native_observer.py','phase_guard.py','cleanup_steps.py','test_cleanup_steps.py','test_phase_guard.py'):assert sha(H/name)==sha(old/name),name
assert (H/'supervisor.py').read_text(encoding='utf-8-sig')==(old/'supervisor.py').read_text(encoding='utf-8-sig').replace('import source_expectations_v17 as o','import source_expectations_restore as o')
assert (H/'running_exit.mjs').read_text(encoding='utf-8-sig')==(old/'running_exit.mjs').read_text(encoding='utf-8-sig').replace('qa_cycle_18_combined_reentry_v3','qa_cycle_18_deleted_program_reentry_v1')
assert sha(H/'diagnostic_schema.mjs')==sha(diag/'diagnostic_schema.mjs')
assert (H/'console_capture.mjs').read_text(encoding='utf-8-sig')==(diag/'console_capture.mjs').read_text(encoding='utf-8-sig').replace('qa_cycle_18_reentry_diagnostic_v2','qa_cycle_18_deleted_program_reentry_v1')

N=H.with_name('remaining_error_collection_v1')
remaining_pins={'freeze.json':'b93d1c92f267f754a02525e2dd04115a5bbb0a6c62ad25b8c8abba1dff7e5321','recipe.json':'d7a90fa87e8252f69ea0450f21959d64181e7d5c5fa5d5506243af82a437675c','impact.json':'2f5d3f485c78f43b58d37747a46f01026a1cc0922ddf7856e0c71fb84f982699','reuse.json':'a875bfada6655a5f145f5dbc1d19323d1855dcae18db1446bf1edd1119096377','verification.json':'31ee283ef2dacec2ff1bbcb533b26288c92ec4bc7c37c7377568b730e05528f3','current_profile.json':'1b2a2d94044626d01f3a6e58c09f80436f76c7ae2dc4075c4fc451d05917e396','helper_guard.log':'20b2eb607796f4ad889322e2424b84ba2f850416fd747090026b3f9f397f54a3'}
for name,digest in remaining_pins.items():assert sha(N/name)==digest,name
remaining_files=read(N/'freeze.json')['files'];assert len(remaining_files)==24
for name,digest in remaining_files.items():assert sha(N/name)==digest,name
prior=H.with_name('deleted_program_reentry_resume1_v1')
assert sha(prior/'freeze.json')=='dacc4fc2712d2cc89633c2147d1faced69407276eaa42df8e7eabf7fec6dc7c1'
unchanged={'bootstrap.py','cleanup_steps.py','diagnostic_schema.mjs','observation.py','preflight.py','publication.py','residual_observation.py','source_expectations_restore.py','package_manifest.json'}
for name in unchanged:assert sha(N/name)==sha(prior/name),name
assert (N/'supervisor.py').read_bytes()==(prior/'supervisor.py').read_bytes().replace(b"'max_trials':2",b"'max_trials':1")
assert (N/'console_capture.mjs').read_bytes()==(prior/'console_capture.mjs').read_bytes().replace(b'qa_cycle_18_deleted_program_reentry_v1_resume1',b'qa_cycle_18_remaining_error_collection_v1')
remaining_recipe=read(N/'recipe.json')
for key in ('source_checkpoint_sha256','gate_sha256','original_anchor_expected','warning_anchor_expected','static_pins','static_pin_count','runtime_files','manual_enrollment','loss_seams','scope_rows','obligation_source','security_proof','reused','gate_path','approved_source_delta'):
 assert remaining_recipe[key]==recipe[key],key
bounded=dict(recipe['bounds']);bounded.update(max_trials=1,snapshots=9);assert remaining_recipe['bounds']==bounded
diagnostic=dict(recipe['diagnostic_bounds']);diagnostic.update(connects=2,xr_entry_attempts=2,local_exit=1);assert remaining_recipe['diagnostic_bounds']==diagnostic
assert not remaining_recipe['runtime_authorized'] and not remaining_recipe['source_edits'] and not remaining_recipe['overall_pass']
helper=read(N/'helper_guard.json');assert helper['exit']==0 and helper['only_affected_QA_fixture'] and helper['runtime']==o.facts()
log=(N/'helper_guard.log').read_text(encoding='utf-8-sig');assert 'Ran 7 tests' in log and log.rstrip().endswith('OK') and len(re.findall(r'^test_.* \.\.\. ok$',log,re.M))==7
assert read(N/'impact.json')['classification']=='DETERMINATE_QA_HELPER_ONLY' and read(N/'impact.json')['production_delta']==[]
reuse=read(N/'reuse.json');assert reuse['source_unchanged'] and reuse['all_dependency_projections_exact'] and reuse['GEN2_CONFIRM_FOCUS']=='OPEN_UNKNOWN'
assert sha(prior/'phase_checkpoint_offline_resume.json')=='9b767ffa1ef593a7a483e00cacfdc5d380a758d146ef10fdb4191ae0c7e1b1c8'
assert read(prior/'phase_checkpoint_offline_resume.json')['checks']==read(H/'phase_checkpoint_offline.json')['checks']
assert set(reuse['eligible_rows'])=={row['check_id'] for row in read(H/'phase_checkpoint_offline.json')['checks']}
assert sha(E/'qa_cycle_18_deleted_program_reentry_v1_resume1/sealed_hashes.json')=='15c2308a407ff9b1af1d8b4e7dd99de66d3c605ec99247fcb51a9f3843355de6'
assert sha(E/'orchestrator/qa18_reentry_resume1_partial_review.json')=='dc33b321ccf89396bb008143775ebc8f515c9335f8544848afe29578bc7d9c26'

profile=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json')
assert sha(profile)=='8946ee47d7f5758bc45a9d88009c0fe4af182a8a676c15fe6f29789bebe02aac'
assert sha(profile.parents[2]/'llmpda.sim/0.1/user.config.json')=='7673c04d7f7eaadd8e288c749868dd2f600a69da30fe8bb77a122d71bb643cac'
pf=load('root_restore_preflight',H/'preflight.py').profile_snapshot(profile);assert pf==remaining_recipe['profile_facts']
reuse=read(H/'reuse_decision.json')['comparisons'];assert len(reuse)==4
for row in reuse:
    assert set(row['projection_excludes'])<=set(o.DELTA)|set(o.prior.DELTA)
    if row['check_id']=='T32-warning-helper16':assert not row['projection_excludes']
    original=row['original_fingerprint'];ref=row['reference']
    assert ref['files']==[f for f in original['files'] if f['path'] not in row['projection_excludes']]
    now=q.fingerprint(ROOT,[f['path'] for f in ref['files']],ref['metadata'])
    assert now==row['current'] and q.compare_fingerprints(ref,now)['result']=='REUSE'
    for p,h in row['evidence_verified'].items():assert sha(ROOT/p)==h,p
cp=read(H/'phase_checkpoint_offline.json');mapping=cp['map'];assert set(sum(mapping['domain_paths'].values(),[]))==set(o.DELTA)
unaffected={'T32-project','T32-usd','T32-build','T32-warning-helper16'};affected={'T32-javascript','T32-composition-unit24','T32-unittest'}
before={'checks':[]};fps={}
for row in cp['checks']:
    assert row['valid']
    if row['status']=='PASS_CURRENT':
        for p,h in row['evidence'].items():assert sha(ROOT/p)==h,p
    ident=row['check_id']
    if ident in unaffected|affected:
        before['checks'].append({'check_id':ident,'status':'PASS_CURRENT','domains':['unaffected'] if ident in unaffected else ['panel_gl','composition_test'],'dependencies':[],**({'fingerprint_digest':row['fingerprint_digest']} if ident in unaffected else {})})
        if ident in unaffected:fps[ident]=row['fingerprint_digest']
impact=q.repair_impact(list(o.DELTA),before,mapping,current_fingerprints=fps)
assert impact==read(H/'repair_impact.json') and impact['result']=='DETERMINATE'
assert {r['check_id'] for r in impact['checks'] if r['action']=='REUSE'}==unaffected
assert {r['check_id'] for r in impact['checks'] if r['action']=='INVALIDATE'}==affected
for phase,n in (('javascript',63),('composition',24),('unittest',517),('helper_console',9),('helper_running_exit',4)):
    facts=read(H/(phase+'.json'));assert facts['exit']==0 and facts['runtime_before']==facts['runtime_after']==o.facts()
    log=(H/(phase+'.log')).read_text(encoding='utf-8-sig')
    assert (re.search(r'^(?:#|ℹ) tests '+str(n)+r'$',log,re.M) and re.search(r'^(?:#|ℹ) skipped 0$',log,re.M)) if phase in {'javascript','helper_console','helper_running_exit'} else re.search(r'Ran '+str(n)+r' tests',log)
hr=read(H/'helper_reuse.json');assert hr['status']=='PASS_REUSED' and hr['no_reexecution'] and hr['runtime']==o.facts()
assert sha(old/'tests.json')==hr['phase_guard']['tests_sha256'] and sha(old/'affected_test_0.log')==hr['phase_guard']['log_sha256']
assert sha(diag/'helper_cleanup.json')==hr['cleanup3']['result_sha256'] and sha(diag/'helper_cleanup.log')==hr['cleanup3']['log_sha256']
sealed_count=0
for seal in sorted(E.rglob('*sealed_hashes.json')):
    entries=read(seal)
    for p,h in entries.items():
        path=ROOT/p if p.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/p
        assert sha(path)==h,str(path)
    sealed_count+=len(entries)
assert sealed_count==4262
assert recipe['bounds']==read(old/'recipe.json')['bounds'] and recipe['bounds']['max_trials']==2
assert recipe['diagnostic_bounds']==read(old/'recipe.json')['diagnostic_bounds']
assert remaining_recipe['proposed_output']=='docs/qa/evidence/TASK-0032/qa_cycle_18_remaining_error_collection_v1' and not (ROOT/remaining_recipe['proposed_output']).exists()
receipt={'schema':'task32_root_deleted_program_reentry_v1_admission','runtime_authorized':True,'date':'2026-10-11','helper_freeze_sha256':pins['freeze.json'],'recipe_sha256':pins['recipe.json'],'profile_facts':pf,'source_checkpoint_sha256':o.CHECKPOINT_SHA,'pre_qa_ready_sha256':sha(gate),'original_anchor_canonical_sha256':expected,'warning_anchor_canonical_sha256':warning_expected,'bounds':recipe['bounds'],'diagnostic_bounds':recipe['diagnostic_bounds'],'pins':pins,'output':recipe['proposed_output'],'verified':{'helpers':42,'source':54,'unchanged':51,'static':93,'package':42,'historical_sealed_entries':sealed_count,'impact':'DETERMINATE','offline_fresh':'63JS/24composition/517Python/console9/runningExit4','unaffected_scoped_reuse':4},'rules':'ONE shared session, existing exact combinedv3 owner order: gen1 BOTH decoded, approvedselect/PREPARE, first unchangedno_warning trial runningEXIT/Confirm with exactlyone durable ABORT and freshnonrunning beforedisposal; gen2 explicitABORTED reconnect/noautoSTART and actualgeneration-specificConnected/stream_started/BOTHdecoded. Only ifrestored unlock second unchangedno_warning trial to naturalCOMPLETE, completedlocalEXIT, gen3 exactCOMPLETE reconnect/BOTHdecoded. Then invariant comparison and finalfrozenstoppedpublicprofileloss. Max2trials/3Connect/3Enter/2EXIT, no automaticretry. Freshmanualenrollment afteractualnative79/service17/package/TLS readiness and acceptedinstalledinventory beforefinitecredentials. Only fixedfiniteconsole5fieldlegacy plus separatefactoryenum, qualifybeforeConnect. No screenshotcomparison, passedMeta/warning/audio/quality/desktop/securitytrial replay, hiddenJS/private/vendorpatch/errorclearing/canvasreset orproductionchanges. Persistentknownfailure ornewindependenterror/crash stops/seals/proposedplan; nocrashinvestigation. Strictownedcleanup/identityguards unchanged. No extra lease/launch. FinalTask7PASS requires actualremainingfacts and independently reconciledfrozensecurity/confidence union, notfirstgenerationorunitresults. No Git fromthisadmission.','counter':{'regular_production_repairs':17,'increment':0},'full_task_pass':False,'git_actions_authorized':False}

receipt.update({'schema':'task32_root_remaining_error_collection_v1_admission','helper_freeze_sha256':remaining_pins['freeze.json'],'recipe_sha256':remaining_pins['recipe.json'],'output':remaining_recipe['proposed_output'],'remaining_pins':remaining_pins,'bounds':remaining_recipe['bounds'],'diagnostic_bounds':remaining_recipe['diagnostic_bounds'],'owner_authorization':'save this evidence and continue on the remaining tests then research all errors together','source_changed':False,'tests_replayed':False,'existing_input_failure':'GEN2_CONFIRM_FOCUS OPEN_UNKNOWN'})
receipt['verified'].update({'original_helpers':42,'remaining_helpers':24,'affected_QA_guard_fresh':7,'offline_rows_exact_reused':9})
receipt['rules']='ONE owner-authorized remaining collection session: one unchanged no_warning trial max, two ordinary Connect/Enter max, one completedEXIT max, one public profileloss max. Fresh manual enrollment after actual native/package/TLS and accepted installed inventory before finite credentials. Visible DOM selection/Prepare/STARTmodalConfirm/completedEXITConfirm may establish prerequisites only; record provenance and keep all XR focus/pinch failures OPEN. At most one acceptedSTART/no duplicate submission after uncertainty, genuine settled COMPLETE/trialcount1/acceptedSTART1/ABORT0, exact state/journal seal before completedEXIT/reentry. Actual generation-specific Connected/stream_started/BOTHdecoded is separate from native unlock. Final profileloss requires strict stopped healthy owned active view/state/journal equality/once. Exclusive zero-trial fallback requires noacceptedSTART/IDLE/time0/stopped/healthyview and cannot claim COMPLETEreentry. No hiddenJS/servicecommands, autoSTART, retry/search, thirdentry, leaseextension, source/science/security/wording changes, Meta/warning/audio/quality/desktop/security replay. Collect independent already-scoped errors without repair or Research between items; nativecrash/unsafeownership closes runtime, no crashinvestigation. No safe restored view leaves browserloss dependency-blocked. Preserve all failures and exact current/prior proofs; final confidence cannotPASS while required inputfailureOPEN. Strict native/parent cleanup/identity guards unchanged. Batch Research after reachable remaining checks sealed. Same17/noincrement/Git/fullPASS.'

dest=E/'orchestrator/qa18_remaining_error_collection_v1_admission.json';assert not dest.exists()
dest.write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'admission':str(dest),'sha256':sha(dest),'sealed_files_verified':sealed_count,'runtime_started':False}))
