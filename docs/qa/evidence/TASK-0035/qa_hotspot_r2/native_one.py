import hashlib,http.client,json,logging,os,secrets,shutil,socket,ssl,subprocess,sys,time
from pathlib import Path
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
assert not (qa.RUNS/'launcher.lease.json').exists() and not qa.listeners()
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
proc,receipt=qa.spawn('hotspot_fresh',timer=600)
record={'scenario':'fresh installed normal-token GUI on Windows Mobile Hotspot with Ethernet attached','exe_sha256':qa.EXPECTED,'selected':selected,'bootstrap_pid':proc.pid,'started_at':time.time(),'path':'C:/Windows/System32','scene_sha256_before':scene,'sentinel_pid':sentinel.pid,'public_connection_method':'normal enrollment POST/cookie/bootstrap then original authenticated v4 hello/status/catalog; no browser Connect UI claim'}
run=kit=None;secrets_in_memory=[];ws=None;error=None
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
    last=None
    while time.time()<until:
        ev=qa.events(receipt);run=qa.private_run();status=qa.copy_live(run,'hotspot_fresh')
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
    # Use the normal public enrollment path. Never read the copied control grant.
    proof=config['enrollment_proof'];secrets_in_memory.append(proof)
    code,headers,_=request('/participant/enroll','POST',json.dumps({'proof':proof}));assert code==303
    cookie=headers['Set-Cookie'].split(';',1)[0];secrets_in_memory.append(cookie.split('=',1)[1])
    assert 'Secure' in headers['Set-Cookie'] and 'HttpOnly' in headers['Set-Cookie']
    code,_,body=request('/participant/bootstrap','POST','{}',cookie);assert code==200
    bootstrap=json.loads(body);assert bootstrap['endpoint']=='wss://'+ip+':19443/xr-control'
    secrets_in_memory.append(bootstrap['grant'])
    sys.path.insert(0,profile['websockets_path']);sys.path.insert(0,str(qa.ROOT/'app_exts/llmpda.xr.gateway'))
    from websockets.sync.client import connect
    from llmpda_xr_gateway import protocol
    logger=logging.getLogger('qa-no-wire');logger.disabled=True
    ws=connect(bootstrap['endpoint'],ssl_context=tls,origin=origin,subprotocols=['llmpda.xr.control.v4'],open_timeout=5,close_timeout=3,compression=None,logger=logger)
    assert ws.subprotocol=='llmpda.xr.control.v4'
    sid=None;sequence=0
    def command(kind,payload):
        global sid,sequence
        sequence+=1;rid=secrets.token_hex(16)
        raw=json.dumps(dict(version=4,type=kind,client_id=bootstrap['clientId'],session_id=sid,request_id=rid,sequence=sequence,payload=payload),separators=(',',':'))
        protocol.decode(raw,server=False,version=4)
        ws.send(raw)
        response=protocol.decode(ws.recv(timeout=5),server=True,version=4)
        assert response.type=='result' and response.request_id==rid and response.client_id==bootstrap['clientId']
        if sid is None:sid=response.session_id
        else:assert response.session_id==sid
        return response.payload
    hello=command('hello',{'grant':bootstrap['grant'],'client_nonce':secrets.token_hex(16)});assert hello['version']==4
    result=command('status',{});s=result['status']
    protocol.safe_status(s,version=4)
    assert s['connected'] and not s['running'] and not s['startAllowed'] and not s['scenarioLoaded']
    catalog=command('catalog',{'cursor':0});assert catalog['entries']
    record['authenticated_public_connection']={'enroll_http':303,'bootstrap_http':200,'cookie_secure_httponly':True,'protocol':4,'subprotocol':ws.subprotocol,'hello_accepted':True,'authoritative_status':s,'catalog_count':len(catalog['entries']),'commands_sent':['hello','status','catalog'],'grant_obtained_only_from_public_bootstrap':True}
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
    error=type(exc).__name__+': '+str(exc)
    # Exceptions contain only finite test assertions, never bodies/headers/config.
    if any(secret in error for secret in secrets_in_memory):error='redacted assertion failure'
    record['failure']=error;qa.copy_live(run or qa.private_run(),'hotspot_failure')
    if proc.poll() is None:
        try:qa.close_gui(proc)
        except Exception:pass
        until=time.time()+65
        while proc.poll() is None and time.time()<until:time.sleep(.2)
finally:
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
    record['secret_scan_matches']=[]
    for p in (qa.ROOT/'docs/qa/evidence/TASK-0035').rglob('*'):
        if p.is_file() and any(s.encode() in p.read_bytes() for s in secrets_in_memory):record['secret_scan_matches'].append(str(p.relative_to(qa.ROOT)))
    if record['secret_scan_matches'] or not record['ca_key_and_templates_unchanged'] or record['scene_sha256_after']!=scene:
        error=error or 'secrets or protected external inputs changed';record['failure']=error
    sentinel.stdin.close();sentinel.wait(timeout=5)
    record['passed']=error is None;save()
    print(json.dumps({k:record.get(k) for k in ('passed','failure','participant_url','ready_seconds','cleanup_seconds','owned_cleanup','ca_key_and_templates_unchanged','secret_scan_matches')}),flush=True)
sys.exit(0 if error is None else 1)
