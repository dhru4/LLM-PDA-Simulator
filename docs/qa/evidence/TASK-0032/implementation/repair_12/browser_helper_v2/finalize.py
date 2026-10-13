"""Freeze helper preparation only; no Kit/browser execution."""
import difflib,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[6]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,value):
    with (HERE/name).open('x',encoding='utf-8',newline='\n') as stream:stream.write(value if isinstance(value,str) else json.dumps(value,sort_keys=True,indent=2)+'\n')
cp=HERE.parent/'browser_observation/checkpoint-after.json'
assert sha(cp)=='83fcda0e14784b4018a3f3578d7338aef182474ac7746adf577e4de587db8861'
for name,record in json.loads(cp.read_text(encoding='utf-8'))['files'].items():assert sha(ROOT/name)==record['sha256']
seal=HERE.parent/'control-execution-seal.json'
assert sha(seal)=='7ab3226c058d36497895a80422af7f0f25ee3f3ea8534fb8312c086f0c3cd9f1'
for name,digest in json.loads(seal.read_text(encoding='utf-8')).items():assert sha(ROOT/name)==digest
original=HERE.parents[2]/'qa_cycle_11/browser_run/native_observer.py'
old=original.read_text(encoding='utf-8');new=(HERE/'native_observer.py').read_text(encoding='utf-8')
(HERE/'observer.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='QA11/native_observer.py',tofile='version2/native_observer.py')),encoding='utf-8')
(HERE/'provenance.json').write_text(json.dumps(dict(original=str(original.relative_to(ROOT)),original_sha256=sha(original),versioned_sha256=sha(HERE/'native_observer.py'),native_executed=False),indent=2),encoding='utf-8')
recipe=dict(disposition='ROOT_REVIEW_REQUIRED_NOT_EXECUTED',source_checkpoint_sha256=sha(cp),helper_path=str(HERE/'native_observer.py'),support_module=str(HERE/'observation.py'),
 execution='Existing QA12 supervisor/credential/admission recipe only; replace its native helper path with this frozen version. Do not execute prepare.py or finalize.py as a native helper.',
 environment='Existing TASK32_QA_OUT unique QA run directory; no new credential, browser, supervisor or environment policy.',
 unchanged='Original native17/WebRTC/owned listener/same service admission,780s overall observer,120s/3000frame/20s trial limits, lifecycle assertions and shutdown steps; AST test preserves all original check/cleanup_check calls.',
 arm='After native_ready and immediately before the one ordinary manual browser Connect, the supervisor exclusively creates <TASK32_QA_OUT>/control-profile-arm.json containing exactly {"arm":true}. No UI click until control-profile-armed.json has armed=true, quality_pending=true and arm_utc less than25 seconds old. Refuse Connect on absent/false/stale arm receipt; do not retry/rearm automatically.',
 profiler='Owner-thread public sys.setprofile only; existing profiler must be None. Four exact repository code identities, no frames/arguments/return payload retained. Automatically stop within30s at next profile callback/update; always restore in finally before native teardown.',
 timing_bounds=dict(ring=512,counters=65535,nesting=8,maximum_record_milliseconds=60000,minimum_per_target_for_gap_claim=2,quality_max_overhead_fraction=.05,quality_maximum_handler_milliseconds=50),
 quality='UNKNOWN/failing helper check if profiler unavailable, insufficient actual target observations, malformed marker, loss/overflow, worker exception or overhead exceeded. Never treat absence of records as fast cadence. Record clock quantization and capped-ring limitations.',
 samples='Fixed copied primitives;512 tail ring for native_samples.json/current. Complete timed history appended once by background writer to native_samples.ndjson, maximum4096 rows; pending chunk512. Overflow is explicit failure, not silent lost acceptance evidence. QA reads complete NDJSON for full-run assertions.',
 writer='Exactly one owned asyncio.to_thread flush task; no overlap or unbounded queue. Serialization, hashing and disk I/O off owner thread. Final flush and join before teardown, including error paths. Per-file64MiB and flush8MiB ceilings.',
 archive='At most16 completed artifact paths, dedup before hash. Original/copied hashes verified at creation and once per archived artifact at final background finish. Any mismatch fails helper quality. Scientific logger behavior unchanged.',
 output=['native_samples.ndjson','native_samples.json','native_current.json','observer_quality.json','control_profile.json','control-profile-armed.json','scientific_logs.json'],
 ui_context='QA records foreground/background/native window focus via already available public UI observations; no browser JS injection, focus/render policy or runtime change.',
 tests=dict(python_cases=8,exit=0,log='tests-final.log'),native_executed=False)
save('recipe.json',recipe)
files={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in HERE.iterdir() if p.is_file() and p.name not in ('freeze.json','report.md','manifest-append.json')}
files[str(cp.relative_to(ROOT)).replace('\\','/')]=sha(cp);files[str(original.relative_to(ROOT)).replace('\\','/')]=sha(original)
save('freeze.json',dict(disposition='ROOT_REVIEW_REQUIRED_NOT_EXECUTED',files=files))
save('report.md','''# Cycle12 browser helper v2

READY_FOR_ROOT_REVIEW_NOT_EXECUTED. Eight focused Python tests passed (exit0). No native/browser execution and no production changes after checkpoint83fcda0e14784b4018a3f3578d7338aef182474ac7746adf577e4de587db8861.

The exact QA11 native observer is versioned separately. Admission,780s run, lifecycle bounds/assertions and existing shutdown calls remain. An AST comparison confirms every original check/cleanup_check call remains. The helper copies bounded primitive snapshots, retains a512-row recent tail and writes complete samples once to bounded4096-row NDJSON in one owned background worker. Final worker completion is awaited before native teardown. Archived completed artifacts are deduplicated before hashing; original/copy integrity is rechecked once at final background finish. Write loss/overflow/mismatch fails evidence quality.

An explicit supervisor marker arms only the public owner-thread profiler immediately before ordinary Connect. False/stale arm receipts prohibit clicking Connect. The30s window retains512 timing rows and saturating65535 counts/histograms, with no frames/args/results retained. Usable gap claims require at least2 actual observations of each target. More than5% measured instrument cost or50ms owner-handler cost yields UNKNOWN/failure, never invented cadence. Sampling/timing mechanisms do not change production scheduling. Final restore and flush/join precede cleanup.

Tests cover real public profiler/ring/restoration, existing-profiler refusal, deadline/overhead limits, immutable primitive snapshots, original assertion retention, single worker and bounded overflow/final join, complete900-row NDJSON with512 tail, archive dedup and final integrity failure, false arm receipt and worker failure. Initial7-case and final8-case logs are preserved. Source51 and the91-file diagnostic seal remain exact. Root must review recipe/freeze before QA uses this helper; no new execution or acceptance is implied.
''')
manifest=next((ROOT/'docs/tasks/active').glob('TASK-0032*'));raw=manifest.read_bytes();marker=b'## 10. QA record';assert raw.count(marker)==1
addition=('\n### Cycle12 browser observer helper v2 preparation\n\nREADY_FOR_ROOT_REVIEW_NOT_EXECUTED. Separate implementation/repair_12/browser_helper_v2 preserves QA11 admission/780s/lifecycle/shutdown assertions; bounded primitive512 tail plus complete4096-row NDJSON, one owned async background flush/finaljoin, archive dedup/final integrity. Marker-scoped public profiler<=30s,512 ring/count65535, actual>=2 observations/target, quality ceiling5% cost/50ms handler; failure/absent/stale arm forbids Connect, no automatic rearm. Eight offline helper tests PASS exit0. Source51 remains83fcda0e...; prior91 diagnostic seal preserved. RecipeSHA '+sha(HERE/'recipe.json')+'; freezeSHA '+sha(HERE/'freeze.json')+'. Root review required before runtime, no launch performed.\n\n').encode()
assert b'### Cycle12 browser observer helper v2 preparation' not in raw
manifest.write_bytes(raw.replace(marker,addition+marker,1))
save('manifest-append.json',dict(before_sha256=hashlib.sha256(raw).hexdigest(),after_sha256=sha(manifest),only_section9_append=True))
print(json.dumps(dict(recipe_sha256=sha(HERE/'recipe.json'),freeze_sha256=sha(HERE/'freeze.json'),helper_sha256=sha(HERE/'native_observer.py'),support_sha256=sha(HERE/'observation.py'),files=len(files)),indent=2))
