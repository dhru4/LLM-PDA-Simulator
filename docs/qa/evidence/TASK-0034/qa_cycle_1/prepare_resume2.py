import hashlib,json,shutil,sys
from pathlib import Path
import psutil
import native_helpers as qa
prior=qa.OUT/'resume_1';out=qa.OUT/'resume_2'
item=json.loads((prior/'native_result.json').read_text(encoding='utf8'));ev=json.loads((prior/'native_gui.json').read_text(encoding='utf8'))['events']
assert any(e['state']=='stopped' for e in ev) and not any(e['state']=='error' for e in ev)
assert not psutil.pid_exists(item['kit_pid']) and not psutil.pid_exists(item['bootstrap_pid']) and not (qa.RUNS/item['run_id']).exists() and not (qa.RUNS/'launcher.lease.json').exists() and not qa.listeners()
out.mkdir(exist_ok=False)
for name in ('native_helpers.py','native_one.py'):shutil.copyfile(prior/name,out/name)
file=out/'native_one.py';s=file.read_text(encoding='utf8')
old="    assert s['connected'] and s['state']=='EMPTY' and not s['running'] and not s['startAllowed']"
new="    protocol.safe_status(s,version=4)\n    assert s['connected'] and not s['running'] and not s['startAllowed'] and not s['scenarioLoaded']"
assert s.count(old)==1;s=s.replace(old,new);file.write_text(s,encoding='utf8')
sys.path.insert(0,str(qa.ROOT/'app_exts/llmpda.xr.gateway'))
from llmpda_xr_gateway import protocol
projection={name:False for name in protocol.FLAGS|{'prepareAllowed','preparing'}}
projection.update(connected=True,selected_id=None,reason='no_selection')
protocol.safe_status(projection,version=4)
assert 'state' not in projection
record={'classification':'TEST_ERROR','cause':'QA incorrectly expected state in safe_status v4; actual contract flags/selected_id/reason only','connected_live_proof':json.loads((prior/'wifi_failure_status.json').read_text(encoding='utf8')),'corrected_client_envelope_and_status_contract_validated':True,'prior_kit_and_launcher_absent':True,'prior_run_lease_listeners_absent':True,'normal_cleanup_seconds':next(e['observed_at'] for e in ev if e['state']=='stopped')-next(e['observed_at'] for e in ev if e['state']=='stopping'),'production_changes':False,'prior_harness_sha256':hashlib.sha256((prior/'native_one.py').read_bytes()).hexdigest(),'corrected_harness_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'reopening_behavior_tests':False}
(out/'resume_authority_and_prior_cleanup.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8');print(json.dumps(record))
