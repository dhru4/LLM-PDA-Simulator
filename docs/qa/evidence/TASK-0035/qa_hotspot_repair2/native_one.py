import hashlib,http.client,json,logging,os,secrets,shutil,socket,ssl,subprocess,sys,time,traceback
from pathlib import Path
from public_flow import PublicFlow
import psutil
import native_helpers as qa
sys.path.insert(0,str(qa.ROOT))
from tools import xr_demo_lan as lan,xr_demo_hotspot as hotspot,xr_demo_runtime as runtime
facts=hotspot.snapshot(dll_scope=runtime.child_dll_scope,sanitize=runtime.sanitized_environment)
native_rows=lan.native_snapshot();selected=hotspot.select_hotspot(facts,native_rows)
assert facts['standard_token'] and selected['standard_token'] and facts['tethering_state']=='On'
assert any(r['if_type']==6 and r['oper']==1 for r in native_rows)
(qa.OUT/'hotspot_prelaunch_snapshot.json').write_text(json.dumps({'facts':facts,'native':native_rows,'selected':selected},indent=2)+'\n',encoding='utf8')
ip=selected['ip'];origin='https://'+ip+':19444'
label=sys.argv[1];assert label in ('generation1','generation2')
old_run=qa.RUNS/'85709d7d0a95b6f856b248afdabe2fa2'
old_hashes={p.relative_to(old_run):hashlib.sha256(p.read_bytes()).digest() for p in old_run.rglob('*') if p.is_file()}
archives_before={p:p.read_bytes() for p in qa.RUNS.glob('archived-lease-*.json')}
legacy_raw=None
assert not (qa.RUNS/'launcher.lease.json').exists()
check_archive=[p for p in archives_before if json.loads(archives_before[p]).get('run_id')==old_run.name]
assert len(check_archive)==1 and json.loads(archives_before[check_archive[0]])=={'launcher_pid':28052,'run_id':old_run.name}
if label=='generation2':assert json.loads((qa.OUT.parent/'generation1/native_result.json').read_text(encoding='utf8'))['passed']
assert not qa.listeners()
profile=json.loads((qa.PRIVATE/'launcher.profile.json').read_text(encoding='utf8'))
sidecar=json.loads(Path('D:/ov/XR Demo/LLMPDA-XR-Demo.profile.json').read_text(encoding='utf8'))
assert profile==sidecar and profile['schema']=='llmpda_xr_demo_launcher_v2' and profile['network_mode']=='windows_mobile_hotspot'
template_path=Path(profile['interface_template']);template=json.loads(template_path.read_text(encoding='utf8'))
control_path=Path(template['control_config']);control_template=json.loads(control_path.read_text(encoding='utf8'))
preserve_paths=[template_path,control_path,Path(profile['ca_certificate']),Path(profile['ca_certificate']).parent/'rootCA-key.pem']
protected={p:hashlib.sha256(p.read_bytes()).digest() for p in preserve_paths}
scene=hashlib.sha256((qa.ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest()
logs={p:p.stat().st_mtime_ns for p in qa.LOGS.rglob('*.log')}
sentinel=subprocess.Popen([sys.executable,'-c','import sys;sys.stdin.buffer.read()'],stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
proc,receipt=qa.spawn('repair1_'+label,timer=600)
record={'scenario':'fresh installed normal-token GUI on Windows Mobile Hotspot with Ethernet attached','exe_sha256':qa.EXPECTED,'selected':selected,'bootstrap_pid':proc.pid,'started_at':time.time(),'path':'C:/Windows/System32','scene_sha256_before':scene,'sentinel_pid':sentinel.pid,'public_connection_method':'normal enrollment POST/cookie/bootstrap then original authenticated v4 hello/status/catalog; no browser Connect UI claim'}
run=kit=None;secrets_in_memory=[];ws=None;flow=None;error=None
record['phase']='startup'
def phase(name):record['phase']=name;save();print(name,flush=True)
def check(value,label):
    if not value:record['failed_assertion']=label;save();raise AssertionError(label)
def save():
    (qa.OUT/'native_result.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
def request(path,method='GET',body=None,cookie=None):
    conn=http.client.HTTPSConnection(ip,19444,context=tls,timeout=5)
    headers={'Host':ip+':19444','Origin':origin}
    if body is not None:headers['Content-Type']='application/json'
    if cookie is not None:headers['Cookie']=cookie
    try:
        conn.request(method,path,body=body,headers=headers);r=conn.getresponse();return r.status,dict(r.getheaders()),r.read()
    finally:conn.close()
try:
    until=time.time()+205
    phase('wait_native_render_ready')
    last=None
    while time.time()<until:
        ev=qa.events(receipt);run=qa.private_run();status=qa.copy_live(run,'hotspot_fresh')
        lease_path=qa.RUNS/'launcher.lease.json'
        if lease_path.is_file():
            try:identity_value=json.loads(lease_path.read_text(encoding='utf8'))
            except (FileNotFoundError,json.JSONDecodeError):identity_value={}
            if identity_value.get('schema')=='llmpda_xr_launcher_lease_v2' and type(identity_value.get('child')) is dict:
                matches=[]
                for own_pid,created in ((identity_value['launcher_pid'],identity_value['launcher_created']),(identity_value['child']['pid'],identity_value['child']['created'])):
                    actual=runtime.process_identity(own_pid);matches.append(actual['state']=='live' and actual['created']==created)
                if all(matches):record['live_v2_identity_before_ready']={'launcher_pid':identity_value['launcher_pid'],'child_pid':identity_value['child']['pid'],'launcher_creation_matches':True,'child_creation_matches':True};save()
        if ev and ev[-1]['state']!=last:last=ev[-1]['state'];print(last,flush=True)
        errors=[e for e in ev if e['state']=='error'];assert not errors,errors
        ready=[e for e in ev if e['state']=='waiting']
        if ready:break
        assert proc.poll() is None,'launcher exited before ready';time.sleep(.1)
    else:raise AssertionError('readiness timeout')
    kit=next(e['facts']['pid'] for e in ev if e['state']=='kit_started')
    assert status['pid']==kit and status['run_id']==run.name
    assert all(status[k] for k in ('stage_ready','service_ready','gateway_ready','media_ready'))
    assert status['service_state']=='EMPTY' and not any(status[k] for k in ('timeline_playing','connected','failed'))
    assert ready[-1]['facts']['url']==origin+'/participant/enroll'
    selection=next(e['facts'] for e in ev if e['facts'].get('network_mode')=='windows_mobile_hotspot')
    assert selection['selected_ip']==ip and selection['selected_prefix']==selected['prefix']
    record['packaged_hotspot_selection']=selection
    record.update(kit_pid=kit,run_id=run.name,ready_seconds=time.time()-record['started_at'],native_status_ready=status,participant_url=ready[-1]['facts']['url'],expires_at=ready[-1]['facts']['expires_at'],listeners_ready=qa.listeners())
    for port in (19443,19444):
        owner=kit if port==19443 else next(r['pid'] for r in record['listeners_ready'] if r['port']==port)
        assert any(r['port']==port and r['address']==ip and r['pid']==owner for r in record['listeners_ready'])
        if port==19444:assert owner in qa.family(proc)
    assert any(r['port']==49100 and r['pid']==kit for r in record['listeners_ready'])
    phase('lease_recovery_and_identity')
    old_unchanged={p.relative_to(old_run):hashlib.sha256(p.read_bytes()).digest() for p in old_run.rglob('*') if p.is_file()}==old_hashes
    check(old_unchanged,'legacy_run_byte_identical')
    current_lease=json.loads((qa.RUNS/'launcher.lease.json').read_text(encoding='utf8'))
    check(set(current_lease)=={'schema','run_id','launcher_pid','launcher_created','child'} and current_lease['schema']=='llmpda_xr_launcher_lease_v2' and current_lease['run_id']==run.name,'new_lease_v2_schema')
    check(current_lease['child']['pid']==kit,'new_lease_child_pid')
    for pid,created in ((current_lease['launcher_pid'],current_lease['launcher_created']),(kit,current_lease['child']['created'])):
        identity=runtime.process_identity(pid);check(identity['state']=='live' and identity['created']==created,'new_lease_creation_identity')
    record['new_lease_identity_verified']=True
    if legacy_raw is not None:
        added=[p for p in qa.RUNS.glob('archived-lease-*.json') if p not in archives_before]
        check(len(added)==1 and added[0].read_bytes()==legacy_raw,'legacy_lease_exact_archival')
        record['legacy_recovery']={'old_run_byte_identical':True,'archive_raw_exact':True,'archive_filename':added[0].name,'old_launcher_absent':True,'old_child_absent':True,'performed_by_installed_EXE':True}
    record['render_completion_gated_readiness']=True
    diagnostic=json.loads((run/'bootstrap-diagnostic.json').read_text(encoding='utf8'))
    render_samples=[x for x in diagnostic.get('samples',[]) if x['phase'].startswith('render_')]
    check(any(x['phase']=='render_task_started' for x in render_samples) and any(x['phase']=='render_complete' for x in render_samples),'one_original_render_completion_observed')
    check(sum(x['phase']=='render_task_started' for x in render_samples)==1 and sum(x['phase']=='render_complete' for x in render_samples)==1 and all(type(x['facts']['attempt']) is int and 0<=x['facts']['attempt']<=1 for x in render_samples),'no_render_retry')
    record['render_startup_diagnostics']=render_samples
    phase('endpoint_and_trusted_TLS')
    config=json.loads((run/'interface.json').read_text(encoding='utf8'));control=json.loads((run/'control.json').read_text(encoding='utf8'))
    assert config['address']==control['address']==ip and config['origin']==origin and control['origins']==[origin]
    assert config['authority']==ip+':19444' and control['authority']==ip+':19443'
    assert Path(config['certificate'])==Path(control['certificate'])==run/'lan-leaf.pem'
    assert Path(config['private_key'])==Path(control['private_key'])==run/'lan-leaf-key.pem'
    allowed={'address','authority','origin','origins','certificate','private_key','control_config','enrollment_proof','grant','grant_expires_at'}
    for original,copied in ((template,config),(control_template,control)):
        assert {k:v for k,v in original.items() if k not in allowed}=={k:v for k,v in copied.items() if k not in allowed}
    record['endpoint_and_unrelated_fields_verified']=True
    record['leaf_and_key_owned_present']=all((run/n).is_file() for n in ('lan-leaf.pem','lan-leaf-key.pem'))
    tls=ssl.create_default_context(cafile=profile['ca_certificate']);tls.minimum_version=ssl.TLSVersion.TLSv1_2
    with socket.create_connection((ip,19443),timeout=5) as raw:
        with tls.wrap_socket(raw,server_hostname=ip) as sock:
            record['verified_wss_tls']=sock.version();record['leaf_ip_san']=sock.getpeercert()['subjectAltName']
            assert ('IP Address',ip) in sock.getpeercert()['subjectAltName']
    record['http']=[]
    for path in ('/participant/enroll','/participant/','/participant/xr_participant/enroll.js','/participant/xr_participant/app.js','/participant/xr_participant/style.css','/participant/xr_participant/vendor/cloudxr.js'):
        code,headers,body=request(path);assert code==200 and body
        record['http'].append({'path':path,'status':code,'bytes':len(body),'sha256':hashlib.sha256(body).hexdigest()})
    record['screenshots_ready']=qa.screenshot(qa.family(proc)|{kit},'hotspot_ready');save()
    phase('public_enrollment_flow')
    sys.path.insert(0,profile['websockets_path']);sys.path.insert(0,str(qa.ROOT/'app_exts/llmpda.xr.gateway'))
    from websockets.sync.client import connect
    from llmpda_xr_gateway import protocol
    logger=logging.getLogger('qa-no-wire');logger.disabled=True
    flow=PublicFlow(protocol,request,lambda *a,**k:connect(*a,logger=logger,**k),tls,origin,config['enrollment_proof'],record,save)
    record['authenticated_public_connection']=flow.run();ws=flow.ws;secrets_in_memory=flow.secret_values
    phase('GUI_connected_EMPTY_paused')
    until=time.time()+12
    while time.time()<until:
        status=qa.copy_live(run,'hotspot_connected');ev=qa.events(receipt)
        if status and status['connected'] and any(e['state']=='connected' for e in ev):break
        time.sleep(.1)
    else:raise AssertionError('GUI/native connection status not observed')
    assert status['service_state']=='EMPTY' and not status['timeline_playing'] and not status['failed']
    record['native_status_connected']=status;record['gui_connected_event']=next(e for e in ev if e['state']=='connected')
    record['screenshots_connected']=qa.screenshot(qa.family(proc)|{kit},'hotspot_connected');save();print('authenticated_connected_EMPTY',flush=True)
    # One ordinary launcher close after completed acceptance, using unchanged cleanup.
    phase('normal_owned_close')
    qa.close_gui(proc);began=time.time();observations=[]
    while time.time()-began<65:
        ev=qa.events(receipt);qa.copy_live(run,'hotspot_stopping')
        assert not any(e['state']=='error' for e in ev),ev
        observations.append({'at':time.time(),'owned_kit_alive':psutil.pid_exists(kit),'sentinel_alive':sentinel.poll() is None,'native_window_titles':[t for _,_,t in qa.windows({kit})]})
        if any(e['state']=='stopped' for e in ev):break
        time.sleep(.2)
    else:raise AssertionError('normal owned shutdown timeout')
    proc.wait(timeout=8);assert proc.returncode==0
    record.update(cleanup_seconds=next(e['observed_at'] for e in ev if e['state']=='stopped')-next(e['observed_at'] for e in ev if e['state']=='stopping'),shutdown_observations=observations,owned_cleanup=not psutil.pid_exists(kit) and not qa.listeners() and not run.exists() and not (qa.RUNS/'launcher.lease.json').exists(),human_dialog_actions=0,native_window_actions=0)
    assert record['owned_cleanup'] and sentinel.poll() is None
except Exception as exc:
    error=type(exc).__name__
    record['failure_detail']=flow.failure(exc) if flow is not None else {'phase':record.get('phase'),'exception_type':type(exc).__name__,'assertion':record.get('failed_assertion'),'traceback':[{'basename':Path(f.filename).name,'function':f.name,'line':f.lineno} for f in traceback.extract_tb(exc.__traceback__)[-6:]]}
    if flow is not None:secrets_in_memory=flow.secret_values;ws=flow.ws
    # Exceptions contain only finite test assertions, never bodies/headers/config.
    if any(secret in error for secret in secrets_in_memory):error='redacted assertion failure'
    record['failure']=error;qa.copy_live(run or qa.private_run(),'hotspot_failure')
    if proc.poll() is None:
        try:qa.close_gui(proc)
        except Exception:pass
        until=time.time()+65
        while proc.poll() is None and time.time()<until:time.sleep(.2)
finally:
    if flow is not None:secrets_in_memory=flow.secret_values;ws=flow.ws
    if ws is not None:
        try:ws.close()
        except Exception:pass
    if receipt.exists():shutil.copyfile(receipt,qa.OUT/'native_gui.json')
    record['raw_logs']=[]
    for path in qa.LOGS.rglob('*.log'):
        if path not in logs or path.stat().st_mtime_ns!=logs[path]:
            dest=qa.OUT/('native_'+path.name);shutil.copyfile(path,dest);record['raw_logs'].append(str(dest))
            if path.name.startswith('kit_'):
                text=dest.read_text(encoding='utf8',errors='replace')
                record['native_flags']={'scene_open':'highway_v4_physics.usda opened successfully' in text,'no_START':'[LLM-PDA M8] START' not in text,'no_shutdown_cancellation':'Shutdown cancellation was requested' not in text and 'Shutdown attempt was cancelled' not in text}
                if not all(record['native_flags'].values()):error=error or 'native log assertion';record['failure']=error
    record['ca_key_and_templates_unchanged']=all(hashlib.sha256(p.read_bytes()).digest()==h for p,h in protected.items())
    record['scene_sha256_after']=hashlib.sha256((qa.ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest()
    record['sentinel_alive_final']=sentinel.poll() is None
    record['legacy_run_byte_identical_final']={p.relative_to(old_run):hashlib.sha256(p.read_bytes()).digest() for p in old_run.rglob('*') if p.is_file()}==old_hashes
    record['archives_prior_unchanged']=all(p.is_file() and p.read_bytes()==raw for p,raw in archives_before.items())
    if legacy_raw is not None:
        record['legacy_archive_retained_exact']=any(p.read_bytes()==legacy_raw for p in qa.RUNS.glob('archived-lease-*.json'))
    if not record['legacy_run_byte_identical_final'] or not record['archives_prior_unchanged']:
        error=error or 'legacy_preservation';record['failure']=error
    record['owned_state_final']={'kit_alive':psutil.pid_exists(kit) if kit else False,'launcher_alive':proc.poll() is None,'run_retained':run.exists() if run else False,'lease_retained':(qa.RUNS/'launcher.lease.json').exists(),'listeners':qa.listeners()}
    record['secret_scan_matches']=[]
    for p in (qa.ROOT/'docs/qa/evidence/TASK-0035').rglob('*'):
        if p.is_file() and any(s.encode() in p.read_bytes() for s in secrets_in_memory):record['secret_scan_matches'].append(str(p.relative_to(qa.ROOT)))
    if record['secret_scan_matches'] or not record['ca_key_and_templates_unchanged'] or record['scene_sha256_after']!=scene:
        error=error or 'secrets or protected external inputs changed';record['failure']=error
    sentinel.stdin.close();sentinel.wait(timeout=5)
    record['passed']=error is None;save()
    print(json.dumps({k:record.get(k) for k in ('passed','failure','participant_url','ready_seconds','cleanup_seconds','owned_cleanup','ca_key_and_templates_unchanged','secret_scan_matches')}),flush=True)
sys.exit(0 if error is None else 1)
