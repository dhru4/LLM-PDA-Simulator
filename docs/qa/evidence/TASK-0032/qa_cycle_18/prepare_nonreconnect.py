"""Prepare new QA-only files; never launch or mutate earlier frozen artifacts."""
import json,shutil,sys
from pathlib import Path
N=Path(__file__).resolve().parent;H=N/'remaining_nonreconnect_v1';B=N/'reentry_v1'
assert not H.exists();H.mkdir()
names=('bootstrap.py','preflight.py','package_manifest.json','observation.py','residual_observation.py','publication.py','native_observer.py','supervisor.py','cleanup_steps.py','diagnostic_schema.mjs','console_capture.mjs')
for name in names:shutil.copyfile(B/name,H/name)
text=(H/'console_capture.mjs').read_text().replace('/qa_cycle_18_reentry_v1','/qa_cycle_18_remaining_nonreconnect_v1')
(H/'console_capture.mjs').write_text(text,encoding='utf-8')
text=(H/'native_observer.py').read_text().replace('from publication import publish','from publication import publish\nfrom loss_guard import action_allowed, stopped_empty, unchanged')
old="""                check('action_schema',set(action)=={'action','label'} and name=='snapshot' and type(label) is str and label in ('connected','complete_exit','reconnected','final_connected') and label not in seen_actions)
                seen_actions.add(label)
                before=await boundary(label+'_before')
                write(f'action_{action_index}_result.json',{'passed':True,'action':name,'label':label,'utc':time.time()});action_index+=1"""
new="""                check('action_schema',action_allowed(action,seen_actions))
                seen_actions.add(label)
                before=await boundary(label+'_before')
                check('stopped_empty_'+label,stopped_empty(before),before)
                if name=='media_loss':
                    check('profile_active_before_loss',XRCore.get_singleton().is_xr_enabled() and XRCore.get_singleton().is_xr_display_enabled())
                    XRCore.get_singleton().request_disable_profile()
                    bound=time.monotonic()+30
                    while XRCore.get_singleton().is_xr_enabled() and time.monotonic()<bound:await updates(1)
                    check('requested_native_profile_inactive',not XRCore.get_singleton().is_xr_enabled())
                    after=await boundary(label+'_after')
                    check('profile_loss_no_world_mutation',unchanged(before,after),{'before':before,'after':after})
                    check('profile_loss_no_audited_command',(OUT/('journal_'+label+'_before.ndjson')).read_bytes()==(OUT/('journal_'+label+'_after.ndjson')).read_bytes())
                write(f'action_{action_index}_result.json',{'passed':True,'action':name,'label':label,'utc':time.time()});action_index+=1"""
assert old in text;text=text.replace(old,new)
old="        write('observer_stop.json',{'explicit_stop':True,'utc':time.time()})"
new="""        if 'connected' in seen_actions and 'post_loss' in seen_actions:
            start=json.loads((OUT/'boundary_connected_before.json').read_text());end=json.loads((OUT/'boundary_post_loss_before.json').read_text())
            check('session_no_world_mutation',unchanged(start,end),{'before':start,'after':end})
            check('session_no_audited_command',(OUT/'journal_connected_before.ndjson').read_bytes()==(OUT/'journal_post_loss_before.ndjson').read_bytes())
        write('observer_stop.json',{'explicit_stop':True,'utc':time.time(),'actions':sorted(seen_actions),'loss_executed':'profile_loss' in seen_actions})"""
assert old in text;text=text.replace(old,new);(H/'native_observer.py').write_text(text,encoding='utf-8')
recipe=json.loads((B/'recipe.json').read_text());recipe.update(schema='task32_remaining_nonreconnect_v1',proposed_output='docs/qa/evidence/TASK-0032/qa_cycle_18_remaining_nonreconnect_v1',scope_rows=['remaining stopped native-profile loss only'],loss_seams={'native_profile_loss':'One public XRCore.request_disable_profile() after actual decoded stopped EMPTY view; actual inactive/native state/journal and browser loss required, no recovery/re-entry'},helper_tests='Only new action-sequence and stopped-state nonmutation predicates; existing cleanup and console sanitizer fixtures reused by unchanged code/explicit suffix-only delta',phases={'A':'One fresh EMPTY generation -> public native profile disable -> actual browser media/input loss -> owned cleanup. No trial, selection, Prepare, START, local EXIT, reconnect or recovery.'},diagnostic_bounds={'connects':1,'xr_entry_attempts':1,'profile_disable_requests':1,'console_calls':12,'records_per_prefix_call':64,'safe_line_bytes':512},deferred={'reentry':'SKIPPED_OWNER_DEFERRED; known failure preserved, not fixed','three_generations':'SKIPPED_OWNER_DEFERRED; no current PASS claim'},overall_pass=False)
recipe['bounds']['snapshots']=4;recipe['runtime_files'].append('loss_guard.py')
profile=json.loads((N.parent/'qa_cycle_18_combined_reentry_v3/dependency_after.json').read_text())['profile']
assert profile['raw_sha256']=='1dc5658208cfe5d425c2c56daad81e35117d5527b4e732a6bcea8b4f819e7f51'
recipe['profile_facts']=profile
for name,value in (('recipe.json',recipe),('current_profile.json',profile)):(H/name).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
print(H)
