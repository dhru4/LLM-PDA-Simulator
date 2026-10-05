"""File-only Root-authorized receipt-label correction in an unused successor."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import shutil

BASE=Path(__file__).resolve().parent
OLD=BASE/'moving_ego_acceptance_3'
NEW=BASE/'moving_ego_acceptance_4'
NEW.mkdir(exist_ok=False)
cp=json.loads((OLD/'preparation_checkpoint.json').read_text(encoding='utf-8'))
for row in cp['files']:
    path=Path(row['path']);assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256']
    shutil.copyfile(path,NEW/path.name)
shutil.copyfile(OLD/'reader_contract.md',NEW/'reader_contract.md')
wrapper=NEW/'run_meta_visible.py'
text=wrapper.read_text(encoding='utf-8')
for old,new in (('reused_predecessor_tier1_receipt','fresh_tier1_receipt'),
                ('reused_predecessor_tier1_sha256','fresh_tier1_sha256'),
                ('UNCHANGED_CANDIDATE_CONTROLLED_DIAGNOSTIC; not successor acceptance or fresh gate execution','MOVING_EGO_ANCHOR_CANDIDATE_ACCEPTANCE; actual Root161 readiness and independent affected QA')):
    assert text.count(old)==1;text=text.replace(old,new)
wrapper.write_text(text,encoding='utf-8');ast.parse(text)
delta=''.join(difflib.unified_diff((OLD/'run_meta_visible.py').read_text(encoding='utf-8').splitlines(True),text.splitlines(True),fromfile='unused_moving_ego_acceptance_3/run_meta_visible.py',tofile='moving_ego_acceptance_4/run_meta_visible.py'))
(NEW/'run_meta_visible.py.diff').write_text(delta,encoding='utf-8')
shutil.copyfile(OLD/'meta_visible_probe.py.diff',NEW/'meta_visible_probe.py.diff')
cp['files']=[{'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()} for path in sorted(NEW.iterdir()) if path.suffix in ('.py','.json')]
cp['metadata_correction']='Only launch receipt labels updated; all predicates/native controls unchanged; unused wrapper3 preserved'
cp['candidate_gate']='ROOT161_PRE_QA_READY_RECEIVED; INDEPENDENT_AFFECTED_QA_PENDING'
cp['launch']='HOLD_ROOT_FINAL_NATIVE_DISPATCH'
(NEW/'preparation_checkpoint.json').write_text(json.dumps(cp,indent=2),encoding='utf-8')
(BASE/'offline_moving_anchor_1').mkdir(exist_ok=False)
print(json.dumps({'wrapper_sha256':hashlib.sha256(wrapper.read_bytes()).hexdigest(),
    'probe_sha256':hashlib.sha256((NEW/'meta_visible_probe.py').read_bytes()).hexdigest(),'native':'NOT_EXECUTED'}))
