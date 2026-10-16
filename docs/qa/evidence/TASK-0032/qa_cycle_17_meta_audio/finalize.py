import hashlib,json,sys
from pathlib import Path
N=Path(__file__).resolve().parent; E=N.parent; R=E.parents[3]
sys.dont_write_bytecode=True;sys.path.insert(0,str(R))
from tools.qa import qa_harness as q
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(N/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
before=read(N/'source_before.json');after=read(N/'source_after.json')
assert before==after and len(after)==54 and all(sha(R/p)==h for p,h in after.items())
preserved=0
for folder,meta in read(E/'qa_cycle_17/history_before.json').items():
    base=E/folder
    seals=[p for p in (base/'sealed_hashes.json',base/'operator_wait_sealed_hashes.json') if p.exists() and sha(p)==meta['seal_sha256']]
    assert len(seals)==1
    for p,h in read(seals[0]).items():assert sha(base/p)==h;preserved+=1
warning=E/'qa_cycle_17/warning_phase_sealed_hashes.json'
assert sha(warning)=='48ce615eb1866793e961691b8be7ad46fc3e0abcbc60d96b2de15164d3c442f6'
for p,h in read(warning).items():assert sha(warning.parent/p)==h
identity=read(N/'ownership.json')['identity'];processes=read(N/'processes_after.json')
owned=[p for p in processes if p['ProcessId']==identity['ProcessId'] and p.get('CreationUtc')==identity['CreationUtc']]
assert not owned and read(N/'listeners_after.json')==[]
assert read(N/'exit.json')=={'code':1,'natural':True,'utc':read(N/'exit.json')['utc']}
checks=read(N/'native_checks.json');failed=[c for c in checks if not c['passed']]
assert len(failed)==1 and failed[0]['name']=='native_meta_connection'
installed=Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/extscache/omni.kit.xr.core-109.1.0+00c488ae.wx64.r.cp312/omni/kit/xr/core/scripts/xr_class_wrappers/xrinputdevice_class_wrapper.py')
save('static_diagnosis.json',{'classification':'TEST_ERROR','installed_public_source':str(installed),'sha256':sha(installed),'lines':[38,47,51],'contract':'XRPoseValidityFlags(enum.IntFlag); XRPoseDesc explicitly constructs enum from internal.validity_flags. Exact type(flags) is int necessarily rejects public value. Required bitmask 3 remains satisfied by observed196623.','secondary':'After public manager disable, old extension reference get_status raises missing _viewing. No guarantee of post-disable object lifetime was established; dictionary-clearing mechanism not proven in bounded installed-source search.','proposal':'Versioned QA helper accepts public enum/nonbool integer bit semantics, records operand type; retain all actual XR checks. After completed stop, invoke public lifecycle on_shutdown and record zero subscriptions/ownership before manager disable; check public manager/active owner after disable without stale object access. Root review before execution.','not_proven':['operator actual native pixels','audio playback or heard output','subscription-zero assertion after shutdown']})
save('preservation.json',{'source54_exact':True,'prior_sealed_files_exact':preserved,'warning_phase130_exact':True,'owned_processes':owned,'listeners':[],'forced_exit':False,'profile_before':read(N/'profile_before.json'),'profile_after':read(N/'profile_after.json'),'profile_exclusions':[],'historical_other_profile_drift':'UNKNOWN'})
outcome={'result':'FAIL','scope':'Native Meta auditory phase attempt; QA harness readiness/lifetime errors, no product defect established','classification':'TEST_ERROR','first_failed_assertion':'native_meta_connection','failed_observation':failed[0],'started':False,'completed':False,'operator_ready':'NOT_EXECUTED','operator_heard':'NOT_EXECUTED','native_text_pixels':'NOT_EXECUTED','passed_assertions':[c['name'] for c in checks if c['passed']],'secondary_cleanup_observation_error':read(N/'cleanup_meta_failure.json'),'cleanup':'Public stop returned: XR inactive, owned profile/anchor/settings empty, no cleanup_error. Stage closed without save. Post-disable subscription release not proven due stale-object assertion. Natural exit1; owned process/listeners absent. No full clean-native PASS.','source54_exact':True,'warning_phase_preserved':True,'overall_task_complete':False}
save('verdict.json',outcome)
cp=read(E/'qa_cycle_17/phase_checkpoint_warning.json');cp.update(state='META_AUDIO_TEST_ERROR_TASK_INCOMPLETE',verdict='FAIL',overall_qa_complete=False,meta_audio_attempt=outcome)
assert not q.validate_checkpoint(cp);q.save_checkpoint(N/'phase_checkpoint.json',cp)
(N/'report.md').write_text('''# Native Meta auditory attempt: FAIL (TEST_ERROR)

Run meta_audio_bb34c239441c40d8b5e36d8d01ac32c6, owned Kit17396, failed setup native_meta_connection at UTC1791665390.8196573 before any trial or operator prompt. XR enabled/viewport/display were true, session65537, head flags196623, adapter viewing/output_confirmed true and runtime_error null. Installed public XRPoseDesc returns an IntFlag; the QA predicate incorrectly required exact int. This is not evidence of failed native connection or successful visible pixels/audio.

Public stop completed with inactive XR and no owned profile/settings/anchor or cleanup_error. The later QA read of the extension object after public disable raised AttributeError(_viewing); subscription-zero verification remains unproved. Stage closed without save, Kit naturally exited1, owned process/listeners absent; no forced termination. Source54, earlier2445 sealed files and current130-file warning PASS preserved. Profile changed6f086c… to18197f…; three safe records unchanged, other drift UNKNOWN and no exclusions/restoration.

Correct only versioned QA assertions after Root review: public enum/bit semantics and pre-disable public lifecycle status, then public manager/owner release. No runtime retry performed. Native audio heard receipt, native warning text pixels, broader Meta interactions and all other remaining acceptance remain NOT_EXECUTED. Existing browser warning readability PASS is unchanged; overall Task7 incomplete.
''',encoding='utf-8')
save('sealed_hashes.json',{p.relative_to(N).as_posix():sha(p) for p in N.rglob('*') if p.is_file() and p.name!='sealed_hashes.json' and '__pycache__' not in p.parts})
print(json.dumps({n:sha(N/n) for n in ('verdict.json','report.md','phase_checkpoint.json','sealed_hashes.json')}))
