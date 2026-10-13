import hashlib,json,sys
from pathlib import Path
N=Path(__file__).resolve().parent;E=N.parent;R=E.parents[3]
sys.dont_write_bytecode=True;sys.path.insert(0,str(R))
from tools.qa import qa_harness as q
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(N/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
source=read(N/'source_after.json');assert source==read(N/'source_before.json') and len(source)==54
assert all(sha(R/p)==h for p,h in source.items())
preserved=0
for folder,meta in read(E/'qa_cycle_17/history_before.json').items():
    base=E/folder;seals=[p for p in (base/'sealed_hashes.json',base/'operator_wait_sealed_hashes.json') if p.exists() and sha(p)==meta['seal_sha256']];assert len(seals)==1
    for p,h in read(seals[0]).items():assert sha(base/p)==h;preserved+=1
for base,name,wanted in [(E/'qa_cycle_17','warning_phase_sealed_hashes.json','48ce615eb1866793e961691b8be7ad46fc3e0abcbc60d96b2de15164d3c442f6'),(E/'qa_cycle_17_meta_audio','sealed_hashes.json','02cf38db9b53f9440c5151198dc013d2f59d6e350ce57b9466388dd5c0d8132f')]:
    assert sha(base/name)==wanted
    for p,h in read(base/name).items():assert sha(base/p)==h;preserved+=1
checks=read(N/'native_checks.json');assert all(c['passed'] for c in checks)
exitinfo=read(N/'exit.json');assert exitinfo['natural'] and exitinfo['code']==0
assert not read(N/'quit.json')['started'] and not (N/'start_requested.json').exists()
identity=read(N/'ownership.json')['identity'];owned=[p for p in read(N/'processes_after.json') if p['ProcessId']==identity['ProcessId'] and p.get('CreationUtc')==identity['CreationUtc']]
assert not owned and not read(N/'listeners_after.json')
package=read(N/'native_package_admission.json');assert package['passed'] and all(r['passed'] for r in package['checks'])
preservation={'source54_exact':True,'prior_files_exact':preserved,'owned_processes':owned,'listeners':[],'exit':exitinfo,'before_profile':read(N/'profile_before.json'),'after_profile':read(N/'profile_after.json'),'profile_exclusions':[],'other_profile_drift':'UNKNOWN'};save('preservation.json',preservation)
outcome={'result':'FAIL','scope':'Native Meta capture qualification; no trial','classification':'TEST_ERROR','underlying_capture_cause':'UNKNOWN','first_failure':read(N/'capture_qualification_failure.json'),'package_checks_pass':len(package['checks']),'native_checks_pass':len(checks),'operator_wait':read(N/'operator_wait.json'),'trial':'NOT_EXECUTED','native_text_pixels':'NOT_EXECUTED','operator_heard':'NOT_EXECUTED','cleanup':'Public callback/view/Meta release and same-stage barrier passed; owned namespace absent, root unchanged, shutdown zero subscriptions before manager disable, stage closed without save, natural0exit and no owned resources','overall_task_complete':False};save('verdict.json',outcome)
cp=read(E/'qa_cycle_17/phase_checkpoint_warning.json');deps={'helper_freeze':sha(E/'qa_cycle_17/native_meta_audio_helper_v3/freeze.json'),'source_checkpoint':'a51163da293fae7847bfefaacd70412c87d21327eaab9e970eecdc031e407c80','runtime_before':read(N/'runtime_before.json'),'runtime_after':read(N/'runtime_after.json'),'profile_before':read(N/'profile_before.json'),'profile_after':read(N/'profile_after.json'),'recipe':read(E/'qa_cycle_17/native_meta_audio_helper_v3/recipe.json')}
evidence={p.name:sha(p) for p in N.iterdir() if p.is_file() and p.suffix in ('.json','.log','.jpg')}
for name,status,description in [('T32-native_Meta_package_camera_view_admission','PASS_CURRENT','Exact package/public camera/session/hidden WarningView ownership only; no pixels'),('T32-native_Meta_view_teardown','PASS_CURRENT','Current no-trial callback/view/root/Meta release and natural exit only'),('T32-native_Meta_pixel_qualification','FAIL','Wrong actual target pixels and24.519s capture; no trial'),('T32-native_Meta_text_audio_trial','NOT_EXECUTED','No readiness requested or START')]:
    cp['checks'].append({'check_id':name,'status':status,'origin':{'task':'TASK-0032','cycle':17,'commit':cp['checks'][0]['origin']['commit']},'candidate':source,'reference':None,'domains':['native_meta','warning_view','audio'],'dependencies':deps,'valid':status=='PASS_CURRENT','invalidation_reason':None if status=='PASS_CURRENT' else description,'dependency_facts':deps,'evidence':evidence,'scope':description})
cp.update(state='META_CAPTURE_QUALIFICATION_TEST_ERROR_TASK_INCOMPLETE',verdict='FAIL',overall_qa_complete=False,meta_attempt=outcome);assert not q.validate_checkpoint(cp);q.save_checkpoint(N/'phase_checkpoint.json',cp)
(N/'report.md').write_text('''# Native Meta text/audio capture qualification: FAIL / TEST_ERROR

Public package, native session/head, exact camera/context, original WarningView ownership and all teardown checks pass in this attempt. No trial ran. The pretrial Sky screenshot returned Meta window329670 metadata but actual foreground Codex pixels, taking24.519s (larger than the entire12s acquisition budget). Target was selected before child creation; replacement/cached-window or capture-backend cause remains UNKNOWN. No warning absence or audible-output conclusion is supported.

The frozen helper reached its180s no-readiness bound, then unsubscribed the QA callback, closed view, stopped Meta, awaited same-stage rendered barrier, proved namespace removal/root unchanged, observed public shutdown/zero subscriptions while live, disabled Meta and closed stage unsaved. Natural exit0, no owned process/listeners. Audio/text/trial/operator observations remain NOT_EXECUTED. Full Task7 remains incomplete; the independent sealed browser warning PASS is preserved.

Next QA-only proposal: inspect fresh supported current Meta window inventory after cleanup; rebind only at current native readiness and qualify actual pixels/cadence before any trial. Do not infer the native runtime failed from this acquisition error. Any further recipe/run requires Root review; production code unchanged.
''',encoding='utf-8')
save('sealed_hashes.json',{p.relative_to(N).as_posix():sha(p) for p in N.rglob('*') if p.is_file() and p.name!='sealed_hashes.json' and '__pycache__' not in p.parts})
print(json.dumps({'count':len(read(N/'sealed_hashes.json')),**{n:sha(N/n) for n in ('report.md','verdict.json','phase_checkpoint.json','sealed_hashes.json')}}))
