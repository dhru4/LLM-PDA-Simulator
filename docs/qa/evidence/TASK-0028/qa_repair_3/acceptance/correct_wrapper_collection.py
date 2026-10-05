"""Preserve wrapper error; collect process/profile evidence independently."""
from pathlib import Path
import ast,difflib,json
HERE=Path(__file__).resolve().parent
old=(HERE/'run_desktop_smoke_r2.py').read_text()
new=old.replace('    assert all(row[\'matches\'] for row in rows),rows\n    return rows','    return rows')
new=new.replace("shared_before=shared_profiles();write(out/'shared_profiles_before.json',shared_before)","shared_before=shared_profiles();write(out/'shared_profiles_before.json',shared_before)\n    assert all(row['matches'] for row in shared_before),shared_before")
new=new.replace("write(out/'shared_profiles_after.json',shared_profiles())","shared_after=shared_profiles();write(out/'shared_profiles_after.json',shared_after)\n        wrapper['shared_profile_rows_match']=all(row['matches'] for row in shared_after)")
new=new.replace("not wrapper['remaining_owned'] and wrapper['owner_meta_preserved']", "not wrapper['remaining_owned'] and wrapper['owner_meta_preserved'] and wrapper['shared_profile_rows_match']")
ast.parse(new)
(HERE/'run_desktop_smoke_r3.py').write_text(new)
(HERE/'wrapper_collection_correction.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='preserved/run_desktop_smoke_r2.py',tofile='run_desktop_smoke_r3.py')))
(HERE/'wrapper_collection_correction.json').write_text(json.dumps({'classification':'TEST_ERROR','delta':'Separate profile collection from assertions and preserve final process result before returning FAIL; same raw preservation predicate remains blocking.','runtime_rerun':'NOT_EXECUTED_ROOT_HOLD','project_repair_cost':0},indent=2))
