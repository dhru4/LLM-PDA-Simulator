import hashlib,json,sys,shutil
from pathlib import Path
N=Path(__file__).resolve().parent;E=N.parent;R=E.parents[3];H=E/'qa_cycle_17/native_meta_audio_helper_v5'
sys.dont_write_bytecode=True;sys.path.insert(0,str(R));sys.path.insert(0,str(E/'qa_cycle_17'))
from tools.qa import qa_harness as q
import source_expectations_v17 as o
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(N/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
source=read(N/'source_after.json');assert source==read(N/'source_before.json') and len(source)==54
assert all(sha(R/p)==h for p,h in source.items())
preserved=0
for folder,meta in read(E/'qa_cycle_17/history_before.json').items():
 base=E/folder;seals=[p for p in (base/'sealed_hashes.json',base/'operator_wait_sealed_hashes.json') if p.exists() and sha(p)==meta['seal_sha256']];assert len(seals)==1
 for p,h in read(seals[0]).items():assert sha(base/p)==h;preserved+=1
prior=[('qa_cycle_17','warning_phase_sealed_hashes.json','48ce615eb1866793e961691b8be7ad46fc3e0abcbc60d96b2de15164d3c442f6'),('qa_cycle_17_meta_audio','sealed_hashes.json','02cf38db9b53f9440c5151198dc013d2f59d6e350ce57b9466388dd5c0d8132f'),('qa_cycle_17_meta_text_audio_v3','sealed_hashes.json','b58aaf149e902a28158f59b187c86afcdc44e58d0c49e629457599b10ecc2cca'),('qa_cycle_17_meta_capture_preflight_v4','sealed_hashes.json','af7145511b9c5e73d0e91ff45639221dba6afb92cf086cc510c0e9b165e41c1d')]
for folder,name,wanted in prior:
 base=E/folder;assert sha(base/name)==wanted
 for p,h in read(base/name).items():assert sha(base/p)==h;preserved+=1
assert preserved==2643
assert sha(H/'freeze.json')=='42eaa8f5f63355879ae119423ab688d3d59f7224fdc82ae2f7a71065dfda6fb3'
assert all(sha(H/p)==h for p,h in read(H/'freeze.json')['files'].items())
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert q.sha256_json(read(o.WARNING_ANCHOR))=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
checks=read(N/'native_checks.json');failures=[x for x in checks if not x['passed']];assert [x['name'] for x in failures]==['natural_complete','warning_finish_close']
exitinfo=read(N/'exit.json');assert exitinfo=={'code':1,'natural':True,'utc':exitinfo['utc']}
identity=read(N/'ownership.json')['identity'];owned=[p for p in read(N/'processes_after.json') if p['ProcessId']==identity['ProcessId'] and p.get('CreationUtc')==identity['CreationUtc']]
assert not owned and not read(N/'listeners_after.json')
owner_before=[p for p in read(N/'processes_before.json') if p['Name'].lower()=='metaxrsimulator.exe'];owner_after=[p for p in read(N/'processes_after.json') if p['Name'].lower()=='metaxrsimulator.exe'];assert owner_before==owner_after
samples=read(N/'native_samples.json');last=samples[-1];ledger=read(N/'capture_ledger.json');assert ledger['stop'] is None and len(ledger['rows'])==21
images=[p for p in N.iterdir() if p.suffix in ('.jpg','.png')];assert len(images)==23 and sum(p.stat().st_size for p in images)<=64*1024*1024 and all(p.stat().st_size<=4*1024*1024 for p in images)
audio=read(N/'audio_production_witness.json');assert audio['backend_auditory_tone'] is True and audio['original_provenance_unchanged']
visible=[s for s in samples if s['source_visual']['visible'] and s['warning_view']['visible']]
archive={}
for key in ('last_saved_csv','last_saved_events'):
 p=Path(last['trial']['logger'][key]);assert read(N/'run_input.json')['run_id'] in str(p)
 raw=p.read_bytes();assert len(raw)<4*1024*1024
 dest=N/('scientific_'+p.name);dest.write_bytes(raw);archive[key]={'source':str(p),'sha256':sha(p),'copy':dest.name,'source_unchanged':sha(p)==sha(dest)}
save('scientific_log_archive.json',archive)
pres=o.preservation();assert not pres['failures']
save('preservation.json',{'source54_exact':True,'prior_files_exact':preserved,'protected':pres,'owned_process_absent':True,'owner_meta_frontend_unchanged':owner_before==owner_after,'listeners':[],'exit':exitinfo,'before_profile':read(N/'profile_before.json'),'after_profile':read(N/'profile_after.json'),'other_profile_drift':'UNKNOWN','profile_exclusions':[]})
visual={'result':'PASS','scope':'Actual installed Meta XR Simulator Left-eye preview only','qualification':read(N/'qualification_attempt_1.json'),'positive_full_text_frames':['frame_10.jpg','frame_11.jpg','frame_12.jpg','frame_13.jpg','frame_14.jpg'],'clear_frames':['frame_16.jpg','frame_17.jpg','frame_18.jpg','frame_19.jpg','frame_20.jpg'],'text':'TAKE OVER NOW','observation':'QA visually inspected native frames: complete bright text unobscured below mirror; UI identifies Left eye. Subsequent frames show cockpit/highway with warning absent. clear.jpg is after native XR teardown, not in-trial clearing evidence.','native_source_visible_samples':len(visible),'native_visible_utc_bounds':[visible[0]['utc'],visible[-1]['utc']],'capture_duration_ms':ledger['end']['monotonic_ms']-ledger['start']['monotonic_ms'],'burst_bytes':ledger['burstBytes'],'images':len(images),'total_image_bytes':sum(p.stat().st_size for p in images),'limits':['Right-eye pixels not shown or inferred','No optical latency measurement','Transient onset/offset texture change preserved in original frames; no extended trial']};save('visual_review.json',visual)
diagnosis={'first_failure':failures[0],'secondary_failure':failures[1],'last_sample':last,'completion_operand_limit':'completed=True and final sample logger.active=False recorded. Exact timeline.is_playing and second logger read at assertion were not separately recorded. Pending timeline stop is inference only; no exact cause established.','release_operand_limit':'close returned True; public Meta stop, XR inactive and same-stage two-frame barrier passed. finish_close returned False, owned=True/visible=False/failed=True. Exact USD/Fabric namespace/_claims operand or caught exception is not exposed in existing receipt; subsequent namespace/root/live_shutdown checks skipped.','no_new_probe':True,'proposal':'Read-only source/timing review of COMPLETE vs timeline-stop observation and public XRSceneView deferred removal. Version QA receipt to record separate completion operands and bounded allowed settle only if proven API contract; determine removal barrier/lifetime contract before any change. Preserve failure, no replay or production repair by QA.'};save('failure_diagnosis.json',diagnosis)
outcome={'result':'FAIL','classification':'UNKNOWN','scope':'Combined native Meta text/audio v5 completion and teardown','run_id':read(N/'run_input.json')['run_id'],'first_failure':'natural_complete','secondary_failure':'warning_finish_close','package_checks_pass':len(read(N/'native_package_admission.json')['checks']),'native_checks_pass':sum(x['passed'] for x in checks),'native_checks_fail':2,'text_pixel_subset':'PASS actual full text and clear in identified Left eye','audio_subset':'PASS '+audio['proof_label'],'audio_source':audio['waveform_source'],'audio_not_measured':audio['not_measured'],'completed_state':last['trial']['state'],'reset':'NOT_EXECUTED after first failure','clean_native_teardown':'FAIL deferred warning release; namespace/root/live zero-subscription checks NOT_EXECUTED','external_cleanup':'Natural exit1, stage closed unsaved, owned process/listeners absent; preexisting frontend preserved','overall_task_complete':False};save('verdict.json',outcome)
cp=read(E/'qa_cycle_17/phase_checkpoint_warning.json');deps={'helper_freeze':sha(H/'freeze.json'),'recipe':read(H/'recipe.json'),'source_checkpoint':'a51163da293fae7847bfefaacd70412c87d21327eaab9e970eecdc031e407c80','runtime_before':read(N/'runtime_before.json'),'runtime_after':read(N/'runtime_after.json'),'profile_before':read(N/'profile_before.json'),'profile_after':read(N/'profile_after.json')}
evidence={p.name:sha(p) for p in N.iterdir() if p.is_file() and p.suffix in ('.json','.log','.jpg','.csv')}
for name,status,scope in [('T32-native_Meta_v5_package_camera_view','PASS_CURRENT','Pinned native/package/camera/WarningView admission'),('T32-native_Meta_v5_text_clear_left','PASS_CURRENT','Positive full warning and expired clear in actual displayed Left eye only'),('T32-native_Meta_v5_audio_initiation','PASS_CURRENT','Approved real Windows playback initiation/cached valid waveform replay at actual TOR; no acoustic/completion claim'),('T32-native_Meta_v5_completion_teardown','FAIL','First completion assertion and secondary deferred warning release failed; RESET/live release proof unexecuted')]:
 cp['checks'].append({'check_id':name,'status':status,'origin':{'task':'TASK-0032','cycle':17,'commit':cp['checks'][0]['origin']['commit']},'candidate':source,'reference':None,'domains':['native_meta','warning_view','audio'],'dependencies':deps,'valid':status=='PASS_CURRENT','invalidation_reason':None if status=='PASS_CURRENT' else scope,'dependency_facts':deps,'evidence':evidence,'scope':scope})
cp.update(state='NATIVE_META_COMPLETION_TEARDOWN_FAILED',verdict='FAIL',overall_qa_complete=False,meta_attempt=outcome);assert not q.validate_checkpoint(cp);q.save_checkpoint(N/'phase_checkpoint.json',cp)
(N/'report.md').write_text('''# Native Meta text/audio v5: FAIL / UNKNOWN

The single native trial produced full unobscured TAKE OVER NOW pixels in the actual Meta XR Simulator Left-eye preview (frames10–14) and later clear cockpit frames16–20. No right-eye claim is made. The approved objective audio witness passed at TOR3.0: original pinned builtin winsound, auditory_tone=True, unchanged valid nonzero 1000Hz/500ms WAV cached replay. Acoustic output, audibility, volume and playback completion were not measured.

First failure: natural_complete immediately after the helper observed COMPLETE at11.133554s. Final sample logger.active=False and both scientific events are recorded; the timeline operand was not logged separately, so its same-frame timing cause remains UNKNOWN. Secondary failure: warning_finish_close returned false after successful close/public Meta stop/XR inactive/same-context rendered barrier, with owned=True, visible=False, failed=True. Exact removal/claim operand is not exposed. Namespace/root/live-shutdown assertions after it were skipped. No reset or second trial occurred.

Package77 and37 native assertions passed; two native assertions failed. Capture qualification133.26ms,21 frames over10.081s,23 total images within all caps. Scientific logs were finalized and copied byte-exact into this evidence. Natural Kit exit1; stage closed without saving, no owned process/listeners remain, preexisting Meta frontend preserved. This external cleanup does not convert warning-view release into PASS.

Source54, both anchors, frozen helper and2643 previous sealed files remain exact. Eight eligible offline checkpoints were reused; no production suite repeated. Current profile e0cc65… became2d3d502b…; the three safe setting records remain absent, other drift UNKNOWN with no exclusions/restoration. Existing both-view IWER warning phase PASS stays immutable. Full Task7 remains incomplete and remaining gates are not promoted.

Next proposal: bounded read-only investigation of public timeline completion and XRSceneView deferred destruction contracts, then Root review of exact separate operand diagnostics/any justified helper correction. No additional runtime or production repair was performed.
''',encoding='utf-8')
save('sealed_hashes.json',{p.relative_to(N).as_posix():sha(p) for p in N.rglob('*') if p.is_file() and p.name!='sealed_hashes.json' and '__pycache__' not in p.parts})
print(json.dumps({'count':len(read(N/'sealed_hashes.json')),**{n:sha(N/n) for n in ('report.md','verdict.json','phase_checkpoint.json','sealed_hashes.json')}}))
