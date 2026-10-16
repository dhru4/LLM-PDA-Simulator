import difflib,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[7];OUT=Path(__file__).resolve().parent
HELPER=OUT.parent/'native_warning_helper';OLD=ROOT/'docs/qa/evidence/TASK-0032/implementation/repair_13/browser_helper_v3'
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def save(path,value):
    with path.open('x',encoding='utf-8') as stream:json.dump(value,stream,indent=2)
before=json.loads((OUT/'checkpoint-before.json').read_text())['files']
after=json.loads((OUT/'final02/checkpoint-after.json').read_text())['files']
scope=json.loads((ROOT/'docs/qa/evidence/TASK-0032/orchestrator/approved_scope_cycle15_warning.json').read_text())
changed=[p for p in after if before[p]!=after[p]]
assert set(changed)==set(scope['warning_repair_paths'])
assert (OUT/'final02/checkpoint-validation.json').read_bytes()==(OUT/'final02/checkpoint-after.json').read_bytes()
assert all(sha(ROOT/p)==v['sha256'] for p,v in after.items())
save(OUT/'comparison.json',dict(changed=changed,unchanged_count=54-len(changed),source_count=54,validation_source_unchanged=True,checkpoint_sha256=sha(OUT/'final02/checkpoint-after.json')))
diff=[]
for p in changed:
    saved=OUT/(p.replace('/','__')+'.before')
    old=saved.read_text(encoding='utf-8') if saved.exists() else ''
    diff.extend(difflib.unified_diff(old.splitlines(keepends=True),(ROOT/p).read_text(encoding='utf-8').splitlines(keepends=True),fromfile='before/'+p,tofile='after/'+p))
(OUT/'source.diff').write_text(''.join(diff),encoding='utf-8',newline='\n')
recipe=json.loads((OLD/'recipe.json').read_text())
recipe.update(helper_path=str(HELPER/'native_observer.py'),support_module=str(HELPER/'observation.py'),source_checkpoint_sha256=sha(OUT/'final02/checkpoint-after.json'),
              warning_observation='Copied public get_warning_view_status owned/visible/failed and public service.visual_presentation visible only. No warning text or source object retained in new samples. No tactile checks. No native/browser execution during preparation.',
              failure_metadata='Observation first failed latch adds exact operation/exception_name/utc fields. Fixed operations and exception allowlist, OTHER fallback; no messages, paths, payloads or stacks. A fresh copy is persisted with observer quality. Existing failed semantics and quality thresholds unchanged.',
              tests=dict(exit=0,interpreter='D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/kit/python/python.exe',log='tests-01.log',python_cases=15,old_cases=14,new_cases=1,skips=0))
save(HELPER/'recipe.json',recipe)
diff=[]
for name in ('observation.py','native_observer.py','test_observation.py'):
    diff.extend(difflib.unified_diff((OLD/name).read_text().splitlines(keepends=True),(HELPER/name).read_text().splitlines(keepends=True),fromfile='original/'+name,tofile='warning/'+name))
(HELPER/'helper.diff').write_text(''.join(diff),encoding='utf-8',newline='\n')
for name in ('observation.py','native_observer.py','test_observation.py'):compile((HELPER/name).read_text(),str(HELPER/name),'exec')
save(HELPER/'freeze.json',{'files':{p.name:{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(HELPER.iterdir()) if p.is_file()},'native_executed':False})
report='''# Cycle15 native visual warning implementation

READY_FOR_PRE_QA; implementation validation only. Exact seven approved paths changed; other47 of additive54 remain byte-exact. Original historical51 pins and evidence remain preserved as historical receipts. Source checkpoint final02/checkpoint-after.json SHA256 `{checkpoint}`; validation-start and after bytes match.

The new read-only HMI/StudyService seam copies executed window visibility and exact label text. Native XRSceneView uses an input-free bright-yellow label at the approved camera basis and units, UUID owner frame/namespace, public USD/Fabric checks, and session edit context. Existing post-update owns all updates. Transient healthy XR inactivity hides/reuses; source/identity loss releases, and fatal media/view errors stop the existing XR gateway/media owner while preserving trial semantics. All release operations are attempted; deferred namespace removal is checked after the existing media render barrier; failure retains quarantine. Media settings, GUI empty configuration, transport, client and scientific execution remain unchanged.

Final checks: 8 visual tests,24 composition tests,53 JavaScript tests,517 Python tests; all pass. Project validation, USD validation and build all exit0. See final02/results.json and raw logs. Initial fixture import errors and pre-final successful run are retained; final02 reruns the fatal media-loss correction. No native/browser runtime, credentials, Git or QA verdict issued. Display visibility and package resolution require independent QA; audio is outside this source repair, and no new tactile work is added.

Separate helper: native_warning_helper contains a versioned copy of prior helper with bounded public view/source visibility and finite first-failure metadata; old14 plus one new test pass under installedKitPython. No profiler/window/ring/quality/timeout or original lifecycle assertion changes. Root review/approval required before runtime.
'''.format(checkpoint=sha(OUT/'final02/checkpoint-after.json'))
(OUT/'report.md').write_text(report,encoding='utf-8',newline='\n')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
text=manifest.read_text(encoding='utf-8');marker='## 10. QA record';assert text.count(marker)==1
addition='''### Cycle15 native visual warning implementation handoff (2026-10-09)

- Exact approved seven-file repair completed; source54 checkpoint `implementation/repair_15/native_warning/final02/checkpoint-after.json` SHA256 `{checkpoint}`. Other47 source hashes and validation-start/end fingerprints match; scope comparison and exact diff preserved.
- Fresh final validation: visual8/composition24/JS53/fullPython517 PASS; required project/USD/build commands exit0. Initial fixture failures and first successful run retained; final run includes fatal media-loss teardown review correction.
- Executed visual snapshot mirrored by owned native text view; transient disconnect hides/reuses, fatal/identity/source loss releases; existing render barrier verifies deferred removal. No media.py, JS/wire/science/audio/tactile production changes or native/browser execution.
- Separate versioned warning helper preserves prior helper bytes and assertions; 15 offline tests pass. Freeze `implementation/repair_15/native_warning_helper/freeze.json` SHA256 `{helper}`. Root review/gate/independent QA still required; implementation READY_FOR_PRE_QA, no acceptance claim.

'''.format(checkpoint=sha(OUT/'final02/checkpoint-after.json'),helper=sha(HELPER/'freeze.json'))
manifest.write_text(text.replace(marker,addition+marker),encoding='utf-8',newline='\n')
save(OUT/'handoff.json',dict(checkpoint=sha(OUT/'final02/checkpoint-after.json'),helper_freeze=sha(HELPER/'freeze.json'),helper_recipe=sha(HELPER/'recipe.json'),report=sha(OUT/'report.md'),source_diff=sha(OUT/'source.diff'),status='READY_FOR_PRE_QA'))
print((OUT/'handoff.json').read_text())
