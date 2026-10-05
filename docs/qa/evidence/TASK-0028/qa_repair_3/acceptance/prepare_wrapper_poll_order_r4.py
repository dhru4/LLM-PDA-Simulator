"""Preparation-only: persist actual poll before independent cleanup readers."""
from pathlib import Path
import ast,json,difflib,hashlib
HERE=Path(__file__).resolve().parent
old=(HERE/'run_desktop_smoke_qa1_r3.py').read_text()
needle="        rows=inventory();write(out/'processes_after.json',rows)\n        shared_after=shared_profiles();write(out/'shared_profiles_after.json',shared_after)\n        wrapper['shared_profile_rows_match']=all(row['matches'] for row in shared_after)"
replacement="""        # Save actual Popen poll result before any fallible cleanup reader.
        write(out/'wrapper.json',wrapper)
        try:
            shared_after=shared_profiles();write(out/'shared_profiles_after.json',shared_after)
            wrapper['shared_profile_rows_match']=all(row['scope_valid'] for row in shared_after)
        except Exception as exc:
            wrapper['shared_profile_rows_match']=False
            wrapper['shared_profile_collection_error']={'type':type(exc).__name__,'message':str(exc)}
        write(out/'wrapper.json',wrapper)
        rows=inventory();write(out/'processes_after.json',rows)"""
assert old.count(needle)==1
new=old.replace(needle,replacement,1);ast.parse(new)
(HERE/'run_desktop_smoke_qa1_r4.py').write_text(new,encoding='utf-8')
(HERE/'run_desktop_smoke_qa1_r4.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='preserved/run_desktop_smoke_qa1_r3.py',tofile='run_desktop_smoke_qa1_r4.py')),encoding='utf-8')
(HERE/'qa1_helpers_ready.json').write_text(json.dumps({'status':'PREPARED_NO_EXECUTION','wrapper':'run_desktop_smoke_qa1_r4.py','wrapper_sha256':hashlib.sha256(new.encode()).hexdigest(),'probe':'desktop_smoke_probe_qa1_r3.py','probe_sha256':hashlib.sha256((HERE/'desktop_smoke_probe_qa1_r3.py').read_bytes()).hexdigest(),'syntax_ast':True,'actual_process_poll_persisted_first':True,'metadata_raw_matches_retained':True,'original_stage_close_timeout':'UNWAIVED','original_errors_and_partial_outputs':'PRESERVED','complete_enabled_graph':'public actual get_extensions name/id enumeration, capped4096; extras with config/gen hashes, canonical path and observed archive, limited prior payload marked','execution_blocker':'Root fresh136 gate NOT_READY: production profile child-reparse admission; no profile modification/mock/delete/bypass','project_cycle':'same3/3'},indent=2),encoding='utf-8')
