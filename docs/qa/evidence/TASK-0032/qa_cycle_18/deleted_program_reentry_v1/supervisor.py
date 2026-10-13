"""B1 exact Root admission required; finite trusted session, no browser automation."""
import argparse,hashlib,importlib.util,json,os,pathlib,runpy,shutil,subprocess,sys,time,urllib.request
sys.dont_write_bytecode=True
HERE=pathlib.Path(__file__).resolve().parent;N=HERE.parent;ROOT=N.parents[4];E=N.parent
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(N));sys.path.insert(0,str(E/"qa_cycle_17"));sys.path.insert(0,str(HERE))
from cleanup_steps import run_steps, require_same_identity
import source_expectations_restore as o
from publication import publish
from preflight import profile_snapshot,FailureDeadline,read_completion
from tools import launch_xr_interface as launcher,launch_kit1103
PRIVATE=pathlib.Path('C:/Users/Dhru/AppData/Local/LLMPDA/XR-Task7');KIT=pathlib.Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release')
PROFILE=pathlib.Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json')
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(pathlib.Path(p).read_text())
def inventory():
 command="@(Get-CimInstance Win32_Process | ForEach-Object { [PSCustomObject]@{ProcessId=$_.ProcessId;ParentProcessId=$_.ParentProcessId;Name=$_.Name;ExecutablePath=$_.ExecutablePath;CreationUtc=$_.CreationDate.ToUniversalTime().ToString('o')} }) | ConvertTo-Json -Depth 3"
 text=subprocess.check_output(['powershell','-NoProfile','-Command',command],text=True).strip();value=json.loads(text) if text else [];return value if isinstance(value,list) else [value]
def listeners():
 command="@(Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Where-Object {$_.LocalPort -in @(19443,19444,49100)} | Select-Object LocalAddress,LocalPort,OwningProcess) | ConvertTo-Json"
 text=subprocess.check_output(['powershell','-NoProfile','-Command',command],text=True).strip();value=json.loads(text) if text else [];return value if isinstance(value,list) else [value]
def facts():
 recipe=read(HERE/'recipe.json');package=read(HERE/'package_manifest.json');assert all(sha(pathlib.Path(package['path'])/p)==h for p,h in package['files'].items());return {'profile':profile_snapshot(PROFILE),'static_pins':{p:sha(pathlib.Path(p) if pathlib.Path(p).is_absolute() else ROOT/p) for p in recipe['static_pins']},'source':o.snapshot()}
def main():
 p=argparse.ArgumentParser();p.add_argument('--admission',required=True,type=pathlib.Path);p.add_argument('--out',required=True,type=pathlib.Path);args=p.parse_args();out=args.out.resolve()
 assert not out.exists() and out.is_relative_to(E)
 recipe=read(HERE/'recipe.json');freeze=read(HERE/'freeze.json');admission=read(args.admission)
 assert admission['runtime_authorized'] and admission['helper_freeze_sha256']==sha(HERE/'freeze.json') and admission['recipe_sha256']==sha(HERE/'recipe.json')
 assert all(sha(HERE/name)==digest for name,digest in freeze['files'].items());before=facts();assert before['profile']==admission['profile_facts'] and before['static_pins']==recipe['static_pins'] and not before['source']['mismatches']
 processes=inventory();assert not any(x['Name'].lower()=='kit.exe' for x in processes) and not listeners()
 os.environ['XR_GATEWAY_WEBSOCKETS_PATH']=o.WS
 from tools.serve_xr_participant import websocket_api
 websocket_api();import websockets;assert websockets.__version__=='12.0'
 # All expensive accepted provenance checks precede the finite lease.
 command=launcher.build_command(KIT);launcher.verify();launch_kit1103.prepare_profile()
 out.mkdir();save=lambda n,v:publish(out/n,v)
 for name in recipe['runtime_files']:shutil.copyfile(HERE/name,out/name)
 save('current_profile.json',before['profile']);save('admission_copy.json',admission);save('dependency_before.json',before);save('processes_before.json',processes)
 runpy.run_path(str(E/'orchestrator/trusted_deployment_20261007.py'),run_name='__main__')
 control=read(PRIVATE/'control.json');control['catalog']=[entry for entry in control['catalog'] if entry['id']=='control'];assert len(control['catalog'])==1 and control['catalog'][0]['condition']==read(ROOT/'conditions/no_warning_control.json')
 (PRIVATE/'control.json').write_text(json.dumps(control),encoding='utf-8')
 config,control=launcher.load_config(PRIVATE/'interface.json');private_names=('interface.json','control.json','enrollment-proof.txt');private_hashes={name:sha(PRIVATE/name) for name in private_names}
 save('private_config_fingerprints.json',{'hashes':private_hashes,'expires_at':control['grant_expires_at'],'only_no_warning':True,'secret_contents_recorded':False})
 server=launcher.ParticipantServer(config,control);process=None;identity=None;code=1;natural=True
 try:
  server.start();response=urllib.request.urlopen('https://localhost:19444/participant/enroll',timeout=5);body=response.read();assert response.status==200
  save('default_tls_ready.json',{'status':response.status,'bytes':len(body),'default_certificate_hostname_verification':True,'origin':'https://localhost:19444','safe_headers':{k:response.headers.get(k) for k in ('Content-Security-Policy','Permissions-Policy','Cache-Control','Referrer-Policy')}})
  command+=['--ext-folder',read(out/'package_manifest.json')['folder'],'--/log/file='+str(out/'kit.log'),'--exec',str(out/'bootstrap.py')]
  env=launcher.build_child_environment(PRIVATE/'interface.json');env.update(TASK32_QA_OUT=str(out),XR_GATEWAY_WEBSOCKETS_PATH=o.WS,PYTHONDONTWRITEBYTECODE='1')
  save('launch.json',{'argv':command,'deadline_seconds':840,'max_trials':2,'parent_pid':os.getpid()})
  with (out/'console.log').open('xb') as log:
   process=subprocess.Popen(command,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT);identity=next(x for x in inventory() if x['ProcessId']==process.pid);save('ownership.json',identity)
   print(json.dumps({'kit_pid':process.pid,'parent_pid':os.getpid(),'proof_path':str(PRIVATE/'enrollment-proof.txt'),'origin':'https://localhost:19444','expires_at':control['grant_expires_at']}),flush=True)
   end=time.monotonic()+840;failure=FailureDeadline();completion=None;observations=[];last=None
   while process.poll() is None:
    if completion is None:completion=read_completion(out)
    if completion is not None and failure.observe(completion,time.monotonic()):
     current=next((x for x in inventory() if x['ProcessId']==process.pid),None)
     assert current and all(current[k]==identity[k] for k in ('ProcessId','CreationUtc','ExecutablePath','ParentProcessId'))
     save('admission_force_exit.json',{'identity':current});process.terminate();process.wait(15);natural=False;break
    outcome=server.get_media_outcomes()
    if outcome!=last and len(observations)<64:observations.append({'utc':time.time(),'outcomes':outcome});save('media_outcomes.json',observations);last=outcome
    if time.monotonic()>end:
     current=next((x for x in inventory() if x['ProcessId']==process.pid),None);assert current and all(current[k]==identity[k] for k in ('ProcessId','CreationUtc','ExecutablePath','ParentProcessId'))
     save('forced_exit_failure.json',{'identity':current});process.terminate();process.wait(15);natural=False;break
    try:process.wait(.25)
    except subprocess.TimeoutExpired:pass
   code=process.returncode
 finally:
  actions=[]
  def shutdown_https():
   server.shutdown();save('https_shutdown.json',{'returned':True})
  def cleanup_helpers():
   after=inventory();errors=[]
   if identity is None:return
   for target in after:
    if target['ParentProcessId']!=identity['ProcessId'] or target['ProcessId'] in {x['ProcessId'] for x in processes} or target['Name'].lower() not in ('omni.telemetry.transmitter.exe','nvngx_update.exe'):continue
    current=next((x for x in inventory() if x['ProcessId']==target['ProcessId']),None)
    if current is None:
     actions.append({'identity':target,'already_absent':True});continue
    try:
     require_same_identity(target,current)
     cleanup_script="$p=Get-CimInstance Win32_Process -Filter 'ProcessId="+str(int(target['ProcessId']))+"'; if($null -ne $p){if($p.ParentProcessId -ne "+str(int(identity['ProcessId']))+" -or $p.CreationDate.ToUniversalTime().ToString('o') -ne '"+target['CreationUtc']+"' -or $p.ExecutablePath -ne '"+target['ExecutablePath'].replace("'","''")+"'){throw 'identity mismatch'};Stop-Process -Id $p.ProcessId -Force}"
     subprocess.run(['powershell','-NoProfile','-Command',cleanup_script],check=True)
     actions.append({'identity':target,'terminated_after_native_exit':True})
    except Exception as error:
     errors.append({'expected':target,'observed':current,'error_name':type(error).__name__,'guard_bypassed':False})
   save('owned_helper_cleanup.json',{'actions':actions,'failures':errors})
   if errors:raise AssertionError('owned_helper_identity_or_cleanup')
  def cleanup_credentials():
   removed=[]
   for name,digest in private_hashes.items():
    path=PRIVATE/name
    if path.exists():assert sha(path)==digest;path.unlink();removed.append(name)
   save('credentials_cleanup.json',{'removed':removed,'all_absent':all(not (PRIVATE/name).exists() for name in private_names),'persistent_TLS_untouched':True})
  errors=run_steps([
   ('native_exit_receipt',lambda:save('exit.json',{'code':code,'natural':natural})),
   ('media_before_shutdown',lambda:save('media_before_shutdown.json',server.get_media_outcomes())),
   ('https_shutdown',shutdown_https),
   ('media_after_shutdown',lambda:save('media_after_shutdown.json',server.get_media_outcomes())),
   ('owned_helpers',cleanup_helpers),
   ('dependency_after',lambda:save('dependency_after.json',facts())),
   ('processes_after',lambda:save('processes_after.json',inventory())),
   ('listeners_after',lambda:save('listeners_after.json',listeners())),
   ('credentials',cleanup_credentials)])
  save('supervisor_cleanup.json',{'passed':not errors,'errors':errors,'identity_guard_unchanged_fail_closed':True})
 return code if natural and not errors else 1

if __name__=='__main__':raise SystemExit(main())
