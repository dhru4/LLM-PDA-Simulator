"""Preserve the complete prior admission checks and add narrow remaining-run checks."""
from pathlib import Path
HERE=Path(__file__).resolve().parent
source=(HERE/'admit_deleted_program_reentry.py').read_text(encoding='utf-8')
replacements={
 "assert sha(profile)=='98c96ab5da8223065282a40c209fec40568e2b4fd64735a3774c30c8d6cb46b2'":"assert sha(profile)=='8946ee47d7f5758bc45a9d88009c0fe4af182a8a676c15fe6f29789bebe02aac'",
 "assert pf==recipe['profile_facts']":"assert pf==remaining_recipe['profile_facts']",
 'assert sealed_count==4076':'assert sealed_count==4262',
 "assert recipe['proposed_output']=='docs/qa/evidence/TASK-0032/qa_cycle_18_deleted_program_reentry_v1' and not (ROOT/recipe['proposed_output']).exists()":"assert remaining_recipe['proposed_output']=='docs/qa/evidence/TASK-0032/qa_cycle_18_remaining_error_collection_v1' and not (ROOT/remaining_recipe['proposed_output']).exists()",
 "dest=E/'orchestrator/qa18_deleted_program_reentry_v1_admission.json';assert not dest.exists()":"dest=E/'orchestrator/qa18_remaining_error_collection_v1_admission.json';assert not dest.exists()",
}
for before,after in replacements.items():
 assert source.count(before)==1,before
 source=source.replace(before,after)
insert='''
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
'''
needle="profile=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json')"
assert source.count(needle)==1
source=source.replace(needle,insert+'\n'+needle)
update='''
receipt.update({'schema':'task32_root_remaining_error_collection_v1_admission','helper_freeze_sha256':remaining_pins['freeze.json'],'recipe_sha256':remaining_pins['recipe.json'],'output':remaining_recipe['proposed_output'],'remaining_pins':remaining_pins,'bounds':remaining_recipe['bounds'],'diagnostic_bounds':remaining_recipe['diagnostic_bounds'],'owner_authorization':'save this evidence and continue on the remaining tests then research all errors together','source_changed':False,'tests_replayed':False,'existing_input_failure':'GEN2_CONFIRM_FOCUS OPEN_UNKNOWN'})
receipt['verified'].update({'original_helpers':42,'remaining_helpers':24,'affected_QA_guard_fresh':7,'offline_rows_exact_reused':9})
receipt['rules']='ONE owner-authorized remaining collection session: one unchanged no_warning trial max, two ordinary Connect/Enter max, one completedEXIT max, one public profileloss max. Fresh manual enrollment after actual native/package/TLS and accepted installed inventory before finite credentials. Visible DOM selection/Prepare/STARTmodalConfirm/completedEXITConfirm may establish prerequisites only; record provenance and keep all XR focus/pinch failures OPEN. At most one acceptedSTART/no duplicate submission after uncertainty, genuine settled COMPLETE/trialcount1/acceptedSTART1/ABORT0, exact state/journal seal before completedEXIT/reentry. Actual generation-specific Connected/stream_started/BOTHdecoded is separate from native unlock. Final profileloss requires strict stopped healthy owned active view/state/journal equality/once. Exclusive zero-trial fallback requires noacceptedSTART/IDLE/time0/stopped/healthyview and cannot claim COMPLETEreentry. No hiddenJS/servicecommands, autoSTART, retry/search, thirdentry, leaseextension, source/science/security/wording changes, Meta/warning/audio/quality/desktop/security replay. Collect independent already-scoped errors without repair or Research between items; nativecrash/unsafeownership closes runtime, no crashinvestigation. No safe restored view leaves browserloss dependency-blocked. Preserve all failures and exact current/prior proofs; final confidence cannotPASS while required inputfailureOPEN. Strict native/parent cleanup/identity guards unchanged. Batch Research after reachable remaining checks sealed. Same17/noincrement/Git/fullPASS.'
'''
needle="dest=E/'orchestrator/qa18_remaining_error_collection_v1_admission.json';assert not dest.exists()"
assert source.count(needle)==1
source=source.replace(needle,update+'\n'+needle)
destination=HERE/'admit_remaining_error_collection_v1.py';assert not destination.exists()
destination.write_text(source,encoding='utf-8')
print(str(destination))
