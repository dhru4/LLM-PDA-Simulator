import difflib,hashlib,json
from pathlib import Path
OUT=Path(__file__).resolve().parent;OLD=OUT.parent/'native_warning_helper';ROOT=OUT.parents[6]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(name,value):
    with (OUT/name).open('x',encoding='utf-8') as stream:json.dump(value,stream,indent=2)
checkpoint=OUT.parent/'native_warning/final02/checkpoint-after.json'
source=json.loads(checkpoint.read_text())['files']
assert len(source)==54 and all(sha(ROOT/path)==pin['sha256'] for path,pin in source.items())
old_freeze=json.loads((OLD/'freeze.json').read_text())
assert all(sha(OLD/path)==pin['sha256'] for path,pin in old_freeze['files'].items())
recipe=json.loads((OLD/'recipe.json').read_text())
recipe.update(helper_path=str(OUT/'native_observer.py'),support_module=str(OUT/'observation.py'))
recipe['tests'].update(python_cases=16,old_cases=15,new_cases=1)
recipe['output'].append('observer_first_failure.json')
recipe['final_failure_receipt']='After the joined finish, and after any cleanup finish, write the first finite operation/exception_name/utc once using the existing owner-thread write. No recursive flush. Final writer/archive errors are retained even when the writer payload predates the failure. Receipt write failure sets native outcome code1. No receipt is emitted when no Observation failure exists.'
save('recipe.json',recipe)
diff=[]
for name in ('observation.py','native_observer.py','test_observation.py'):
    compile((OUT/name).read_text(),str(OUT/name),'exec')
    diff.extend(difflib.unified_diff((OLD/name).read_text().splitlines(keepends=True),(OUT/name).read_text().splitlines(keepends=True),fromfile='r1/'+name,tofile='r2/'+name))
(OUT/'helper.diff').write_text(''.join(diff),encoding='utf-8',newline='\n')
save('provenance.json',dict(source_checkpoint_sha256=sha(checkpoint),source54_unchanged=True,prior_freeze_sha256=sha(OLD/'freeze.json'),prior_helper_files_unchanged=True,native_executed=False,tests=16,exit=0))
save('freeze.json',{'files':{p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(OUT.iterdir()) if p.is_file()},'native_executed':False})
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
text=manifest.read_text(encoding='utf-8');marker='## 10. QA record';assert text.count(marker)==1
addition=f'''### Cycle15 helper-only r2 review correction (2026-10-09)

- Preserved original frozen warning helper. Versioned `implementation/repair_15/native_warning_helper_r2` adds one finite first-failure receipt after worker finish, including final-writer/archive failures; repeat cleanup does not duplicate the receipt.
- All16 focused installedKitPython helper tests PASS, including prior15 and the final-writer failure regression. Production54 remains checkpoint `db88bfcd967d2302438a14ccfe97e87563c7824ca39063a15fd05fff09d27c60`; no production edits/retests or native/browser execution.
- Helper r2 freeze SHA256 `{sha(OUT/'freeze.json')}`; recipe SHA256 `{sha(OUT/'recipe.json')}`. Root review required before acquisition; existing bounds/thresholds/assertions remain unchanged.

'''
manifest.write_text(text.replace(marker,addition+marker),encoding='utf-8',newline='\n')
print(json.dumps(dict(freeze=sha(OUT/'freeze.json'),recipe=sha(OUT/'recipe.json'),diff=sha(OUT/'helper.diff')),indent=2))
