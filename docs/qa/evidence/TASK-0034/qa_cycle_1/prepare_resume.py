import hashlib,json,shutil
from pathlib import Path
import psutil
import native_helpers as qa
result=json.loads((qa.OUT/'native_result.json').read_text(encoding='utf8'))
gui=json.loads((qa.OUT/'native_gui.json').read_text(encoding='utf8'))['events']
assert any(e['state']=='stopped' for e in gui) and not any(e['state']=='error' for e in gui)
assert not psutil.pid_exists(result['kit_pid']) and not psutil.pid_exists(result['bootstrap_pid'])
run=qa.RUNS/result['run_id'];assert not run.exists() and not (qa.RUNS/'launcher.lease.json').exists() and not qa.listeners()
out=qa.OUT/'resume_1';out.mkdir(exist_ok=False)
for name in ('native_helpers.py','native_one.py'):
    shutil.copyfile(qa.OUT/name,out/name)
file=out/'native_one.py';s=file.read_text(encoding='utf8')
old="        ws.send(protocol.encode(kind,bootstrap['clientId'],sid,rid,sequence,payload,version=4))"
new="        raw=json.dumps(dict(version=4,type=kind,client_id=bootstrap['clientId'],session_id=sid,request_id=rid,sequence=sequence,payload=payload),separators=(',',':'))\n        protocol.decode(raw,server=False,version=4)\n        ws.send(raw)"
assert s.count(old)==1;s=s.replace(old,new)
file.write_text(s,encoding='utf8')
receipt={'classification':'TEST_ERROR','failed_original_harness_sha256':hashlib.sha256((qa.OUT/'native_one.py').read_bytes()).hexdigest(),'corrected_harness_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'prior_kit_absent':True,'prior_launcher_absent':True,'prior_run_and_lease_absent':True,'owned_listeners_absent':True,'normal_cleanup_seconds':next(e['observed_at'] for e in gui if e['state']=='stopped')-next(e['observed_at'] for e in gui if e['state']=='stopping'),'production_changes':False,'root_authorized_fresh_acceptance_after_test_error':True,'reopening_behavior_tests':False}
(out/'resume_authority_and_prior_cleanup.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf8');print(json.dumps(receipt))
