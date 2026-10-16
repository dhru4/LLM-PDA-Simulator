"""Authorized unchanged EXE diagnostic; all GUI inputs are performed separately via Computer Use."""
import ctypes,hashlib,http.client,json,logging,os,shutil,socket,ssl,subprocess,sys,threading,time,traceback
from ctypes import wintypes as w
from pathlib import Path
import psutil
from public_flow import PublicFlow
from shared_read import read_json,K
from watcher_contract import status_observation,finite_diagnostic,post_ready_sample
ROOT=Path.cwd();OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT))
from tools import xr_demo_runtime as runtime,xr_demo_lan as lan,xr_demo_hotspot as hotspot
PRIVATE=Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8');RUNS=PRIVATE/'runs'
EXE=Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe');LOGS=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/logs')
EXPECTED='32406038a75a310a73383c3549871e63d38c7e3dfb28c55a63cee9d1d45cf7e4'
K.OpenProcess.argtypes=[w.DWORD,w.BOOL,w.DWORD];K.OpenProcess.restype=w.HANDLE
K.GetExitCodeProcess.argtypes=[w.HANDLE,ctypes.POINTER(w.DWORD)];K.GetExitCodeProcess.restype=w.BOOL
proofs_in_memory=[];grants_in_memory=[];sessions_in_memory=[]
HOLDS=(60,240,120);record={'scenario':'three Start/authenticate/hold/Stop cycles in SAME untimed GUI','exe_sha256':EXPECTED,'cycles':[],'ui_actions':[],'manual_Quest_streaming':'NOT_EXECUTED','repair_counter':'4 (one explicitly additional cycle)'}
stopwatch=threading.Event();state_lock=threading.Lock();current={};observer_error=[];secrets_memory=[];known_kits={};proc=None
def save():
    (OUT/'baseline_result.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
def phase(value,**facts):
    record['phase']=value;record.update(facts);save();print(value,flush=True)
def check(v,label):
    if not v:record['failed_assertion']=label;save();raise AssertionError(label)
def read_optional(path):
    try:return read_json(path),'ok'
    except OSError as e:return None,'missing' if e.errno in (2,3) else 'read_error'
    except (ValueError,UnicodeError):return None,'parse_error'
def listeners():
    return [dict(port=c.laddr.port,address=c.laddr.ip,pid=c.pid) for c in psutil.net_connections(kind='tcp') if c.status=='LISTEN' and c.laddr.port in (19443,19444,49100)]
def actions():
    try:return json.loads((OUT/'ui_actions.json').read_text(encoding='utf8'))
    except (FileNotFoundError,json.JSONDecodeError):return []
def intended(kind,cycle):return next((x for x in actions() if x['action']==kind and x['cycle']==cycle),None)
def events():
    v,_=read_optional(receipt);return v.get('events',[]) if type(v) is dict else []
def watcher():
    previous_diag={};previous_exit=set();lastports=0;ports=[];lease_cache={}
    with (OUT/'watcher_samples.jsonl').open('w',encoding='utf8') as stream:
      while not stopwatch.is_set():
        began=time.monotonic();now=time.time();sample={'at':now,'monotonic':began}
        try:
            gui_events=events();generation=max((e.get('generation',0) for e in gui_events),default=0)
            # The unchanged lease writer is not sampled during its one child update.
            # kit_started is emitted only AFTER that atomic update completes.
            admitted=any(e['state']=='kit_started' and e.get('generation')==generation for e in gui_events)
            lease=lease_cache.get(generation);lr='cached' if lease is not None else 'not_yet_kit_started'
            if lease is None and admitted:
                lease,lr=read_optional(RUNS/'launcher.lease.json')
                if type(lease) is dict and type(lease.get('child')) is dict:lease_cache[generation]=lease
            sample['lease_read']=lr;sample['lease_present']=(RUNS/'launcher.lease.json').exists();sample['gui_generation']=generation
            if type(lease) is dict:
                rid=lease.get('run_id');child=lease.get('child');sample['run_id']=rid
                sample['launcher_pid']=lease.get('launcher_pid')
                if type(child) is dict:
                    pid=child['pid'];sample['child_pid']=pid;
                    if pid not in known_kits:known_kits[pid]={'created':child['created'],'handle':K.OpenProcess(0x101000,False,pid)}
                    sample['launcher_identity_matches']=runtime.process_identity(lease['launcher_pid']).get('created')==lease['launcher_created']
                    sample['child_identity_matches']=runtime.process_identity(pid).get('created')==child['created']
                    run=RUNS/rid;value,sr=read_optional(run/'status.json');sample['status_read']=sr
                    if sr=='ok':sample['status']=status_observation(value,rid,pid,time.time())
                    sample['status_tmp_present']=(run/'status.tmp').exists()
                    try:sample['status_tmp_mtime']=(run/'status.tmp').stat().st_mtime
                    except FileNotFoundError:pass
                    marker,mr=read_optional(run/'stop.json');sample['stop_marker_present']=(run/'stop.json').exists();sample['stop_marker_read']=mr
                    sample['stop_marker_identity_matches']=marker=={'run_id':rid,'pid':pid}
                    diag,dr=read_optional(run/'bootstrap-diagnostic.json');sample['diagnostic_read']=dr
                    if dr=='ok':
                        try:clean=finite_diagnostic(diag)
                        except (AssertionError,TypeError,KeyError):sample['diagnostic_rejected']=True
                        else:
                            sample['bootstrap_phase']=clean['phase'];sample['bootstrap_failed']=clean['failed']
                            if previous_diag.get(rid)!=clean:
                                with (OUT/'bootstrap_samples.jsonl').open('a',encoding='utf8') as df:df.write(json.dumps({'at':now,'diagnostic':clean})+'\n')
                                previous_diag[rid]=clean
            for pid,k in list(known_kits.items()):
                code=w.DWORD();observed=bool(k['handle'] and K.GetExitCodeProcess(k['handle'],ctypes.byref(code)))
                if pid not in previous_exit and observed and code.value!=259:
                    sample.setdefault('first_observed_child_exits',[]).append({'pid':pid,'exit_code':code.value,'at':now});previous_exit.add(pid)
            if now-lastports>=2:ports=listeners();lastports=now
            sample['listeners']=ports;sample['ports_sample_at']=lastports
            with state_lock:current.clear();current.update(sample)
            stream.write(json.dumps(sample)+'\n');stream.flush()
        except Exception as e:
            observer_error.append({'at':now,'exception_type':type(e).__name__});stream.write(json.dumps({'at':now,'observer_exception':type(e).__name__})+'\n');stream.flush()
        stopwatch.wait(max(0,.25-(time.monotonic()-began)))
def latest():
    with state_lock:return dict(current)
def unexpected(cycle,row):
    ev=events()[row['event_start']:]
    terminal=next((e for e in ev if e['state'] in ('stopping','error','expired')),None)
    if terminal is not None and intended('Stop',cycle) is None:
        row['unexpected_terminal']=terminal;row['watcher_at_unexpected']=latest();save();raise AssertionError('unexpected_stack_shutdown_before_intended_GUI_Stop')
    check(proc.poll() is None,'same_GUI_process_alive')
    check(not observer_error,'observer_has_no_exceptions')
def request_factory(ip,tls):
    origin='https://'+ip+':19444'
    def request(path,method='GET',body=None,cookie=None):
        conn=http.client.HTTPSConnection(ip,19444,context=tls,timeout=5);headers={'Host':ip+':19444','Origin':origin}
        if body is not None:headers['Content-Type']='application/json'
        if cookie is not None:headers['Cookie']=cookie
        try:
            conn.request(method,path,body=body,headers=headers);response=conn.getresponse();return response.status,dict(response.getheaders()),response.read()
        finally:conn.close()
    return origin,request
def preserve_private():
    return {p:hashlib.sha256(p.read_bytes()).digest() for p in RUNS.rglob('*') if p.is_file()}
def main():
    global proc,receipt
    admission=json.loads((OUT/'admission.json').read_text());check(admission['gate']=='PRE_QA_READY' and len(admission['commands'])==4 and all(c['exit_code']==0 for c in admission['commands']),'offline_admission')
    check(json.loads((OUT/'watcher_qualification.json').read_text())['passed'],'observer_qualification')
    check(hashlib.sha256(EXE.read_bytes()).hexdigest()==EXPECTED,'exact_candidate')
    check(not (RUNS/'launcher.lease.json').exists() and not listeners(),'initial_owned_state_clear')
    before=preserve_private();profile=read_json(PRIVATE/'launcher.profile.json');sidecar=read_json(EXE.parent/'LLMPDA-XR-Demo.profile.json')
    check(profile==sidecar and profile['network_mode']=='windows_mobile_hotspot','unchanged_hotspot_profile')
    template=Path(profile['interface_template']);control=Path(read_json(template)['control_config'])
    pins=[PRIVATE/'launcher.profile.json',EXE.parent/'LLMPDA-XR-Demo.profile.json',template,control,Path(profile['ca_certificate']),Path(profile['ca_certificate']).parent/'rootCA-key.pem']
    pinbytes={p:p.read_bytes() for p in pins};oldlogs={p:p.stat().st_mtime_ns for p in LOGS.rglob('*.log')}
    sentinel=subprocess.Popen([sys.executable,'-c','import sys;sys.stdin.buffer.read()'],stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
    receipt=PRIVATE/('qa-restart-baseline-'+str(time.time_ns())+'.json')
    env=dict(os.environ);env.update(PATH='C:/Windows/System32',TMP=str(PRIVATE/'test-temp'),TEMP=str(PRIVATE/'test-temp'))
    args=[str(EXE),'--diagnostic-output',str(receipt)]
    record['launch']={'at':time.time(),'monotonic':time.monotonic(),'no_qa_timer':True,'args_flags':['--diagnostic-output'],'cwd_unrelated_private':True,'PATH_Windows_only':True,'start_policy':'first cycle is normal profile auto-Start; cycles2/3 actual same-window Start button'}
    proc=subprocess.Popen(args,cwd=PRIVATE/'test-temp',env=env);record['launcher_bootstrap_pid']=proc.pid;record['sentinel_pid']=sentinel.pid
    thread=threading.Thread(target=watcher,daemon=True);thread.start();ws=None;flow=None;failure=None
    try:
      for cycle,hold in enumerate(HOLDS,1):
        row={'cycle':cycle,'hold_required_seconds':hold,'event_start':len(events()) if cycle>1 else 0};record['cycles'].append(row)
        if cycle>1:
            phase('await_GUI_Start_'+str(cycle))
            until=time.monotonic()+180
            while intended('Start',cycle) is None and time.monotonic()<until:time.sleep(.1)
            check(intended('Start',cycle) is not None,'bounded_actual_GUI_Start')
        phase('cycle_'+str(cycle)+'_wait_ready');until=time.monotonic()+205
        while time.monotonic()<until:
            unexpected(cycle,row);ev=events()[row['event_start']:];waiting=next((e for e in ev if e['state']=='waiting'),None)
            if waiting:break
            time.sleep(.1)
        else:raise AssertionError('native_readiness_timeout')
        row['ready']=waiting;check(waiting.get('generation')==cycle,'current_GUI_generation');row['ready_at']=time.time()
        sync_deadline=time.monotonic()+3
        while time.monotonic()<sync_deadline:
            unexpected(cycle,row);ob=latest()
            if post_ready_sample(ob,waiting['observed_at']):break
            time.sleep(.05)
        else:raise AssertionError('post_ready_observer_sync_timeout')
        row['ready_watcher']=ob;row['post_ready_sample_synchronized']=True
        check(ob.get('status',{}).get('valid') and all(ob['status'].get(k) for k in ('stage_ready','service_ready','gateway_ready','media_ready')),'native_fresh_ready')
        check(ob['status']['service_state']=='EMPTY' and not ob['status']['timeline_playing'] and not ob['status']['failed'],'EMPTY_paused_ready')
        row['run_id']=ob['run_id'];row['kit_pid']=ob['child_pid'];row['identity_before_ready']={'launcher':ob['launcher_identity_matches'],'child':ob['child_identity_matches']};check(all(row['identity_before_ready'].values()),'v2_creation_identity')
        facts=hotspot.snapshot(dll_scope=runtime.child_dll_scope,sanitize=runtime.sanitized_environment);native=lan.native_snapshot();selected=hotspot.select_hotspot(facts,native);ip=selected['ip'];row['selected']=selected
        check(facts['standard_token'] and facts['tethering_state']=='On' and any(r['if_type']==6 and r['oper']==1 for r in native),'current_hotspot_and_Ethernet_Up')
        row['hotspot_checks']={'standard_token':True,'WinRT_On':True,'Ethernet_Up':True}
        tls=ssl.create_default_context(cafile=profile['ca_certificate']);origin,request=request_factory(ip,tls)
        check(waiting['facts']['url']==origin+'/participant/enroll','URL_matches_current_hotspot')
        check(waiting['facts']['expires_at']-time.time()>hold+35,'hold_below_actual_expiry')
        with socket.create_connection((ip,19443),timeout=5) as raw:
            with tls.wrap_socket(raw,server_hostname=ip) as s:row['TLS']={'version':s.version(),'IP_SAN_matches':('IP Address',ip) in s.getpeercert()['subjectAltName']};check(row['TLS']['IP_SAN_matches'],'trusted_IP_SAN')
        row['listeners_ready']=listeners()
        for port in (19443,19444):check(any(r['port']==port and r['address']==ip for r in row['listeners_ready']),'specific_hotspot_bind')
        check(any(r['port']==19443 and r['pid']==row['kit_pid'] for r in row['listeners_ready']),'sole_owned_gateway_listener')
        family={proc.pid}|{p.pid for p in psutil.Process(proc.pid).children(recursive=True)}
        check(all(r['pid'] in family for r in row['listeners_ready']),'all_reserved_listeners_owned')
        row['assets']=[]
        for path in ('/participant/enroll','/participant/','/participant/xr_participant/enroll.js','/participant/xr_participant/app.js','/participant/xr_participant/style.css','/participant/xr_participant/vendor/cloudxr.js'):
            code,_,body=request(path);check(code==200 and bool(body),'original_public_asset_200');row['assets'].append({'path':path,'status':code})
        # The proof is used only by the original public enrollment route and held in memory.
        config=read_json(RUNS/row['run_id']/'interface.json');proof=config['enrollment_proof'];row['fresh_enrollment_proof']=proof not in proofs_in_memory;check(row['fresh_enrollment_proof'],'fresh_run_proof');proofs_in_memory.append(proof);secrets_memory.append(proof);del config
        sys.path.insert(0,profile['websockets_path']);sys.path.insert(0,str(ROOT/'app_exts/llmpda.xr.gateway'))
        from websockets.sync.client import connect
        from llmpda_xr_gateway import protocol
        logger=logging.getLogger('qa-no-wire');logger.disabled=True
        row['connections']=[]
        def authenticate():
            nonlocal flow,ws
            connection={};row['connections'].append(connection)
            flow=PublicFlow(protocol,request,lambda *a,**k:connect(*a,logger=logger,**k),tls,origin,proof,connection,save)
            connection['outcome']=flow.run();ws=flow.ws;secrets_memory.extend(flow.secret_values);connection['fresh_grant']=flow.bootstrap['grant'] not in grants_in_memory;connection['fresh_session']=flow.sid not in sessions_in_memory;check(connection['fresh_grant'] and connection['fresh_session'],'fresh_public_credentials_each_cycle');grants_in_memory.append(flow.bootstrap['grant']);sessions_in_memory.append(flow.sid);connection['at']=time.time();save()
        authenticate();
        until=time.monotonic()+12
        while time.monotonic()<until:
            unexpected(cycle,row)
            if latest().get('status',{}).get('connected') and any(e['state']=='connected' and e.get('generation')==cycle for e in events()):break
            time.sleep(.1)
        else:raise AssertionError('native_GUI_connected_not_observed')
        row['native_GUI_connected']=True
        phase('cycle_'+str(cycle)+'_connected_hold');began=time.monotonic();laststatus=lastreconnect=began;row['hold_started_at']=time.time();row['periodic_status']=[]
        while time.monotonic()-began<hold:
            unexpected(cycle,row);now=time.monotonic();ob=latest();check(ob.get('run_id')==row['run_id'],'current_generation_identity')
            check(ob.get('status',{}).get('valid') and not ob['status']['failed'] and ob['status']['service_state']=='EMPTY' and not ob['status']['timeline_playing'],'stable_native_EMPTY_paused')
            if now-laststatus>=5:
                payload=flow.command('status',{});summary=flow.status_summary(payload['status']);check(summary['connected'] and not summary['running'] and not summary['startAllowed'],'periodic_connected_no_trial');row['periodic_status'].append({'at':time.time(),'status':summary});laststatus=now;save()
            time.sleep(.25)
        row['hold_actual_seconds']=time.monotonic()-began;row['hold_completed_at']=time.time();row['hold_end_watcher']=latest();phase('cycle_'+str(cycle)+'_await_GUI_Stop')
        until=time.monotonic()+180
        while intended('Stop',cycle) is None and time.monotonic()<until:unexpected(cycle,row);time.sleep(.1)
        check(intended('Stop',cycle) is not None,'bounded_actual_GUI_Stop');row['intended_Stop']=intended('Stop',cycle)
        until=time.monotonic()+65
        while time.monotonic()<until:
            ev=events()[row['event_start']:];errs=[e for e in ev if e['state']=='error'];check(not errs,'normal_stop_no_error')
            if any(e['state']=='stopped' for e in ev):break
            time.sleep(.1)
        else:raise AssertionError('normal_stop_timeout')
        if ws is not None:
            try:ws.close()
            except Exception as client_close:row['post_stop_client_close_exception']=type(client_close).__name__
            ws=None
        check(not (RUNS/'launcher.lease.json').exists() and not (RUNS/row['run_id']).exists() and not listeners() and not psutil.pid_exists(row['kit_pid']),'normal_owned_cleanup')
        check(sentinel.poll() is None and proc.poll() is None,'same_GUI_and_sentinel_survive_Stop')
        row['cleanup_events']=[e for e in ev if e['state'] in ('stopping','stopped')];check(len([e for e in ev if e['state']=='stopping'])==1 and next(e for e in ev if e['state']=='stopping').get('generation')==cycle and next(e for e in ev if e['state']=='stopping')['facts'].get('reason')=='operator_stop','finite_operator_stop_generation');row['cleanup_seconds']=next(e['observed_at'] for e in ev if e['state']=='stopped')-next(e['observed_at'] for e in ev if e['state']=='stopping');row['passed']=True;phase('cycle_'+str(cycle)+'_stopped_clean')
      phase('await_final_GUI_close');until=time.monotonic()+180
      while proc.poll() is None and time.monotonic()<until:time.sleep(.1)
      check(proc.poll()==0,'normal_final_GUI_close');record['passed']=True
    except Exception as e:
      failure=type(e).__name__;record['passed']=False;record['classification']='UNKNOWN' if record.get('failed_assertion')=='unexpected_stack_shutdown_before_intended_GUI_Stop' else 'TEST_ERROR_OR_PRODUCT_PENDING_CLASSIFICATION'
      record['failure']={'exception_type':failure,'assertion':record.get('failed_assertion'),'phase':record.get('phase'),'traceback':[{'basename':Path(f.filename).name,'function':f.name,'line':f.lineno} for f in traceback.extract_tb(e.__traceback__)[-5:]],'watcher':latest()}
      if flow is not None:secrets_memory.extend(flow.secret_values)
      phase('FAILED_no_further_cycles')
      until=time.monotonic()+70
      while (RUNS/'launcher.lease.json').exists() and time.monotonic()<until:time.sleep(.25)
    finally:
      if ws is not None:
        try:ws.close()
        except Exception:pass
      stopwatch.set();thread.join(timeout=5)
      for k in known_kits.values():
        if k.get('handle'):K.CloseHandle(k['handle'])
      if receipt.exists():shutil.copyfile(receipt,OUT/'gui_final.json')
      record['ui_actions']=actions();record['observer_errors']=observer_error
      record['old_private_bytes_preserved']=all(p.is_file() and hashlib.sha256(p.read_bytes()).digest()==digest for p,digest in before.items());record['old_private_inventory_unchanged']=set(before)=={p for p in RUNS.rglob('*') if p.is_file()};record['profile_CA_key_template_bytes_preserved']=all(p.is_file() and p.read_bytes()==raw for p,raw in pinbytes.items())
      record['sentinel_alive_final']=sentinel.poll() is None;record['final_owned_state']={'launcher_alive':proc.poll() is None,'lease_present':(RUNS/'launcher.lease.json').exists(),'listeners':listeners(),'live_known_kit_pids':[p for p in known_kits if psutil.pid_exists(p)]}
      record['raw_native_logs']=[]
      for p in LOGS.rglob('*.log'):
        if p not in oldlogs or p.stat().st_mtime_ns!=oldlogs[p]:
            dest=OUT/('native_'+p.name);shutil.copyfile(p,dest);record['raw_native_logs'].append(dest.name)
      record['secret_scan_matches']=[str(p.relative_to(OUT)) for p in OUT.rglob('*') if p.is_file() and any(s.encode() in p.read_bytes() for s in secrets_memory)]
      if record['secret_scan_matches'] or not record['old_private_bytes_preserved'] or not record['old_private_inventory_unchanged'] or not record['profile_CA_key_template_bytes_preserved']:record['passed']=False;record['preservation_or_secret_failure']=True
      sentinel.stdin.close();sentinel.wait(timeout=5);save()
      print(json.dumps({'passed':record['passed'],'phase':record['phase'],'cycles_completed':sum(r.get('passed',False) for r in record['cycles']),'owned':record['final_owned_state']}),flush=True)
if __name__=='__main__':main()
