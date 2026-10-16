"""Read-only after-attempt diagnostic; preserve collection gaps explicitly."""
from pathlib import Path
import json,hashlib,difflib
HERE=Path(__file__).resolve().parent
run=next((HERE/'desktop_smoke').iterdir());ROOT=Path('D:/ov/LLM-PDA-Simulator')
a=json.loads((ROOT/'docs/qa/evidence/TASK-0028/implementation/kit1103_migration/phase_a3/before.json').read_text())
rows=[]
for row in a['profiles']:
    p=Path(row['path']);actual=hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None
    rows.append(dict(row,actual_sha256=actual,matches=p.exists()==row['exists'] and actual==row['sha256']))
    if actual!=row['sha256']:
        before=Path(a['backup'])/'shared_profiles'/p.relative_to('C:/Users/Dhru/AppData/Local/ov/data/Kit')
        old=before.read_bytes();new=p.read_bytes()
        assert hashlib.sha256(old).hexdigest()==row['sha256']
        (run/'shared_generated_before.toml').write_bytes(old);(run/'shared_generated_after.toml').write_bytes(new)
        (run/'shared_generated.diff').write_text(''.join(difflib.unified_diff(old.decode().splitlines(True),new.decode().splitlines(True),fromfile=str(before),tofile=str(p))))
(run/'shared_profiles_after_independent.json').write_text(json.dumps(rows,indent=2))
native=json.loads((run/'native_evidence.json').read_text());absence=json.loads((run/'delayed_cleanup.json').read_text(encoding='utf-8-sig'))
(run/'qa_attempt_summary.json').write_text(json.dumps({'classification':'TEST_ERROR','first_error':native['failure'],'native_errors_except_QA':'None observed','native_process_poll_exit_code':'NOT_CAPTURED: wrapper shared-profile assertion interrupted final evidence persistence','natural_process_absence':not absence['remaining_owned'],'owned_birth_identities_checked':absence['examined_count'],'qa_callbacks':native['qa_release'],'stage_close_result':native['cleanup'],'shared_profile_changes':[r for r in rows if not r['matches']],'candidate_acceptance':'NOT_ISSUED; corrected probe rerun subject to scope/readiness','cost_project_cycles':0},indent=2))
print(json.dumps({'changed_rows':[r['path'] for r in rows if not r['matches']],'absence':len(absence['remaining_owned']),'diff':str(run/'shared_generated.diff')}))
