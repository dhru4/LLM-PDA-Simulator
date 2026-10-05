"""File-only successor for Root-approved QA complete-inventory budget fix."""
from pathlib import Path
import ast,difflib,hashlib,json,shutil
BASE=Path('D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0028/owner_override_2_20261003/qa')
OLD=BASE/'carry_reconnect_1';NEW=BASE/'carry_reconnect_2'
NEW.mkdir(exist_ok=False)
for p in OLD.iterdir():
    if p.is_file() and (p.suffix=='.py' or p.name=='public_binding_receipt.json'):
        shutil.copyfile(p,NEW/p.name)
p=NEW/'public_exclusive_binding_r2.py';old=p.read_text()
text=old.replace('import traceback','import traceback\nimport time').replace('CAP = 250000','CAP = 1000000')
text=text.replace('        objects = gc.get_objects()', '        collection_begin = time.monotonic()\n        objects = gc.get_objects()')
text=text.replace('            if len(objects) > CAP:',"            self.emit('inventory_resource_budget', {'phase':phase,'actual_count':len(objects),'cap':CAP,'collection_seconds':time.monotonic()-collection_begin,'complete_snapshot':True,'truncated':False})\n            if len(objects) > CAP:")
text=text.replace("            obj = None\n            objects.clear()", "            self.emit('inventory_scan_timing', {'phase':phase,'actual_count':len(objects),'cap':CAP,'elapsed_seconds':time.monotonic()-collection_begin,'truncated':False})\n            obj = None\n            objects.clear()")
p.write_text(text)
(NEW/'public_exclusive_binding_r2.py.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),text.splitlines(True),fromfile='used_r1_250000',tofile='successor_r2_1000000')))
p=NEW/'meta_visible_probe.py';old=p.read_text()
# No admitted/created service is NOT_CREATED, not a fictitious post-shutdown status.
text=old.replace('        if binding is not None:\n            try:',"        if binding is not None and binding.service is None:\n            cleanup_record('public_QA_service_not_created',{'factory_attempted':binding.factory_attempted,'reason':'Admission failed before factory'},not binding.factory_attempted)\n            binding=None\n        if binding is not None:\n            try:")
p.write_text(text)
(NEW/'meta_visible_probe.py.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),text.splitlines(True),fromfile='used_r1',tofile='successor_r2')))
rows=[]
for p in NEW.glob('*.py'):
    ast.parse(p.read_text(),filename=str(p))
    rows.append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(NEW/'preparation_checkpoint.json').write_text(json.dumps({'status':'PREPARED_NO_NATIVE_EXECUTION','syntax_only':True,'files':rows,'r1':'Preserved untouched including raw failure/used files','scope':'Only complete-inventory collection cap/timing + honest pre-factory cleanup branch'},indent=2))
(NEW/'qa_error_preservation.json').write_text(json.dumps({'classification':'TEST_ERROR','prior_run':'20261004T031316260789Z-d106b625d8fb4407a873b6d0621afd60','original_cap':250000,'original_actual_count':'NOT_CAPTURED: old guard raised before count emission','new_cap':1000000,'ownership_predicates':'UNCHANGED_COMPLETE_UNTRUNCATED','candidate_repair_cost':0,'patch_preparation_error':'Earlier apply_patch context mismatch made no changes; corrected exact context before this successor'},indent=2))
print(json.dumps({'status':'PREPARED_NO_EXECUTION','files':rows}))
