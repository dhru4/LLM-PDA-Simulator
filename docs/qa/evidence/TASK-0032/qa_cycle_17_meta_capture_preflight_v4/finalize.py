import hashlib,json
from pathlib import Path
N=Path(__file__).resolve().parent;R=N.parents[4]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def save(n,v):(N/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
a=read(N/'qualification_attempt_1.json');assert a['usable_timing'] and a['attempt']==1 and a['capture_elapsed_ms']<=12000 and a['elapsed_session_ms']<=60000
assert (N/'qualification_1.jpg').stat().st_size<=4*1024**2 and not (N/'qualification_2.jpg').exists()
checkpoint=R/'docs/qa/evidence/TASK-0032/implementation/repair_17/placement_batch/checkpoint-after.json'
assert sha(checkpoint)=='a51163da293fae7847bfefaacd70412c87d21327eaab9e970eecdc031e407c80'
assert all(sha(R/p)==v['sha256'] for p,v in read(checkpoint)['files'].items())
out={'result':'PASS','scope':'Inactive Meta frontend focus/capture capability only','actual_pixels':'Meta XR Simulator ready-for-application page; XR runtime enabled toggle visible. No cockpit/native trial running.','visual_review':'QA inspected automatically displayed screenshot; actual frontend identity agrees with returned Window','capture_elapsed_ms':a['capture_elapsed_ms'],'focus_sequence_elapsed_ms':a['elapsed_session_ms'],'captures':1,'image_bytes':a['image']['bytes'],'returned_window':a['window'],'source54_exact':True,'native_runtime_launched':False,'trial_started':False,'operator_readiness_written':False,'audio_actions':False,'runtime_security_settings_changed':False,'substitutes_native_readiness':False,'native_visual_audio_acceptance':'NOT_EXECUTED','full_task_complete':False}
save('result.json',out)
(N/'report.md').write_text('''# Inactive Meta capture capability: PASS

One documented fresh list/get/activate/immediate capture produced actual Meta XR Simulator ready-for-application pixels. Capture and persistence99.942ms; complete sequence297.858ms;105609-byte image, within all bounds. Returned state.window retained; no retry, Kit launch, trial, readiness/audio or runtime/security changes. Source54 unchanged. This is only a focus/capture capability check; real native cockpit/warning and revised audio-production acceptance remain required and unexecuted. No overall Task7 PASS.
''',encoding='utf-8')
save('sealed_hashes.json',{p.name:sha(p) for p in N.iterdir() if p.is_file() and p.name!='sealed_hashes.json'})
print(json.dumps({'count':len(read(N/'sealed_hashes.json')),'seal':sha(N/'sealed_hashes.json'),'result':sha(N/'result.json'),'report':sha(N/'report.md')}))
